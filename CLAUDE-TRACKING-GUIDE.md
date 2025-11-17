# Claude Code Activity Tracking Guide

Track your AI-assisted development work with ActivityWatch! Monitor Claude sessions, tool usage patterns, and development productivity.

## 🎯 What Gets Tracked

### 1. Claude Activity Watcher
**Tracks overall Claude Code sessions:**
- **Active sessions** - When Claude is actively being used
- **Session duration** - How long you work with Claude
- **Project context** - What project you're working on
- **File modifications** - Files created/edited during session
- **Working directory** - Where the work is happening

**Update interval:** Every 15 seconds
**Bucket:** `aw-watcher-claude_MacBook-Air-2.local`

### 2. Claude Tool Usage Watcher
**Tracks specific tool usage patterns:**
- **Read tool** - Files being read
- **Write tool** - New files created
- **Edit tool** - Files being modified
- **Bash tool** - Commands executed
- **File types** - Languages/formats being worked on
- **Tool frequency** - Which tools are used most

**Update interval:** Every 10 seconds
**Bucket:** `aw-watcher-claude-tools_MacBook-Air-2.local`

## ✅ Current Status

**Both Claude watchers are RUNNING:**
```
✅ Claude activity watcher: Running (PID: 9364)
✅ Claude tool usage watcher: Running (PID: 9366)
```

## 📊 Data Being Collected

### Claude Activity Events
```json
{
  "claude_is_active": true,
  "claude_is_running": true,
  "session_id": 1700000000,
  "session_duration": 1200,
  "window_title": "Claude Code - activitywatch",
  "project_name": "activitywatch",
  "working_directory": "/Users/alyshialedlie/activitywatch",
  "in_git_repo": true,
  "files_modified": 5,
  "recent_files": ["aw-watcher-claude.py", "start-custom-watchers.sh"],
  "file_types": {".py": 3, ".sh": 2}
}
```

### Claude Tool Usage Events
```json
{
  "claude_active": true,
  "tools_used": {
    "Edit": 3,
    "Write": 1,
    "Read": 2
  },
  "total_tools_session": {
    "Edit": 15,
    "Write": 3,
    "Read": 8,
    "Bash": 2
  },
  "recent_files_count": 5,
  "recent_files": ["aw-watcher-claude.py", "CLAUDE-TRACKING-GUIDE.md"],
  "project_name": "activitywatch",
  "file_types_modified": {".py": 1, ".md": 1}
}
```

## 🚀 Quick Commands

### Control Claude Watchers
```bash
# Start both Claude watchers
./scripts/start-custom-watchers.sh claude

# Start only activity watcher
./scripts/start-custom-watchers.sh claude-activity

# Start only tool usage watcher
./scripts/start-custom-watchers.sh claude-tools

# Check status
./scripts/start-custom-watchers.sh status

# Stop all watchers
./scripts/start-custom-watchers.sh stop

# Restart all (includes Claude)
./scripts/start-custom-watchers.sh restart
```

### View Claude Logs
```bash
# Activity watcher
tail -f ~/Library/Application\ Support/activitywatch/logs/aw-watcher-claude.log

# Tool usage watcher
tail -f ~/Library/Application\ Support/activitywatch/logs/aw-watcher-claude-tools.log
```

### Query Claude Data
```bash
# Latest Claude activity
curl -s "http://localhost:5600/api/0/buckets/aw-watcher-claude_MacBook-Air-2.local/events?limit=5" | jq

# Latest tool usage
curl -s "http://localhost:5600/api/0/buckets/aw-watcher-claude-tools_MacBook-Air-2.local/events?limit=5" | jq
```

## 📈 Analysis Examples

### Claude Session Duration Today
```python
from aw_client import ActivityWatchClient
from datetime import datetime, timedelta

client = ActivityWatchClient()
today = datetime.now().replace(hour=0, minute=0, second=0)

bucket_id = f"aw-watcher-claude_{client.client_hostname}"
events = client.get_events(bucket_id, start=today)

# Calculate total Claude time
total_time = 0
for e in events:
    duration = e["duration"]
    if hasattr(duration, 'total_seconds'):
        duration = duration.total_seconds()
    total_time += duration

print(f"Total Claude usage today: {total_time/3600:.2f} hours ({total_time/60:.0f} minutes)")

# Analyze by project
by_project = {}
for e in events:
    project = e["data"].get("project_name", "Unknown")
    duration = e["duration"]
    if hasattr(duration, 'total_seconds'):
        duration = duration.total_seconds()
    by_project[project] = by_project.get(project, 0) + duration

print("\nClaude usage by project:")
for project, duration in sorted(by_project.items(), key=lambda x: x[1], reverse=True):
    print(f"  {project}: {duration/60:.1f} minutes")
```

