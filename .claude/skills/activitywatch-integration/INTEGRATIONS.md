# ActivityWatch Integration Examples

Complete examples for integrating ActivityWatch with external tools, automation, and analytics platforms.

## Table of Contents

- [Productivity Dashboard](#productivity-dashboard)
- [Slack Integration](#slack-integration)
- [Grafana & InfluxDB](#grafana--influxdb)
- [Google Sheets Export](#google-sheets-export)
- [Pomodoro Timer Integration](#pomodoro-timer-integration)
- [Git Commit Tracking](#git-commit-tracking)
- [Calendar Integration](#calendar-integration)
- [Custom Automation Scripts](#custom-automation-scripts)

---

## Productivity Dashboard

Create a daily productivity report with categorization and visualization.

```python
#!/usr/bin/env python3
from aw_client import ActivityWatchClient
from datetime import datetime, timedelta
import pandas as pd
import matplotlib.pyplot as plt

# Initialize client
client = ActivityWatchClient()
today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
tomorrow = today + timedelta(days=1)

# Get window events
bucket_id = f"aw-watcher-window_{client.client_hostname}"
events = client.get_events(bucket_id, start=today, end=tomorrow)

# Convert to DataFrame
df = pd.DataFrame([
    {
        "app": e["data"].get("app", "Unknown"),
        "title": e["data"].get("title", ""),
        "duration": e["duration"]
    }
    for e in events
])

# Categorize apps
productive_apps = ["VSCode", "Terminal", "iTerm", "PyCharm"]
communication_apps = ["Slack", "Discord", "Zoom", "Teams"]
browser_apps = ["Chrome", "Firefox", "Safari"]

df["category"] = "Other"
df.loc[df["app"].isin(productive_apps), "category"] = "Development"
df.loc[df["app"].isin(communication_apps), "category"] = "Communication"
df.loc[df["app"].isin(browser_apps), "category"] = "Browsing"

# Calculate stats
total_time = df["duration"].sum() / 3600  # hours
by_category = df.groupby("category")["duration"].sum() / 3600

print("📊 Daily Productivity Report")
print(f"{'='*50}")
print(f"Total active time: {total_time:.2f}h")
print(f"\nBy Category:")
for cat, hours in by_category.sort_values(ascending=False).items():
    percentage = (hours / total_time) * 100
    print(f"  {cat:15s}: {hours:5.2f}h ({percentage:5.1f}%)")

# Top applications
print(f"\nTop Applications:")
top_apps = df.groupby("app")["duration"].sum().sort_values(ascending=False).head(5)
for app, duration in top_apps.items():
    hours = duration / 3600
    print(f"  {app:15s}: {hours:5.2f}h")

# Create visualization
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

# Category pie chart
by_category.plot(kind="pie", ax=ax1, autopct="%1.1f%%")
ax1.set_title("Time by Category")
ax1.set_ylabel("")

# Top apps bar chart
top_apps.plot(kind="barh", ax=ax2)
ax2.set_title("Top Applications (seconds)")
ax2.set_xlabel("Duration (seconds)")

plt.tight_layout()
plt.savefig(f"productivity_{today:%Y%m%d}.png")
print(f"\n✅ Saved visualization to productivity_{today:%Y%m%d}.png")
```

---

## Slack Integration

Send daily summaries to Slack automatically.

```python
#!/usr/bin/env python3
import requests
from aw_client import ActivityWatchClient
from datetime import datetime, timedelta

def send_to_slack(webhook_url, message):
    """Send message to Slack via webhook"""
    payload = {
        "text": message,
        "username": "ActivityWatch Bot",
        "icon_emoji": ":clock:"
    }
    response = requests.post(webhook_url, json=payload)
    return response.status_code == 200

def get_daily_summary():
    """Get today's activity summary"""
    client = ActivityWatchClient()
    today = datetime.now().replace(hour=0, minute=0, second=0)

    bucket_id = f"aw-watcher-window_{client.client_hostname}"
    events = client.get_events(bucket_id, start=today)

    # Calculate stats
    total_duration = sum(e["duration"] for e in events) / 3600

    # Group by app
    by_app = {}
    for e in events:
        app = e["data"].get("app", "Unknown")
        by_app[app] = by_app.get(app, 0) + e["duration"]

    # Top 5 apps
    top_apps = sorted(by_app.items(), key=lambda x: x[1], reverse=True)[:5]

    # Format message
    message = f"📊 *Daily Activity Summary* ({today:%Y-%m-%d})\n\n"
    message += f"⏱️ Total Active Time: *{total_duration:.1f} hours*\n\n"
    message += "*Top Applications:*\n"

    for i, (app, duration) in enumerate(top_apps, 1):
        hours = duration / 3600
        message += f"{i}. {app}: {hours:.1f}h\n"

    return message

# Configuration
SLACK_WEBHOOK_URL = "https://hooks.slack.com/services/YOUR/WEBHOOK/URL"

# Send summary
summary = get_daily_summary()
if send_to_slack(SLACK_WEBHOOK_URL, summary):
    print("✅ Sent summary to Slack")
else:
    print("❌ Failed to send to Slack")
```

**Automate with cron:**
```bash
# Run daily at 6 PM
0 18 * * * /usr/bin/python3 /path/to/slack_summary.py
```

---

## Grafana & InfluxDB

Export ActivityWatch data to InfluxDB for Grafana dashboards.

**Install activitywatch-exporter:**
```bash
pip install activitywatch-exporter
```

**Configure:**
```bash
# /etc/aw-exporter.conf
[activitywatch]
url = http://localhost:5600

[influxdb]
host = localhost
port = 8086
database = activitywatch
username = admin
password = your_password

[export]
interval = 3600  # Export every hour
```

**Run exporter:**
```bash
activitywatch-exporter --config /etc/aw-exporter.conf
```

**InfluxDB Queries for Grafana:**
```sql
-- Total active time per day
SELECT sum("duration") FROM "window_events"
WHERE time >= now() - 30d
GROUP BY time(1d)

-- Top applications
SELECT sum("duration") FROM "window_events"
WHERE time >= now() - 7d
GROUP BY "app"
ORDER BY sum DESC
LIMIT 10

-- Hourly activity pattern
SELECT sum("duration") FROM "window_events"
WHERE time >= now() - 7d
GROUP BY time(1h)
```

---

## Google Sheets Export

Export daily summaries to Google Sheets for tracking.

```python
#!/usr/bin/env python3
from aw_client import ActivityWatchClient
from datetime import datetime, timedelta
import gspread
from oauth2client.service_account import ServiceAccountCredentials

def export_to_sheets(date, data):
    """Export data to Google Sheets"""
    # Setup credentials
    scope = [
        "https://spreadsheets.google.com/feeds",
        "https://www.googleapis.com/auth/drive"
    ]
    creds = ServiceAccountCredentials.from_json_keyfile_name(
        "credentials.json", scope
    )
    client = gspread.authorize(creds)

    # Open sheet
    sheet = client.open("ActivityWatch Tracking").sheet1

    # Append row
    row = [
        date.strftime("%Y-%m-%d"),
        data["total_hours"],
        data["productive_hours"],
        data["top_app"],
        data["notes"]
    ]
    sheet.append_row(row)

# Get today's data
client = ActivityWatchClient()
today = datetime.now().replace(hour=0, minute=0, second=0)
tomorrow = today + timedelta(days=1)

bucket_id = f"aw-watcher-window_{client.client_hostname}"
events = client.get_events(bucket_id, start=today, end=tomorrow)

# Process data
total_hours = sum(e["duration"] for e in events) / 3600

productive_apps = ["VSCode", "Terminal", "PyCharm"]
productive_hours = sum(
    e["duration"] for e in events
    if e["data"].get("app") in productive_apps
) / 3600

# Find top app
by_app = {}
for e in events:
    app = e["data"].get("app", "Unknown")
    by_app[app] = by_app.get(app, 0) + e["duration"]
top_app = max(by_app.items(), key=lambda x: x[1])[0] if by_app else "None"

# Export
data = {
    "total_hours": round(total_hours, 2),
    "productive_hours": round(productive_hours, 2),
    "top_app": top_app,
    "notes": ""
}

export_to_sheets(today, data)
print(f"✅ Exported data for {today:%Y-%m-%d}")
```

---

## Pomodoro Timer Integration

Track Pomodoro sessions in ActivityWatch.

```python
#!/usr/bin/env python3
from aw_client import ActivityWatchClient
from datetime import datetime
import time

class PomodoroTracker:
    def __init__(self):
        self.client = ActivityWatchClient("pomodoro-tracker")
        self.bucket_id = f"pomodoro_{self.client.client_hostname}"

        # Create bucket if doesn't exist
        self.client.create_bucket(
            self.bucket_id,
            event_type="pomodoro",
            queued=True
        )

    def start_session(self, task_name, duration_minutes=25):
        """Start a Pomodoro session"""
        print(f"🍅 Starting Pomodoro: {task_name} ({duration_minutes} min)")

        start_time = datetime.now()
        event = {
            "timestamp": start_time,
            "duration": 0,
            "data": {
                "task": task_name,
                "type": "pomodoro",
                "planned_duration": duration_minutes * 60
            }
        }

        # Track session with heartbeats
        for i in range(duration_minutes):
            time.sleep(60)  # Wait 1 minute
            self.client.heartbeat(
                self.bucket_id,
                event,
                pulsetime=120  # 2 minute pulse
            )
            print(f"⏱️  {i+1}/{duration_minutes} minutes")

        print(f"✅ Pomodoro completed: {task_name}")

    def start_break(self, duration_minutes=5):
        """Start a break"""
        print(f"☕ Starting break ({duration_minutes} min)")

        event = {
            "timestamp": datetime.now(),
            "duration": 0,
            "data": {
                "type": "break",
                "planned_duration": duration_minutes * 60
            }
        }

        for i in range(duration_minutes):
            time.sleep(60)
            self.client.heartbeat(self.bucket_id, event, pulsetime=120)

        print("✅ Break completed")

# Usage
tracker = PomodoroTracker()

# Work session
tracker.start_session("Write documentation", duration_minutes=25)
tracker.start_break(duration_minutes=5)

# Another session
tracker.start_session("Code review", duration_minutes=25)
tracker.start_break(duration_minutes=15)  # Long break
```

---

## Git Commit Tracking

Track Git commits alongside ActivityWatch data.

```python
#!/usr/bin/env python3
from aw_client import ActivityWatchClient
from datetime import datetime
import subprocess
import os

class GitCommitTracker:
    def __init__(self, repo_path):
        self.repo_path = repo_path
        self.client = ActivityWatchClient("git-commit-tracker")
        self.bucket_id = f"git-commits_{self.client.client_hostname}"

        self.client.create_bucket(
            self.bucket_id,
            event_type="git.commit",
            queued=True
        )

    def track_commit(self, commit_hash):
        """Track a Git commit"""
        os.chdir(self.repo_path)

        # Get commit info
        log_format = "%H%n%an%n%ae%n%at%n%s"
        result = subprocess.run(
            ["git", "log", "-1", f"--format={log_format}", commit_hash],
            capture_output=True,
            text=True
        )

        lines = result.stdout.strip().split("\n")
        commit_hash, author, email, timestamp, message = lines

        # Get diff stats
        stats = subprocess.run(
            ["git", "show", "--stat", "--format=", commit_hash],
            capture_output=True,
            text=True
        )

        # Create event
        event = {
            "timestamp": datetime.fromtimestamp(int(timestamp)),
            "duration": 0,
            "data": {
                "commit_hash": commit_hash,
                "author": author,
                "email": email,
                "message": message,
                "stats": stats.stdout
            }
        }

        self.client.insert_event(self.bucket_id, event)
        print(f"✅ Tracked commit: {commit_hash[:7]} - {message}")

    def track_recent_commits(self, days=1):
        """Track recent commits"""
        os.chdir(self.repo_path)

        # Get commits from last N days
        result = subprocess.run(
            ["git", "log", f"--since={days}.days.ago", "--format=%H"],
            capture_output=True,
            text=True
        )

        commit_hashes = result.stdout.strip().split("\n")

        for commit_hash in commit_hashes:
            if commit_hash:
                self.track_commit(commit_hash)

# Usage
tracker = GitCommitTracker("/path/to/your/repo")
tracker.track_recent_commits(days=7)
```

**Git Post-Commit Hook:**
```bash
#!/bin/bash
# .git/hooks/post-commit

COMMIT_HASH=$(git rev-parse HEAD)
python3 /path/to/git_commit_tracker.py --commit "$COMMIT_HASH"
```

---

## Calendar Integration

Sync ActivityWatch data with calendar events.

```python
#!/usr/bin/env python3
from aw_client import ActivityWatchClient
from datetime import datetime, timedelta
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

def sync_with_calendar():
    """Sync ActivityWatch data with Google Calendar"""
    # Initialize clients
    aw_client = ActivityWatchClient()

    # Google Calendar setup
    creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    service = build("calendar", "v3", credentials=creds)

    # Get today's events from ActivityWatch
    today = datetime.now().replace(hour=0, minute=0, second=0)
    tomorrow = today + timedelta(days=1)

    bucket_id = f"aw-watcher-window_{aw_client.client_hostname}"
    events = aw_client.get_events(bucket_id, start=today, end=tomorrow)

    # Group by hour
    by_hour = {}
    for e in events:
        hour = datetime.fromisoformat(e["timestamp"]).replace(minute=0, second=0)
        app = e["data"].get("app", "Unknown")
        duration = e["duration"]

        if hour not in by_hour:
            by_hour[hour] = {}
        by_hour[hour][app] = by_hour[hour].get(app, 0) + duration

    # Create calendar events
    for hour, apps in by_hour.items():
        # Find dominant app for this hour
        dominant_app = max(apps.items(), key=lambda x: x[1])

        if dominant_app[1] > 1800:  # More than 30 minutes
            event = {
                "summary": f"Working on {dominant_app[0]}",
                "description": "Tracked by ActivityWatch",
                "start": {
                    "dateTime": hour.isoformat(),
                    "timeZone": "America/New_York"
                },
                "end": {
                    "dateTime": (hour + timedelta(hours=1)).isoformat(),
                    "timeZone": "America/New_York"
                }
            }

            # Create event
            service.events().insert(calendarId="primary", body=event).execute()
            print(f"✅ Created calendar event: {hour:%H:00} - {dominant_app[0]}")

sync_with_calendar()
```

---

## Custom Automation Scripts

**Weekly Report Email:**
```python
#!/usr/bin/env python3
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from aw_client import ActivityWatchClient
from datetime import datetime, timedelta

def send_weekly_report():
    client = ActivityWatchClient()

    # Get last week's data
    end = datetime.now()
    start = end - timedelta(days=7)

    bucket_id = f"aw-watcher-window_{client.client_hostname}"
    events = client.get_events(bucket_id, start=start, end=end)

    # Calculate stats
    total_hours = sum(e["duration"] for e in events) / 3600

    by_app = {}
    for e in events:
        app = e["data"].get("app", "Unknown")
        by_app[app] = by_app.get(app, 0) + e["duration"]

    top_apps = sorted(by_app.items(), key=lambda x: x[1], reverse=True)[:10]

    # Create email
    msg = MIMEMultipart()
    msg["From"] = "activitywatch@example.com"
    msg["To"] = "you@example.com"
    msg["Subject"] = f"Weekly ActivityWatch Report - Week of {start:%Y-%m-%d}"

    body = f"""
    Weekly Activity Report
    =====================

    Total Active Time: {total_hours:.1f} hours
    Average per day: {total_hours/7:.1f} hours

    Top Applications:
    """

    for i, (app, duration) in enumerate(top_apps, 1):
        hours = duration / 3600
        body += f"\n{i}. {app}: {hours:.1f}h"

    msg.attach(MIMEText(body, "plain"))

    # Send email
    with smtplib.SMTP("smtp.gmail.com", 587) as server:
        server.starttls()
        server.login("your-email@gmail.com", "your-password")
        server.send_message(msg)

    print("✅ Sent weekly report")

send_weekly_report()
```

---

**Related Files:**
- Main Skill: [SKILL.md](SKILL.md)
- API Reference: [API_REFERENCE.md](API_REFERENCE.md)
