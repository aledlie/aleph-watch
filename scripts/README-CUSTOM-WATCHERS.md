# Custom ActivityWatch Watchers Setup

Enhanced terminal and GitHub activity tracking for ActivityWatch.

## What's Included

### 1. Terminal Watcher (`aw-watcher-terminal.py`)
Tracks your terminal activity including:
- Current working directory
- Active shell (bash, zsh, fish, etc.)
- Terminal application (Terminal, iTerm2, etc.)
- Git repository detection
- User information

**Data collected:**
- Shell type
- Working directory path
- Git repository name (if in a repo)
- Terminal app being used
- Timestamps for directory changes

### 2. Git/GitHub Watcher (`aw-watcher-git.py`)
Tracks your git repository activity:
- Current repository and branch
- GitHub owner/repo (if remote is GitHub)
- Modified files count
- Last commit information
- Branch ahead/behind status
- Uncommitted changes detection

**Data collected:**
- Repository name and path
- Current branch
- GitHub integration (owner/repo)
- Uncommitted changes (modified file count)
- Last commit hash, message, author
- Commits ahead/behind remote

## Installation

### Prerequisites

1. **ActivityWatch installed and running**
   ```bash
   # Verify ActivityWatch is running
   curl http://localhost:5600/api/0/info
   ```

2. **Python 3 with aw-client**
   ```bash
   # Install aw-client
   pip3 install aw-client

   # Or if using a virtual environment
   python3 -m venv venv
   source venv/bin/activate
   pip install aw-client
   ```

3. **psutil library** (for terminal watcher)
   ```bash
   pip3 install psutil
   ```

### Quick Start

1. **Test individual watchers:**
   ```bash
   # Terminal watcher (run in foreground to see output)
   python3 scripts/aw-watcher-terminal.py

   # Git watcher (in a different terminal)
   python3 scripts/aw-watcher-git.py
   ```

2. **Run watchers in background:**
   ```bash
   # Start all watchers
   ./scripts/start-custom-watchers.sh all

   # Or start individually
   ./scripts/start-custom-watchers.sh terminal
   ./scripts/start-custom-watchers.sh git
   ```

3. **Check status:**
   ```bash
   ./scripts/start-custom-watchers.sh status
   ```

4. **View logs:**
   ```bash
   tail -f ~/Library/Application\ Support/activitywatch/logs/aw-watcher-terminal.log
   tail -f ~/Library/Application\ Support/activitywatch/logs/aw-watcher-git.log
   ```

5. **Stop watchers:**
   ```bash
   ./scripts/start-custom-watchers.sh stop
   ```

## Configuration

### Terminal Watcher Settings

Edit `aw-watcher-terminal.py` to adjust:
- `POLL_INTERVAL` (default: 10 seconds) - How often to check terminal state
- `PULSETIME` (default: 60 seconds) - Merge events within this timeframe

### Git Watcher Settings

Edit `aw-watcher-git.py` to adjust:
- `POLL_INTERVAL` (default: 30 seconds) - How often to check git status
- `PULSETIME` (default: 300 seconds) - Merge git sessions within 5 minutes

## Viewing Your Data

### Web UI
1. Open http://localhost:5600
2. Navigate to "Activity" page
3. Scroll to "Buckets" section
4. Look for:
   - `aw-watcher-terminal_[hostname]`
   - `aw-watcher-git_[hostname]`

### Query with Python

```python
from aw_client import ActivityWatchClient
from datetime import datetime, timedelta

client = ActivityWatchClient()

# Get terminal activity from today
today = datetime.now().replace(hour=0, minute=0, second=0)
bucket_id = f"aw-watcher-terminal_{client.client_hostname}"
events = client.get_events(bucket_id, start=today)

# Analyze directory time
by_directory = {}
for e in events:
    directory = e["data"].get("cwd", "Unknown")
    by_directory[directory] = by_directory.get(directory, 0) + e["duration"]

# Print top directories by time
for dir, duration in sorted(by_directory.items(), key=lambda x: x[1], reverse=True)[:10]:
    print(f"{dir}: {duration/3600:.1f}h")
```

### Query Git Activity

```python
# Get git activity
git_bucket_id = f"aw-watcher-git_{client.client_hostname}"
git_events = client.get_events(git_bucket_id, start=today)

# Analyze repository time
by_repo = {}
for e in git_events:
    repo = e["data"].get("repo_name", "Unknown")
    branch = e["data"].get("branch", "unknown")
    key = f"{repo}:{branch}"
    by_repo[key] = by_repo.get(key, 0) + e["duration"]

# Print repositories worked on
for repo, duration in sorted(by_repo.items(), key=lambda x: x[1], reverse=True):
    print(f"{repo}: {duration/3600:.1f}h")
```

