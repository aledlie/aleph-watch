# ActivityWatch Complete Tracking Overview

Your complete activity tracking system is now configured and running!

## ✅ What's Currently Running

### 1. Terminal Watcher 🖥️
**Status:** ✅ Active (PID: Running)
**Tracks:**
- Shell type (zsh, bash, etc.)
- Working directory paths
- Terminal application
- Git repository detection
- User context

**Update frequency:** Every 10 seconds
**Bucket:** `aw-watcher-terminal_MacBook-Air-2.local`

### 2. Git/GitHub Watcher 🔀
**Status:** ✅ Active (PID: Running)
**Tracks:**
- Repository name and path
- Current branch
- GitHub owner/repo info
- Uncommitted changes
- Last commit details
- Commits ahead/behind remote

**Update frequency:** Every 30 seconds
**Bucket:** `aw-watcher-git_MacBook-Air-2.local`

### 3. Chrome Profile & Google Account Watcher 🌐
**Status:** ✅ Active (PID: Running)
**Tracks:**
- Active Chrome profile
- Google account identities
- Profile display names
- Account switching
- 5 Chrome profiles detected

**Update frequency:** Every 30 seconds
**Bucket:** `aw-watcher-chrome-profiles_MacBook-Air-2.local`

### 4. Window Watcher (Built-in) 🪟
**Status:** ✅ Active
**Tracks:**
- Active application
- Window titles
- App switching

**Bucket:** `aw-watcher-window_MacBook-Air-2.local`

### 5. AFK Watcher (Built-in) ⏰
**Status:** ✅ Active
**Tracks:**
- Keyboard/mouse activity
- Active vs idle time
- AFK detection

**Bucket:** `aw-watcher-afk_MacBook-Air-2.local`

## 📥 What Still Needs Installation

