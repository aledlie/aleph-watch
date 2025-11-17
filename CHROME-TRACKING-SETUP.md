# Chrome Activity & Google Account Tracking Setup

Complete guide for tracking Chrome browser activity and Google account identities with ActivityWatch.

## 🎯 What Gets Tracked

### 1. Browser Extension (aw-watcher-web)
- **Websites visited** (URLs, domains, page titles)
- **Time spent** on each website
- **Active tab** tracking
- **Incognito mode** support (optional)
- **Multiple Chrome profiles** supported

### 2. Chrome Profile & Google Account Watcher (Custom)
- **Active Chrome profile** (Default, Profile 1, etc.)
- **Google account identities** signed into each profile
- **Profile display names**
- **Active Google account** detection from window titles
- **Profile switching** tracking

## 📥 Installation

### Step 1: Install Browser Extension

#### Option A: Chrome Web Store (Recommended)
1. Open Chrome and visit:
   ```
   https://chrome.google.com/webstore/detail/activitywatch-web-watcher/nglaklhklhcoonedhgnpgddginnjdadi
   ```

2. Click "Add to Chrome"

3. Click "Add extension"

4. The extension icon will appear in your toolbar

#### Option B: Manual Installation (Latest Version)
1. Download the latest release:
   ```bash
   # Visit GitHub releases page
   open https://github.com/ActivityWatch/aw-watcher-web/releases/latest
   ```

2. Download the `.zip` file for Chrome

3. Extract the zip file

4. In Chrome, navigate to `chrome://extensions/`

5. Enable "Developer mode" (toggle in top right)

6. Click "Load unpacked"

7. Select the extracted folder

### Step 2: Configure Browser Extension

1. Click the ActivityWatch extension icon in Chrome toolbar

2. Extension settings:
   - **Server URL:** `http://localhost:5600` (default)
   - **Poll interval:** 10 seconds (default)
   - **Track incognito:** Enable if desired

3. Click "Save"

4. Verify connection:
   - Extension icon should show green dot when connected
   - Visit http://localhost:5600 to verify buckets created

### Step 3: Start Chrome Profile Watcher

The custom Chrome profile watcher is already installed. Start it:

```bash
# Start all watchers (includes Chrome profile watcher)
./scripts/start-custom-watchers.sh all

# Or start only Chrome profile watcher
./scripts/start-custom-watchers.sh chrome
```

### Step 4: Verify Setup

```bash
# Check watcher status
./scripts/start-custom-watchers.sh status

# Check buckets created
curl -s http://localhost:5600/api/0/buckets/ | jq 'keys' | grep -E "(web|chrome)"

# View Chrome profile watcher logs
tail -f ~/Library/Application\ Support/activitywatch/logs/aw-watcher-chrome-profiles.log
```

## 📊 What Data Looks Like

### Browser Extension Data
```json
{
  "url": "https://github.com/ActivityWatch/activitywatch",
  "title": "ActivityWatch - GitHub",
  "audible": false,
  "incognito": false,
  "tabCount": 5
}
```

### Chrome Profile Watcher Data
```json
{
  "chrome_profile": "Profile 1",
  "profile_display_name": "Work Account",
  "google_accounts": [
    {
      "email": "work@company.com",
      "name": "John Doe"
    }
  ],
  "active_window_title": "Gmail - work@company.com",
  "detected_account": "work@company.com",
  "has_google_account": true,
  "chrome_is_active": true
}
```

## 🔍 Querying Your Data

### View Browser Activity

```bash
# Get latest web events
curl -s "http://localhost:5600/api/0/buckets/aw-watcher-web-chrome/events?limit=10" | jq

# Get Chrome profile events
curl -s "http://localhost:5600/api/0/buckets/aw-watcher-chrome-profiles_MacBook-Air-2.local/events?limit=10" | jq
```

### Python Analysis - Time per Website

```python
from aw_client import ActivityWatchClient
from datetime import datetime, timedelta
from collections import defaultdict

client = ActivityWatchClient()

# Get today's web activity
today = datetime.now().replace(hour=0, minute=0, second=0)
bucket_id = "aw-watcher-web-chrome"  # or find it dynamically

try:
    events = client.get_events(bucket_id, start=today)

    # Analyze by domain
    by_domain = defaultdict(float)
    for e in events:
        url = e["data"].get("url", "")
        if url:
            # Extract domain
            from urllib.parse import urlparse
            domain = urlparse(url).netloc
            by_domain[domain] += e["duration"]

    # Print top domains
    print("🌐 Top websites today:")
    for domain, duration in sorted(by_domain.items(), key=lambda x: x[1], reverse=True)[:15]:
        print(f"  {domain}: {duration/3600:.2f}h ({duration/60:.0f} min)")

except Exception as e:
    print(f"Error: {e}")
    print("Make sure browser extension is installed and has tracked data")
```

### Python Analysis - Google Account Usage

