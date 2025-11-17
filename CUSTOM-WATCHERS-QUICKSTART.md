# ActivityWatch Custom Watchers - Quick Reference

## ✅ Installation Complete!

Your custom terminal and git watchers are now tracking activity.

## 🚀 Quick Commands

```bash
# Start watchers (run in background)
./scripts/start-custom-watchers.sh all

# Check status
./scripts/start-custom-watchers.sh status

# Stop watchers
./scripts/start-custom-watchers.sh stop

# Restart watchers
./scripts/start-custom-watchers.sh restart

# View logs (real-time)
tail -f ~/Library/Application\ Support/activitywatch/logs/aw-watcher-terminal.log
tail -f ~/Library/Application\ Support/activitywatch/logs/aw-watcher-git.log
```

## 📊 What's Being Tracked

### Terminal Watcher
- **Shell type** (bash, zsh, fish, etc.)
- **Working directory** (full path)
- **Terminal app** (iTerm, Terminal, etc.)
- **Git repository** (if in a repo)
- **User**

**Update interval:** Every 10 seconds
**Merge window:** 60 seconds (events in same directory within 1 min are merged)

### Git/GitHub Watcher
- **Repository name and path**
- **Current branch**
- **GitHub owner/repo** (if remote is GitHub)
- **Modified files count**
- **Uncommitted changes**
- **Last commit** (hash, message, author)
- **Commits ahead/behind remote**

**Update interval:** Every 30 seconds
**Merge window:** 5 minutes (git sessions merged within 5 min)

## 🔍 View Your Data

### Web UI
1. Open http://localhost:5600
2. Navigate to "Activity" page
3. Look for buckets:
   - `aw-watcher-terminal_[hostname]`
   - `aw-watcher-git_[hostname]`

### Quick Query (Terminal Activity)
```bash
# See latest terminal events
curl -s "http://localhost:5600/api/0/buckets/aw-watcher-terminal_MacBook-Air-2.local/events?limit=10" | jq '.[].data'

# See latest git events
curl -s "http://localhost:5600/api/0/buckets/aw-watcher-git_MacBook-Air-2.local/events?limit=10" | jq '.[].data'
```

### Python Analysis
```python
from aw_client import ActivityWatchClient
from datetime import datetime, timedelta

client = ActivityWatchClient()

# Get today's terminal activity
today = datetime.now().replace(hour=0, minute=0, second=0)
bucket_id = f"aw-watcher-terminal_{client.client_hostname}"
events = client.get_events(bucket_id, start=today)

# Analyze time per directory
by_directory = {}
for e in events:
    directory = e["data"].get("cwd", "Unknown")
    by_directory[directory] = by_directory.get(directory, 0) + e["duration"]

# Print top directories
for dir, duration in sorted(by_directory.items(), key=lambda x: x[1], reverse=True)[:10]:
    print(f"{dir}: {duration/3600:.1f}h")
```

## ⚙️ Configuration

### Adjust Polling Intervals
Edit the watchers directly:
- `scripts/aw-watcher-terminal.py` - Change `POLL_INTERVAL` (default: 10s)
- `scripts/aw-watcher-git.py` - Change `POLL_INTERVAL` (default: 30s)

### Adjust Merge Windows
Edit the watchers:
- `scripts/aw-watcher-terminal.py` - Change `PULSETIME` (default: 60s)
- `scripts/aw-watcher-git.py` - Change `PULSETIME` (default: 300s)

## 🔄 Auto-start on Login

To have watchers start automatically when you log in:

1. **Create LaunchAgent:**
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

2. **Load the agent:**
   ```bash
   launchctl load ~/Library/LaunchAgents/com.activitywatch.custom-watchers.plist
   ```

3. **Verify:**
   ```bash
   launchctl list | grep activitywatch
   ```

## 📈 Example Queries

### Time spent per project (git repos)
```python
from aw_client import ActivityWatchClient
from datetime import datetime, timedelta

client = ActivityWatchClient()
today = datetime.now().replace(hour=0, minute=0, second=0)

# Get git events
git_bucket_id = f"aw-watcher-git_{client.client_hostname}"
git_events = client.get_events(git_bucket_id, start=today)

# Analyze by repo
by_repo = {}
for e in git_events:
    repo = e["data"].get("repo_name", "Unknown")
    by_repo[repo] = by_repo.get(repo, 0) + e["duration"]

# Print results
for repo, duration in sorted(by_repo.items(), key=lambda x: x[1], reverse=True):
    print(f"{repo}: {duration/3600:.1f}h")
```

### Most used directories
```python
# Get terminal events
terminal_bucket_id = f"aw-watcher-terminal_{client.client_hostname}"
terminal_events = client.get_events(terminal_bucket_id, start=today)

# Analyze by directory
by_dir = {}
for e in terminal_events:
    cwd = e["data"].get("cwd", "Unknown")
    by_dir[cwd] = by_dir.get(cwd, 0) + e["duration"]

# Print results
for dir, duration in sorted(by_dir.items(), key=lambda x: x[1], reverse=True)[:15]:
    print(f"{dir}: {duration/60:.1f} minutes")
```

### GitHub contribution tracking
```python
# Get git events where is_github is true
github_events = [e for e in git_events if e["data"].get("is_github", False)]

# Group by GitHub repo
by_github_repo = {}
for e in github_events:
    owner = e["data"].get("github_owner")
    repo = e["data"].get("github_repo")
    key = f"{owner}/{repo}"
    by_github_repo[key] = by_github_repo.get(key, 0) + e["duration"]

# Print GitHub repos worked on
print("\\nGitHub repositories worked on today:")
for repo, duration in sorted(by_github_repo.items(), key=lambda x: x[1], reverse=True):
    print(f"  {repo}: {duration/3600:.1f}h")
```

## 🛠️ Troubleshooting

### Watchers not recording
1. Check ActivityWatch server is running: `curl http://localhost:5600/api/0/info`
2. Check watcher status: `./scripts/start-custom-watchers.sh status`
3. Check logs for errors: `tail ~/Library/Application\ Support/activitywatch/logs/aw-watcher-*.log`

### Restart everything
```bash
# Stop watchers
./scripts/start-custom-watchers.sh stop

# Restart ActivityWatch (via menu bar icon)
# Or restart the app

# Start watchers
./scripts/start-custom-watchers.sh all
```

## 📚 Full Documentation
See `scripts/README-CUSTOM-WATCHERS.md` for complete documentation.

---

**Created:** 2025-11-17
**ActivityWatch Version:** v0.13.2
**Current Status:** ✅ Running

**Current Tracking:**
- Terminal: ✅ Active (10s interval)
- Git: ✅ Active (30s interval)