### Browser Extension (Manual Install Required)
**Purpose:** Track detailed web browsing activity
**Install from:** [Chrome Web Store](https://chrome.google.com/webstore/detail/activitywatch-web-watcher/nglaklhklhcoonedhgnpgddginnjdadi)

**Will track:**
- Specific URLs visited
- Page titles
- Time per website
- Tab counts
- Domain-level analytics

**Installation:** See `CHROME-TRACKING-SETUP.md` for detailed instructions

**Quick install:**
1. Visit: https://chrome.google.com/webstore/detail/activitywatch-web-watcher/nglaklhklhcoonedhgnpgddginnjdadi
2. Click "Add to Chrome"
3. Configure server URL: `http://localhost:5600`
4. Done!

## 📊 Current Data Collection

### Active Buckets (5 total)
```bash
✅ aw-watcher-afk_MacBook-Air-2.local          # AFK detection
✅ aw-watcher-chrome-profiles_MacBook-Air-2.local  # Chrome profiles
✅ aw-watcher-git_MacBook-Air-2.local          # Git activity
✅ aw-watcher-terminal_MacBook-Air-2.local     # Terminal activity
✅ aw-watcher-window_MacBook-Air-2.local       # Window tracking
```

**When browser extension is installed:**
```
⏳ aw-watcher-web-chrome  # Will appear after extension install
```

## 🎯 What You Can Track Now

### Development Work
- **Git repositories** you work in
- **Branches** you switch between
- **Commits** you make
- **Directories** you spend time in
- **Terminal sessions** by project

### Chrome Usage
- **Chrome profiles** you use
- **Google accounts** you're signed into
- **Profile switching** patterns
- **Active account** context

### Overall Activity
- **Applications** used throughout the day
- **Active vs idle** time
- **Context switches** between tools
- **Time distribution** across activities

## 🚀 Quick Commands

### Check Status
```bash
# View all watcher status
./scripts/start-custom-watchers.sh status

# View ActivityWatch buckets
curl http://localhost:5600/api/0/buckets/ | jq 'keys'
```

### View Logs
```bash
# Terminal activity
tail -f ~/Library/Application\ Support/activitywatch/logs/aw-watcher-terminal.log

# Git activity
tail -f ~/Library/Application\ Support/activitywatch/logs/aw-watcher-git.log

# Chrome profiles
tail -f ~/Library/Application\ Support/activitywatch/logs/aw-watcher-chrome-profiles.log
```

### Control Watchers
```bash
# Start all watchers
./scripts/start-custom-watchers.sh all

# Stop all watchers
./scripts/start-custom-watchers.sh stop

# Restart all watchers
./scripts/start-custom-watchers.sh restart

# Start individual watchers
./scripts/start-custom-watchers.sh terminal
./scripts/start-custom-watchers.sh git
./scripts/start-custom-watchers.sh chrome
```

### Query Data
```bash
# Latest terminal events
curl -s "http://localhost:5600/api/0/buckets/aw-watcher-terminal_MacBook-Air-2.local/events?limit=5" | jq

# Latest git events
curl -s "http://localhost:5600/api/0/buckets/aw-watcher-git_MacBook-Air-2.local/events?limit=5" | jq

# Latest Chrome profile events
curl -s "http://localhost:5600/api/0/buckets/aw-watcher-chrome-profiles_MacBook-Air-2.local/events?limit=5" | jq
```

## 📈 View Your Data

### Web Dashboard
**URL:** http://localhost:5600

**Features:**
- Activity timeline
- Top applications
- Category breakdown
- Daily/weekly/monthly summaries
- Custom queries

### Example Queries (Python)

#### Time per Directory
```python
from aw_client import ActivityWatchClient
from datetime import datetime

client = ActivityWatchClient()
today = datetime.now().replace(hour=0, minute=0, second=0)

bucket_id = f"aw-watcher-terminal_{client.client_hostname}"
events = client.get_events(bucket_id, start=today)

by_dir = {}
for e in events:
    cwd = e["data"].get("cwd", "Unknown")
    by_dir[cwd] = by_dir.get(cwd, 0) + e["duration"]

for dir, duration in sorted(by_dir.items(), key=lambda x: x[1], reverse=True)[:10]:
    print(f"{dir}: {duration/3600:.2f}h")
```

#### Git Repositories Worked On
```python
bucket_id = f"aw-watcher-git_{client.client_hostname}"
events = client.get_events(bucket_id, start=today)

by_repo = {}
for e in events:
    repo = e["data"].get("repo_name", "Unknown")
    branch = e["data"].get("branch", "unknown")
    key = f"{repo}:{branch}"
    by_repo[key] = by_repo.get(key, 0) + e["duration"]

for repo, duration in sorted(by_repo.items(), key=lambda x: x[1], reverse=True):
    print(f"{repo}: {duration/3600:.2f}h")
```

#### Google Account Usage
```python
bucket_id = f"aw-watcher-chrome-profiles_{client.client_hostname}"
events = client.get_events(bucket_id, start=today)

by_account = {}
for e in events:
    accounts = e["data"].get("google_accounts", [])
    for account in accounts:
        email = account.get("email", "Unknown")
        by_account[email] = by_account.get(email, 0) + e["duration"]

for email, duration in sorted(by_account.items(), key=lambda x: x[1], reverse=True):
    print(f"{email}: {duration/3600:.2f}h")
```

## 📚 Documentation

### Quick References
- **`CUSTOM-WATCHERS-QUICKSTART.md`** - Quick command reference
- **`CHROME-TRACKING-SETUP.md`** - Browser extension setup
- **`scripts/README-CUSTOM-WATCHERS.md`** - Complete watcher documentation

### Skill Reference
- **`.claude/skills/activitywatch-integration/SKILL.md`** - ActivityWatch integration guide
- **`.claude/skills/activitywatch-integration/API_REFERENCE.md`** - API documentation
- **`.claude/skills/activitywatch-integration/INTEGRATIONS.md`** - Integration examples

## 🔄 Auto-Start Configuration

To have all watchers start automatically on login:

```bash
# Create LaunchAgent (if not already created)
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
    <key>StandardOutPath</key>
    <string>/Users/alyshialedlie/Library/Application Support/activitywatch/logs/custom-watchers.log</string>
    <key>StandardErrorPath</key>
    <string>/Users/alyshialedlie/Library/Application Support/activitywatch/logs/custom-watchers-error.log</string>
</dict>
</plist>
EOF

# Load the agent
launchctl load ~/Library/LaunchAgents/com.activitywatch.custom-watchers.plist
```

## 🎯 Next Steps

### Immediate (5 minutes)
1. ✅ **Custom watchers running** - Already done!
2. ⏳ **Install browser extension** - See CHROME-TRACKING-SETUP.md
3. 🌐 **Visit Web UI** - http://localhost:5600

### Short-term (Today)
1. Let watchers collect data for a few hours
2. Explore the web dashboard
3. Try example Python queries
4. Create custom categories for your projects

### Long-term (This week)
1. Set up auto-start (LaunchAgent)
2. Configure browser extension settings
3. Create custom analytics scripts
4. Set up data export (if desired)

## 🎨 Use Case Examples

### 1. Track Work vs Personal Time
- **Git watcher:** Identifies work repositories
- **Chrome profiles:** Separate work/personal Google accounts
- **Terminal watcher:** Track project directories

### 2. Productivity Analysis
- **Time per project:** Sum terminal + git events by directory
- **Context switching:** Analyze how often you change directories/repos
- **Focus time:** Long sessions in single directory = deep work

### 3. Google Account Management
- **Multi-account usage:** Track which Google account for which tasks
- **Account switching:** Frequency of profile switches
- **Work hours:** When you use work vs personal accounts

### 4. Development Patterns
- **Most active repos:** Where you spend coding time
- **Branch switching:** How often you context switch
- **Commit patterns:** Active development vs maintenance work

## 📊 Current Configuration Summary

| Component | Status | Update Freq | Data Type |
|-----------|--------|-------------|-----------|
| Terminal Watcher | ✅ Running | 10s | Directory, shell, git repo |
| Git Watcher | ✅ Running | 30s | Repo, branch, commits |
| Chrome Profile Watcher | ✅ Running | 30s | Profiles, Google accounts |
| Window Watcher | ✅ Running | 1s | Active app, window title |
| AFK Watcher | ✅ Running | 5s | Keyboard/mouse activity |
| Browser Extension | ⏳ Manual Install | 10s | URLs, page titles, time |

**Total Watchers:** 5 active + 1 pending
**Total Buckets:** 5 created
**Data Location:** `~/Library/Application Support/activitywatch/`
**Web UI:** http://localhost:5600

---

**Installation Date:** 2025-11-17
**ActivityWatch Version:** v0.13.2
**Installation Method:** Homebrew + Custom Watchers

**System Status:** ✅ Fully Operational

🎉 **Your activity tracking system is ready!**