```python
from aw_client import ActivityWatchClient
from datetime import datetime, timedelta

client = ActivityWatchClient()

# Get today's Chrome profile activity
today = datetime.now().replace(hour=0, minute=0, second=0)
bucket_id = f"aw-watcher-chrome-profiles_{client.client_hostname}"

try:
    events = client.get_events(bucket_id, start=today)

    # Analyze by Google account
    by_account = {}
    by_profile = {}

    for e in events:
        # Profile usage
        profile = e["data"].get("profile_display_name", "Unknown")
        by_profile[profile] = by_profile.get(profile, 0) + e["duration"]

        # Google account usage
        accounts = e["data"].get("google_accounts", [])
        for account in accounts:
            email = account.get("email", "Unknown")
            by_account[email] = by_account.get(email, 0) + e["duration"]

    # Print results
    print("👤 Google Account Usage Today:")
    for email, duration in sorted(by_account.items(), key=lambda x: x[1], reverse=True):
        print(f"  {email}: {duration/3600:.2f}h")

    print("\n📂 Chrome Profile Usage:")
    for profile, duration in sorted(by_profile.items(), key=lambda x: x[1], reverse=True):
        print(f"  {profile}: {duration/3600:.2f}h")

except Exception as e:
    print(f"Error: {e}")
    print("Chrome profile watcher may not have collected data yet")
```

### Combined Analysis - Website + Account Context

```python
from aw_client import ActivityWatchClient
from datetime import datetime
import pandas as pd

client = ActivityWatchClient()

# Get both web and profile events
today = datetime.now().replace(hour=0, minute=0, second=0)

web_bucket = "aw-watcher-web-chrome"
profile_bucket = f"aw-watcher-chrome-profiles_{client.client_hostname}"

# Get events
try:
    web_events = client.get_events(web_bucket, start=today)
    profile_events = client.get_events(profile_bucket, start=today)

    # Create DataFrame for analysis
    web_df = pd.DataFrame([
        {
            'timestamp': e['timestamp'],
            'duration': e['duration'],
            'url': e['data'].get('url', ''),
            'title': e['data'].get('title', '')
        }
        for e in web_events
    ])

    # Analyze Google products usage
    google_products = {
        'Gmail': 'mail.google.com',
        'Drive': 'drive.google.com',
        'Docs': 'docs.google.com',
        'Sheets': 'sheets.google.com',
        'YouTube': 'youtube.com',
        'Calendar': 'calendar.google.com',
        'Meet': 'meet.google.com'
    }

    print("📊 Google Products Usage:")
    for product, domain in google_products.items():
        product_time = web_df[web_df['url'].str.contains(domain, na=False)]['duration'].sum()
        if product_time > 0:
            print(f"  {product}: {product_time/3600:.2f}h")

except Exception as e:
    print(f"Error: {e}")
```

## 🎨 Advanced Use Cases

### 1. Track Work vs Personal Browsing

Create Chrome profiles:
- **Work Profile:** Signed into work Google account
- **Personal Profile:** Signed into personal Google account

The Chrome profile watcher will automatically track which account you're using.

Query example:
```python
# Filter events by Google account
work_events = [e for e in profile_events
               if any('work@company.com' in acc.get('email', '')
                     for acc in e['data'].get('google_accounts', []))]

work_time = sum(e['duration'] for e in work_events)
print(f"Work account usage: {work_time/3600:.2f}h")
```

### 2. Productivity Tracking

Categorize websites in ActivityWatch Web UI:

1. Open http://localhost:5600/#/settings
2. Go to "Categories"
3. Create categories:

```json
{
  "name": "Development",
  "rule": {
    "$type": "regex",
    "regex": "github\\.com|stackoverflow\\.com|docs\\..*"
  }
}
```

```json
{
  "name": "Social Media",
  "rule": {
    "$type": "regex",
    "regex": "twitter\\.com|facebook\\.com|instagram\\.com|reddit\\.com"
  }
}
```

### 3. Multi-Account Context Switching Analysis

Track how often you switch between Google accounts:

```python
# Detect account switches
switches = []
prev_account = None

for e in sorted(profile_events, key=lambda x: x['timestamp']):
    accounts = e['data'].get('google_accounts', [])
    if accounts:
        current_account = accounts[0]['email']
        if prev_account and current_account != prev_account:
            switches.append({
                'time': e['timestamp'],
                'from': prev_account,
                'to': current_account
            })
        prev_account = current_account

print(f"Account switches today: {len(switches)}")
```

## ⚙️ Configuration

### Browser Extension Settings

Access via extension popup:
- **Poll interval:** How often to check active tab (default: 10s)
- **Idle timeout:** Time before considering user idle (default: 180s)
- **Track incognito:** Enable to track private browsing
- **Ignored URLs:** Regex patterns for URLs to ignore

### Chrome Profile Watcher Settings

