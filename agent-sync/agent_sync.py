#!/usr/bin/env python3
"""
AgentSync: Universal GitHub Auto-Sync Bridge for AI Coding Agents.
Keeps local agents (Cursor, Claude Code, Codex CLI, Warp) and cloud agents
(Lovable, Replit) live-synced through a shared GitHub branch.
"""

import argparse
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path


def run_git(args: list[str], cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git"] + args,
        cwd=cwd,
        capture_output=True,
        text=True,
    )


def log(msg: str) -> None:
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"[{timestamp}] {msg}", flush=True)


def setup_repo(repo_url: str, local_dir: Path, branch: str) -> None:
    if not local_dir.exists():
        log(f"Cloning {repo_url} into {local_dir}...")
        res = subprocess.run(["git", "clone", repo_url, str(local_dir)])
        if res.returncode != 0:
            log("Error: Failed to clone repository. Check your URL and Git credentials.")
            sys.exit(1)
    else:
        log(f"Using existing directory: {local_dir}")

    run_git(["fetch", "origin"], local_dir)

    checkout = run_git(["checkout", branch], local_dir)
    if checkout.returncode != 0:
        log(f"Branch '{branch}' not found locally. Creating it...")
        create = run_git(["checkout", "-b", branch], local_dir)
        if create.returncode != 0:
            log(f"Error creating branch: {create.stderr.strip()}")
            sys.exit(1)
        push_init = run_git(["push", "-u", "origin", branch], local_dir)
        if push_init.returncode != 0:
            log(f"Warning: Could not push initial branch: {push_init.stderr.strip()}")


def sync_loop(local_dir: Path, branch: str, interval: int) -> None:
    log(f"Watching '{local_dir}' on branch '{branch}' (every {interval}s). Press Ctrl+C to stop.")

    while True:
        try:
            # 1. Stage and commit local changes from any local AI agent
            status = run_git(["status", "--porcelain"], local_dir)
            if status.stdout.strip():
                log("Local changes detected. Committing...")
                run_git(["add", "."], local_dir)
                commit_msg = f"chore(ai-sync): auto-save {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
                run_git(["commit", "-m", commit_msg], local_dir)

            # 2. Pull remote changes (e.g., from Lovable, Replit, or other collaborators)
            pull = run_git(["pull", "--rebase", "origin", branch], local_dir)
            if pull.returncode != 0:
                log(f"Conflict or pull error detected:\n{pull.stderr.strip()}")
                log("Aborting rebase to keep your repo safe. Resolve manually, then restart.")
                run_git(["rebase", "--abort"], local_dir)
                sys.exit(1)

            # 3. Push if local is ahead of remote
            ahead = run_git(["rev-list", "--count", f"origin/{branch}..HEAD"], local_dir)
            if ahead.returncode == 0 and int(ahead.stdout.strip() or 0) > 0:
                push = run_git(["push", "origin", branch], local_dir)
                if push.returncode == 0:
                    log("Synced to GitHub.")
                else:
                    log(f"Push failed: {push.stderr.strip()}")

        except KeyboardInterrupt:
            log("Stopping sync bridge. Goodbye!")
            sys.exit(0)

        time.sleep(interval)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Universal GitHub Auto-Sync Bridge for AI Coding Agents"
    )
    parser.add_argument("repo_url", help="GitHub repository URL (HTTPS or SSH)")
    parser.add_argument(
        "--dir",
        default="./synced_repo",
        help="Local folder path (default: ./synced_repo)",
    )
    parser.add_argument(
        "--branch",
        default="ai-dev",
        help="Target branch to sync (default: ai-dev)",
    )
    parser.add_argument(
        "--interval",
        type=int,
        default=10,
        help="Sync interval in seconds (default: 10)",
    )

    args = parser.parse_args()
    local_path = Path(args.dir).resolve()

    setup_repo(args.repo_url, local_path, args.branch)
    sync_loop(local_path, args.branch, args.interval)


if __name__ == "__main__":
    main()
