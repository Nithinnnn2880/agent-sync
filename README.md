# AgentSync

A lightweight, zero-dependency GitHub auto-sync bridge for AI coding agents.  
Clone a repository once and keep **Cursor, Claude Code, Codex CLI, Warp, Lovable, and Replit** editing the same live codebase through a single GitHub branch.

## How It Works
- **Local agents** (Cursor, Claude Code, Codex CLI, Warp) edit files in your local synced folder.
- **Cloud agents** (Lovable, Replit) connect to the same GitHub repository and branch via their built-in GitHub sync.
- **AgentSync** watches the local folder, commits and pushes local edits, and rebases incoming remote changes automatically—while keeping `main` protected on a dedicated `ai-dev` branch.

## Requirements
- Python 3.9+
- Git installed and authenticated with GitHub

## Quick Start

### 1. Authenticate Git with GitHub (one-time)
```bash
gh auth login
```
*(Or configure an SSH key / Personal Access Token with Git.)*

### 2. Run AgentSync
```bash
python agent_sync.py https://github.com/YOUR_USERNAME/YOUR_REPO.git
```

### 3. Connect Your Tools
- **Cursor / VS Code:** Open `./synced_repo`
- **Claude Code / Codex CLI / Warp:** `cd ./synced_repo` and run your agent
- **Lovable / Replit:** Connect the same GitHub repo and switch to the `ai-dev` branch

## Options
| Flag | Default | Description |
| :--- | :--- | :--- |
| `repo_url` | *(required)* | GitHub repository URL (HTTPS or SSH) |
| `--dir` | `./synced_repo` | Local directory to clone and watch |
| `--branch` | `ai-dev` | Branch used for live syncing |
| `--interval` | `10` | Sync interval in seconds |

Example with custom options:
```bash
python agent_sync.py git@github.com:YOUR_USERNAME/YOUR_REPO.git --dir ./my-app --branch ai-dev --interval 5
```

## Safety
- **Protected `main`:** Syncs to `ai-dev` by default. Merge into `main` via Pull Request when ready.
- **Conflict guard:** If two agents edit the same lines simultaneously, AgentSync aborts the rebase and stops cleanly instead of corrupting your working tree.

## License
MIT
