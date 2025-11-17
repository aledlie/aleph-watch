# ActivityWatch API Reference

Complete reference for the ActivityWatch REST API and AQL query language.

## Table of Contents

- [REST API Endpoints](#rest-api-endpoints)
- [AQL Query Language](#aql-query-language)
- [Python Client Examples](#python-client-examples)
- [Data Management](#data-management)
- [Configuration](#configuration)

---

## REST API Endpoints

**Base URL:** `http://localhost:5600/api/0`

### Server Info

```bash
# Get server info
curl http://localhost:5600/api/0/info
```

**Response:**
```json
{
  "hostname": "MacBook-Air.local",
  "version": "v0.13.2",
  "testing": false,
  "device_id": "db16bee2-ed6d-42c6-b956-dd7857ccf3b2"
}
```

### Buckets

```bash
# List all buckets
curl http://localhost:5600/api/0/buckets

# Get bucket metadata
curl http://localhost:5600/api/0/buckets/{bucket_id}

# Create bucket
curl -X POST http://localhost:5600/api/0/buckets/{bucket_id} \
  -H "Content-Type: application/json" \
  -d '{"type": "currentwindow", "client": "my-client", "hostname": "localhost"}'

# Delete bucket
curl -X DELETE http://localhost:5600/api/0/buckets/{bucket_id}
```

### Events

```bash
# Get events from bucket
curl "http://localhost:5600/api/0/buckets/{bucket_id}/events?start=2025-11-17T00:00:00&end=2025-11-17T23:59:59"

# Get event count
curl http://localhost:5600/api/0/buckets/{bucket_id}/events/count

# Create event
curl -X POST http://localhost:5600/api/0/buckets/{bucket_id}/events \
  -H "Content-Type: application/json" \
  -d '[{
    "timestamp": "2025-11-17T12:00:00",
    "duration": 60,
    "data": {"app": "VSCode", "title": "main.py"}
  }]'

# Get specific event
curl http://localhost:5600/api/0/buckets/{bucket_id}/events/{event_id}

# Delete event
curl -X DELETE http://localhost:5600/api/0/buckets/{bucket_id}/events/{event_id}
```

### Heartbeats

```bash
# Send heartbeat (upsert event)
curl -X POST "http://localhost:5600/api/0/buckets/{bucket_id}/heartbeat?pulsetime=60" \
  -H "Content-Type: application/json" \
  -d '{
    "timestamp": "2025-11-17T12:00:00",
    "duration": 0,
    "data": {"app": "VSCode"}
  }'
```

### Queries

```bash
# Execute AQL query
curl -X POST http://localhost:5600/api/0/query \
  -H "Content-Type: application/json" \
  -d '{
    "timeperiods": [["2025-11-17T00:00:00", "2025-11-17T23:59:59"]],
    "query": [
      "events = query_bucket(find_bucket(\"aw-watcher-window_\"));",
      "RETURN = events;"
    ]
  }'
```

---

## AQL (ActivityWatch Query Language)

### Basic Functions

**find_bucket(pattern)** - Find bucket by name pattern
```javascript
bucket = find_bucket("aw-watcher-window_");
```

**query_bucket(bucket_id)** - Get all events from bucket
```javascript
events = query_bucket(bucket);
```

**filter_period_intersect(events, start, end)** - Filter by time
```javascript
events = filter_period_intersect(events, {start}, {end});
```

**filter_keyvals(events, key, values)** - Filter by data field
```javascript
events = filter_keyvals(events, "app", ["VSCode", "Chrome"]);
```

**merge_events_by_keys(events, keys)** - Merge consecutive events
```javascript
events = merge_events_by_keys(events, ["app"]);
```

**sum_durations(events)** - Calculate total duration
```javascript
duration = sum_durations(events);
```

**sort_by_duration(events)** - Sort by duration (descending)
```javascript
events = sort_by_duration(events);
```

**sort_by_timestamp(events)** - Sort by timestamp
```javascript
events = sort_by_timestamp(events);
```

**limit_events(events, n)** - Limit result count
```javascript
events = limit_events(events, 10);
```

### Query Examples

**Daily App Usage:**
```javascript
window_bucket = find_bucket("aw-watcher-window_");
events = query_bucket(window_bucket);
events = filter_period_intersect(events, {start}, {end});
events = merge_events_by_keys(events, ["app"]);
events = sort_by_duration(events);
events = limit_events(events, 10);
RETURN = events;
```

**Time Spent on Specific Apps:**
```javascript
events = query_bucket(find_bucket("aw-watcher-window_"));
events = filter_keyvals(events, "app", ["VSCode", "Terminal"]);
duration = sum_durations(events);
RETURN = {"duration": duration};
```

**AFK Time Calculation:**
```javascript
not_afk = query_bucket(find_bucket("aw-watcher-afk_"));
not_afk = filter_keyvals(not_afk, "status", ["not-afk"]);
active_time = sum_durations(not_afk);
RETURN = {"active_time": active_time};
```

**Browser Tab Analysis:**
```javascript
web_events = query_bucket(find_bucket("aw-watcher-web-"));
web_events = filter_period_intersect(web_events, {start}, {end});
web_events = merge_events_by_keys(web_events, ["url"]);
web_events = sort_by_duration(web_events);
web_events = limit_events(web_events, 20);
RETURN = web_events;
```

---

## Python Client Examples

### Basic Setup

```python
from aw_client import ActivityWatchClient
from datetime import datetime, timedelta

# Initialize client
client = ActivityWatchClient("my-script")

# Or with custom host
client = ActivityWatchClient("my-script", host="localhost", port=5600)
```

### Bucket Operations

```python
# Get all buckets
buckets = client.get_buckets()

# Create bucket
bucket_id = f"my-bucket_{client.client_hostname}"
client.create_bucket(
    bucket_id,
    event_type="app.usage",
    queued=True
)

# Delete bucket
client.delete_bucket(bucket_id)
```

### Event Operations

```python
# Get events
events = client.get_events(
    bucket_id="aw-watcher-window_hostname",
    start=datetime.now() - timedelta(days=1),
    end=datetime.now()
)

# Insert event
event = {
    "timestamp": datetime.now(),
    "duration": 60,
    "data": {
        "app": "VSCode",
        "title": "main.py"
    }
}
client.insert_event(bucket_id, event)

# Send heartbeat
client.heartbeat(bucket_id, event, pulsetime=60)
```

### Querying Data

```python
# Simple query
query = """
events = query_bucket(find_bucket("aw-watcher-window_"));
RETURN = events;
"""

result = client.query(query, [(start_time, end_time)])

# Complex query with parameters
query = """
window_bucket = find_bucket("aw-watcher-window_");
events = query_bucket(window_bucket);
events = filter_period_intersect(events, {start}, {end});
events = merge_events_by_keys(events, ["app"]);
events = sort_by_duration(events);
RETURN = events;
"""

result = client.query(query, [(today_start, today_end)])
```

### Data Analysis with Pandas

```python
import pandas as pd
from aw_client import ActivityWatchClient

client = ActivityWatchClient()

# Get window events
bucket_id = f"aw-watcher-window_{client.client_hostname}"
events = client.get_events(bucket_id, limit=1000)

# Convert to DataFrame
df = pd.DataFrame([
    {
        "timestamp": e["timestamp"],
        "duration": e["duration"],
        **e["data"]
    }
    for e in events
])

# Analyze
print(df.groupby("app")["duration"].sum().sort_values(ascending=False))
```

---

## Data Management

### Data Location

**macOS:**
```
~/Library/Application Support/activitywatch/
├── aw-server/
│   └── peewee-sqlite.v2.db
└── aw-watcher-*/
```

**Linux:**
```
~/.local/share/activitywatch/
```

**Windows:**
```
%LOCALAPPDATA%\activitywatch\
```

### Backup Strategies

**Manual Backup:**
```bash
# macOS
cp -r ~/Library/Application\ Support/activitywatch ~/backups/aw-backup-$(date +%Y%m%d)

# Linux
cp -r ~/.local/share/activitywatch ~/backups/aw-backup-$(date +%Y%m%d)
```

**Automated Backup Script:**
```bash
#!/bin/bash
DATE=$(date +%Y%m%d)
BACKUP_DIR=~/backups/activitywatch
mkdir -p $BACKUP_DIR

# Stop server
pkill -f aw-server

# Backup
tar -czf $BACKUP_DIR/aw-backup-$DATE.tar.gz \
  ~/Library/Application\ Support/activitywatch/

# Restart server
/Applications/ActivityWatch.app/Contents/MacOS/aw-server &

# Cleanup old backups (keep 30 days)
find $BACKUP_DIR -name "aw-backup-*.tar.gz" -mtime +30 -delete
```

### Export All Data

```python
from aw_client import ActivityWatchClient
import json
from datetime import datetime

client = ActivityWatchClient()
buckets = client.get_buckets()

data = {}
for bucket_id, bucket_info in buckets.items():
    print(f"Exporting {bucket_id}...")
    events = client.get_events(bucket_id)
    data[bucket_id] = {
        "info": bucket_info,
        "events": events
    }

with open(f'activitywatch_export_{datetime.now():%Y%m%d}.json', 'w') as f:
    json.dump(data, f, indent=2, default=str)
```

### Database Maintenance

```bash
# Check database size
du -h ~/Library/Application\ Support/activitywatch/aw-server/peewee-sqlite.v2.db

# Vacuum database (reduce size)
sqlite3 ~/Library/Application\ Support/activitywatch/aw-server/peewee-sqlite.v2.db \
  "VACUUM;"

# Check integrity
sqlite3 ~/Library/Application\ Support/activitywatch/aw-server/peewee-sqlite.v2.db \
  "PRAGMA integrity_check;"
```

---

## Configuration

### Server Configuration

**Location:** `~/.config/activitywatch/aw-server/config.toml`

```toml
[server]
host = "127.0.0.1"  # Bind address (use 0.0.0.0 for network access)
port = 5600         # Server port
cors_origins = "*"  # CORS configuration

[storage]
# Database type (peewee-sqlite, mongodb, etc.)
type = "peewee"

[server-testing]
host = "127.0.0.1"
port = 5666  # Testing server on different port
```

### Watcher Configuration

**aw-watcher-afk:**
```toml
# ~/.config/activitywatch/aw-watcher-afk/config.toml
[aw-watcher-afk]
timeout = 180      # Seconds before AFK (default: 3 minutes)
poll_time = 5      # Poll interval in seconds
update_time = 1    # Update interval
```

**aw-watcher-window:**
```toml
# ~/.config/activitywatch/aw-watcher-window/config.toml
[aw-watcher-window]
poll_time = 1           # Poll interval in seconds
exclude_title = false   # Privacy: exclude window titles
strategy = "auto"       # Detection strategy (auto, xprop, etc.)
```

### Web UI Configuration

Access settings via: http://localhost:5600/#/settings

**Categories:**
- Create rules to categorize activities
- Pattern matching on app name, window title, URL

**Example Category:**
```json
{
  "name": "Programming",
  "rule": {
    "$type": "regex",
    "regex": "VSCode|Terminal|vim|emacs"
  },
  "data": {
    "color": "#4CAF50"
  }
}
```

---

## Troubleshooting

### Server Not Responding

```bash
# Check if running
ps aux | grep aw-server

# Check port
lsof -i :5600

# Restart server
pkill -f aw-server
/Applications/ActivityWatch.app/Contents/MacOS/aw-server --verbose
```

### Permission Issues

```bash
# Check data directory permissions
ls -la ~/Library/Application\ Support/activitywatch/

# Fix permissions
chmod -R 755 ~/Library/Application\ Support/activitywatch/
```

### Database Corruption

```bash
# Backup first!
cp peewee-sqlite.v2.db peewee-sqlite.v2.db.backup

# Check integrity
sqlite3 peewee-sqlite.v2.db "PRAGMA integrity_check;"

# If corrupted, export and reimport
# Export via API or client library
# Delete corrupted DB
# Reimport data
```

---

**Related Files:**
- Main Skill: [SKILL.md](SKILL.md)
- Integration Examples: [INTEGRATIONS.md](INTEGRATIONS.md)