### Tool Usage Analysis
```python
from aw_client import ActivityWatchClient
from datetime import datetime
from collections import defaultdict

client = ActivityWatchClient()
today = datetime.now().replace(hour=0, minute=0, second=0)

bucket_id = f"aw-watcher-claude-tools_{client.client_hostname}"
events = client.get_events(bucket_id, start=today)

# Aggregate tool usage
tool_totals = defaultdict(int)
for e in events:
    tools_used = e["data"].get("tools_used", {})
    for tool, count in tools_used.items():
        tool_totals[tool] += count

print("Claude tool usage today:")
for tool, count in sorted(tool_totals.items(), key=lambda x: x[1], reverse=True):
    print(f"  {tool}: {count} times")
```

### Files Modified During Claude Sessions
```python
from aw_client import ActivityWatchClient
from datetime import datetime

client = ActivityWatchClient()
today = datetime.now().replace(hour=0, minute=0, second=0)

bucket_id = f"aw-watcher-claude_{client.client_hostname}"
events = client.get_events(bucket_id, start=today)

# Collect all files
all_files = set()
for e in events:
    files = e["data"].get("recent_files", [])
    all_files.update(files)

print(f"Files worked on with Claude today: {len(all_files)}")
for f in sorted(all_files):
    print(f"  • {f}")
```

### Claude Productivity Metrics
```python
from aw_client import ActivityWatchClient
from datetime import datetime

client = ActivityWatchClient()
today = datetime.now().replace(hour=0, minute=0, second=0)

# Get Claude activity
claude_bucket = f"aw-watcher-claude_{client.client_hostname}"
claude_events = client.get_events(claude_bucket, start=today)

# Get tool usage
tools_bucket = f"aw-watcher-claude-tools_{client.client_hostname}"
tools_events = client.get_events(tools_bucket, start=today)

# Calculate metrics
total_sessions = len(set(e["data"].get("session_id") for e in claude_events if e["data"].get("session_id")))
total_files_modified = sum(e["data"].get("files_modified", 0) for e in claude_events)
total_tools_used = sum(sum(e["data"].get("tools_used", {}).values()) for e in tools_events)

print("📊 Claude Productivity Metrics")
print(f"Total sessions: {total_sessions}")
print(f"Files modified: {total_files_modified}")
print(f"Tool actions: {total_tools_used}")
print(f"Files per session: {total_files_modified/max(total_sessions,1):.1f}")
```

## 🎨 Use Cases

### 1. Track AI-Assisted Development Time
Monitor how much time you spend working with Claude vs coding independently:

```python
# Compare Claude time to total dev time
claude_time = get_claude_time(today)
terminal_time = get_terminal_time(today)
ai_assisted_ratio = claude_time / terminal_time

print(f"AI-assisted development: {ai_assisted_ratio*100:.1f}% of coding time")
```

### 2. Identify Most Common Tools
See which Claude tools you use most to understand your workflow:

```bash
# Quick check
venv/bin/python3 << 'EOF'
from aw_client import ActivityWatchClient
from datetime import datetime
from collections import defaultdict

client = ActivityWatchClient()
today = datetime.now().replace(hour=0, minute=0, second=0)

bucket_id = f"aw-watcher-claude-tools_{client.client_hostname}"
events = client.get_events(bucket_id, start=today)

tools = defaultdict(int)
for e in events:
    for tool, count in e["data"].get("tools_used", {}).items():
        tools[tool] += count

for tool, count in sorted(tools.items(), key=lambda x: x[1], reverse=True):
    print(f"{tool}: {count}")
EOF
```

### 3. Project-Level Claude Usage
See which projects benefit most from Claude assistance:

```python
from aw_client import ActivityWatchClient
from datetime import datetime, timedelta

client = ActivityWatchClient()
week_ago = datetime.now() - timedelta(days=7)

bucket_id = f"aw-watcher-claude_{client.client_hostname}"
events = client.get_events(bucket_id, start=week_ago)

# Group by project
by_project = {}
for e in events:
    project = e["data"].get("project_name", "Unknown")
    duration = e["duration"].total_seconds() if hasattr(e["duration"], 'total_seconds') else e["duration"]
    by_project[project] = by_project.get(project, 0) + duration

print("Claude usage by project (last 7 days):")
for project, duration in sorted(by_project.items(), key=lambda x: x[1], reverse=True):
    print(f"  {project}: {duration/3600:.2f}h")
```

### 4. Session Pattern Analysis
Understand when and how you use Claude:

```python
# Analyze session lengths
sessions = {}
for e in claude_events:
    session_id = e["data"].get("session_id")
    if session_id:
        if session_id not in sessions:
            sessions[session_id] = {
                'duration': 0,
                'files': set(),
                'start': e['timestamp']
            }
        duration = e["duration"].total_seconds() if hasattr(e["duration"], 'total_seconds') else e["duration"]
        sessions[session_id]['duration'] += duration
        sessions[session_id]['files'].update(e["data"].get("recent_files", []))

# Session stats
session_durations = [s['duration'] for s in sessions.values()]
avg_duration = sum(session_durations) / len(session_durations)

print(f"Average session length: {avg_duration/60:.1f} minutes")
print(f"Longest session: {max(session_durations)/60:.1f} minutes")
print(f"Shortest session: {min(session_durations)/60:.1f} minutes")
```