Edit `scripts/aw-watcher-chrome-profiles.py`:

```python
# Polling interval (how often to check)
POLL_INTERVAL = 30  # seconds

# Merge window (events within this time are merged)
PULSETIME = 120  # 2 minutes

# Chrome profiles to check (add more if you have them)
CHROME_PROFILES = ["Default", "Profile 1", "Profile 2", "Profile 3"]
```

## 🔒 Privacy Considerations

### What's Tracked
- ✅ URLs you visit
- ✅ Page titles
- ✅ Time spent on each page
- ✅ Google account emails (from Chrome profile data)
- ✅ Chrome profile names

### What's NOT Tracked
- ❌ Page content
- ❌ Form data or passwords
- ❌ Cookies (except for account detection)
- ❌ Downloads
- ❌ Browsing history beyond ActivityWatch

### Data Storage
- All data stored **locally** in ActivityWatch database
- No cloud sync by default
- Database location: `~/Library/Application Support/activitywatch/aw-server/`

### Sensitive URLs
To ignore sensitive URLs, add regex patterns to browser extension settings:

```
^https?://.*bank.*
^https?://.*private.*
```

## 🚀 Auto-Start Setup

### Browser Extension
- Extension auto-starts with Chrome
- Reconnects to ActivityWatch server automatically

### Chrome Profile Watcher
Add to LaunchAgent (if not already done):

```bash
# Already included if you followed CUSTOM-WATCHERS-QUICKSTART.md
# The LaunchAgent starts all watchers including Chrome profile watcher
```

## 📈 Dashboard Ideas

### Create Custom Queries in Web UI

1. **Daily Website Summary:**
   - Top 10 websites
   - Total browsing time
   - Category breakdown

2. **Google Account Context:**
   - Time per account
   - Account switching frequency
   - Products used per account

3. **Work-Life Balance:**
   - Work profile vs Personal profile time
   - Work hours browsing
   - After-hours activity

## 🛠️ Troubleshooting

### Browser Extension Not Connecting

1. **Check ActivityWatch server:**
   ```bash
   curl http://localhost:5600/api/0/info
   ```

2. **Check extension settings:**
   - Click extension icon
   - Verify server URL is `http://localhost:5600`
   - Check for green connection indicator

3. **Restart Chrome** and try again

### Chrome Profile Watcher Not Detecting Accounts

1. **Check Chrome profile location:**
   ```bash
   ls ~/Library/Application\ Support/Google/Chrome/
   ```

2. **Verify profiles exist:**
   - Should see "Default", "Profile 1", etc.

3. **Check if signed into Google:**
   - Open Chrome Settings
   - Verify Google account is signed in

4. **Check watcher logs:**
   ```bash
   tail -f ~/Library/Application\ Support/activitywatch/logs/aw-watcher-chrome-profiles.log
   ```

### No Data Appearing

1. **Verify buckets created:**
   ```bash
   curl http://localhost:5600/api/0/buckets/ | jq
   ```
   Should see:
   - `aw-watcher-web-chrome`
   - `aw-watcher-chrome-profiles_[hostname]`

2. **Check for events:**
   ```bash
   curl -s "http://localhost:5600/api/0/buckets/aw-watcher-web-chrome/events" | jq 'length'
   ```

3. **Restart everything:**
   ```bash
   ./scripts/start-custom-watchers.sh restart
   # Also restart Chrome
   ```

## 📚 Additional Resources

- **Browser Extension GitHub:** https://github.com/ActivityWatch/aw-watcher-web
- **Chrome Web Store:** https://chrome.google.com/webstore/detail/activitywatch-web-watcher/nglaklhklhcoonedhgnpgddginnjdadi
- **ActivityWatch Docs:** https://docs.activitywatch.net/

## 🎯 Quick Command Reference

```bash
# Start Chrome profile watcher
./scripts/start-custom-watchers.sh chrome

# Start all watchers (includes Chrome)
./scripts/start-custom-watchers.sh all

# Check status
./scripts/start-custom-watchers.sh status

# View Chrome profile logs
tail -f ~/Library/Application\ Support/activitywatch/logs/aw-watcher-chrome-profiles.log

# Query browser data
curl -s "http://localhost:5600/api/0/buckets/aw-watcher-web-chrome/events?limit=5" | jq

# Query Chrome profile data
curl -s "http://localhost:5600/api/0/buckets/aw-watcher-chrome-profiles_MacBook-Air-2.local/events?limit=5" | jq
```

---

**Setup Status:**
- Chrome Profile Watcher: ✅ Installed (ready to start)
- Browser Extension: ⏳ Needs manual installation
- Auto-start: ✅ Configured (when LaunchAgent is loaded)

**Next Steps:**
1. Install browser extension from Chrome Web Store
2. Start Chrome profile watcher: `./scripts/start-custom-watchers.sh all`
3. Browse for a few minutes
4. Check data in Web UI: http://localhost:5600