## Auto-start on Login (macOS)

Create a LaunchAgent to start watchers automatically:

1. Create plist file:
   ```bash
   cat > ~/Library/LaunchAgents/com.activitywatch.custom-watchers.plist << 'EOF'
   <?xml version="1.0" encoding="UTF-8"?>
   <!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
   <plist version="1.0">
   <dict>
       <key>Label</key>
       <string>com.activitywatch.custom-watchers</string>
       <key>ProgramArguments</key>
       <array>
           <string>/Users/alyshialedlie/activitywatch/scripts/start-custom-watchers.sh</string>
           <string>all</string>
       </array>
       <key>RunAtLoad</key>
       <true/>
       <key>KeepAlive</key>
       <false/>
       <key>StandardOutPath</key>
       <string>/Users/alyshialedlie/Library/Application Support/activitywatch/logs/custom-watchers.log</string>
       <key>StandardErrorPath</key>
       <string>/Users/alyshialedlie/Library/Application Support/activitywatch/logs/custom-watchers-error.log</string>
   </dict>
   </plist>
   EOF
   ```

2. Load the agent:
   ```bash
   launchctl load ~/Library/LaunchAgents/com.activitywatch.custom-watchers.plist
   ```

3. Verify it's loaded:
   ```bash
   launchctl list | grep activitywatch
   ```

4. To unload:
   ```bash
   launchctl unload ~/Library/LaunchAgents/com.activitywatch.custom-watchers.plist
   ```

## Troubleshooting

### Watchers not recording data

1. **Check ActivityWatch server is running:**
   ```bash
   curl http://localhost:5600/api/0/info
   ```

2. **Check watcher logs:**
   ```bash
   tail -f ~/Library/Application\ Support/activitywatch/logs/aw-watcher-terminal.log
   ```

3. **Verify aw-client is installed:**
   ```bash
   python3 -c "from aw_client import ActivityWatchClient; print('✅ OK')"
   ```

4. **Check buckets were created:**
   ```bash
   curl http://localhost:5600/api/0/buckets | jq
   ```

### Permission errors

```bash
# Make sure scripts are executable
chmod +x scripts/*.sh scripts/*.py

# Check file permissions
ls -la scripts/
```

### Git watcher not detecting changes

- Make sure you're in a git repository
- Verify git is installed: `git --version`
- Check the watcher is running: `./scripts/start-custom-watchers.sh status`

## Advanced: Create Custom Categories

In ActivityWatch Web UI (http://localhost:5600/#/settings), create categories to group your activity:

### Example: Work Projects Category
```json
{
  "name": "Work Projects",
  "rule": {
    "$type": "regex",
    "regex": "/work/|/projects/|github\\.com/company"
  },
  "data": {
    "color": "#4CAF50"
  }
}
```

### Example: Personal Projects Category
```json
{
  "name": "Personal Projects",
  "rule": {
    "$type": "regex",
    "regex": "/personal/|/hobby/|github\\.com/alyshialedlie"
  },
  "data": {
    "color": "#2196F3"
  }
}
```

## Integration with Browser Extension

For complete GitHub tracking, install the ActivityWatch browser extension:

1. Visit: https://activitywatch.net/downloads/
2. Install for Chrome/Firefox/Edge
3. Extension will track:
   - Time on github.com
   - Specific repositories viewed
   - Pull request and issue pages
   - GitHub Actions pages

Combined with the git watcher, you'll have:
- **Git watcher**: Local repository work, commits, branches
- **Browser extension**: GitHub web interface, PRs, issues, reviews

## Next Steps

1. **Run watchers for a day** to collect data
2. **Check the Web UI** to see your terminal and git activity
3. **Create custom queries** to analyze your work patterns
4. **Set up categories** to group projects
5. **Install browser extension** for complete GitHub tracking

## Contributing

To modify the watchers:
- `aw-watcher-terminal.py` - Terminal tracking logic
- `aw-watcher-git.py` - Git/GitHub tracking logic
- `start-custom-watchers.sh` - Launcher and process management

Pull requests welcome!

---

**Created:** 2025-11-17
**ActivityWatch Version:** v0.13.2
**Platform:** macOS