## 📊 Dashboard Integration

### Custom Categories in Web UI

1. Open http://localhost:5600/#/settings
2. Go to "Categories"
3. Create a "Claude Assisted" category:

```json
{
  "name": "Claude Assisted Development",
  "rule": {
    "$type": "regex",
    "regex": "Claude|claude"
  },
  "data": {
    "color": "#9B59B6"
  }
}
```

## 🔧 Configuration

### Adjust Polling Intervals

**Claude Activity Watcher** (`scripts/aw-watcher-claude.py`):
```python
POLL_INTERVAL = 15  # seconds - how often to check
PULSETIME = 180     # 3 minutes - session merge window
SESSION_TIMEOUT = 300  # 5 minutes - inactivity timeout
```

**Claude Tool Usage Watcher** (`scripts/aw-watcher-claude-tools.py`):
```python
POLL_INTERVAL = 10  # seconds - how often to check
PULSETIME = 120     # 2 minutes - merge window
```

### What Gets Detected

**File changes detected:**
- New files (Write tool)
- Modified files (Edit tool)
- File types (extensions)

**Activity indicators:**
- Claude window active
- Recent file modifications
- Shell script executions
- Project context

## 📈 Advanced Queries

### AI-Assisted Productivity Score
```python
# Calculate productivity based on files modified per hour
claude_time_hours = total_claude_time / 3600
files_per_hour = total_files_modified / max(claude_time_hours, 0.1)
tools_per_hour = total_tools_used / max(claude_time_hours, 0.1)

print(f"Productivity Metrics:")
print(f"  Files/hour: {files_per_hour:.1f}")
print(f"  Tool actions/hour: {tools_per_hour:.1f}")
```

### Compare Manual vs AI-Assisted Coding
```python
# Get both Claude and terminal data
claude_events = client.get_events(claude_bucket, start=today)
terminal_events = client.get_events(f"aw-watcher-terminal_{client.client_hostname}", start=today)

claude_time = sum(e["duration"].total_seconds() for e in claude_events)
terminal_time = sum(e["duration"].total_seconds() for e in terminal_events)

print(f"Development time breakdown:")
print(f"  With Claude: {claude_time/3600:.2f}h ({claude_time/(claude_time+terminal_time)*100:.1f}%)")
print(f"  Manual: {terminal_time/3600:.2f}h ({terminal_time/(claude_time+terminal_time)*100:.1f}%)")
```

## 🛠️ Troubleshooting

### Claude Watcher Not Detecting Activity
1. **Check if Claude is running:**
   ```bash
   pgrep -f claude
   ```

2. **Check watcher logs:**
   ```bash
   tail -f ~/Library/Application\ Support/activitywatch/logs/aw-watcher-claude.log
   ```

3. **Verify ActivityWatch server:**
   ```bash
   curl http://localhost:5600/api/0/info
   ```

### No Tool Usage Detected
- Tool usage is inferred from file changes
- Make sure you're actually modifying files
- Check that the watcher has file system access
- Verify logs for errors

### Restart Claude Watchers
```bash
# Stop all watchers
./scripts/start-custom-watchers.sh stop

# Start only Claude watchers
./scripts/start-custom-watchers.sh claude

# Or restart everything
./scripts/start-custom-watchers.sh restart
```

## 📚 Related Documentation

- **`TRACKING-OVERVIEW.md`** - Complete system overview
- **`CUSTOM-WATCHERS-QUICKSTART.md`** - Quick commands
- **`scripts/aw-watcher-claude.py`** - Activity watcher source
- **`scripts/aw-watcher-claude-tools.py`** - Tool usage watcher source

## 🎯 Quick Reference

```bash
# Start Claude watchers
./scripts/start-custom-watchers.sh claude

# Check status
./scripts/start-custom-watchers.sh status

# View activity log
tail -f ~/Library/Application\ Support/activitywatch/logs/aw-watcher-claude.log

# View tool usage log
tail -f ~/Library/Application\ Support/activitywatch/logs/aw-watcher-claude-tools.log

# Query Claude data
curl -s "http://localhost:5600/api/0/buckets/aw-watcher-claude_MacBook-Air-2.local/events?limit=5" | jq
```

---

**Status:** ✅ Both Claude watchers active and tracking
**Buckets:**
- `aw-watcher-claude_MacBook-Air-2.local` (Activity)
- `aw-watcher-claude-tools_MacBook-Air-2.local` (Tool Usage)

**Integration:** Fully integrated with ActivityWatch dashboard at http://localhost:5600
