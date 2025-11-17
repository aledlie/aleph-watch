#!/usr/bin/env python3
"""
ActivityWatch Chrome Profile & Google Account Watcher
Tracks active Chrome profiles and Google account identities
"""

from aw_client import ActivityWatchClient
from aw_core.models import Event
from datetime import datetime
import time
import os
import json
import sqlite3
import subprocess
from pathlib import Path

# Configuration
POLL_INTERVAL = 30  # seconds
PULSETIME = 120  # 2 minutes - merge profile sessions

# Chrome profile paths (macOS)
CHROME_BASE_PATH = Path.home() / "Library/Application Support/Google/Chrome"
CHROME_PROFILES = ["Default", "Profile 1", "Profile 2", "Profile 3", "Profile 4"]

def get_chrome_profiles():
    """Get list of Chrome profiles that exist"""
    profiles = []
    if CHROME_BASE_PATH.exists():
        for profile_name in CHROME_PROFILES:
            profile_path = CHROME_BASE_PATH / profile_name
            if profile_path.exists():
                profiles.append({
                    'name': profile_name,
                    'path': str(profile_path)
                })
    return profiles

def get_profile_info(profile_path):
    """Get profile information including Google account if available"""
    try:
        # Read Preferences file for profile info
        prefs_file = Path(profile_path) / "Preferences"
        if prefs_file.exists():
            with open(prefs_file, 'r') as f:
                prefs = json.load(f)

                # Get profile name
                profile_name = prefs.get('profile', {}).get('name', 'Unknown')

                # Try to get Google account info
                account_info = prefs.get('account_info', [])
                google_accounts = []

                if account_info:
                    for account in account_info:
                        email = account.get('email', '')
                        full_name = account.get('full_name', '')
                        if email:
                            google_accounts.append({
                                'email': email,
                                'name': full_name
                            })

                # Get signin info (alternative method)
                if not google_accounts:
                    signin_allowed = prefs.get('signin', {})
                    if signin_allowed:
                        # Try account_tracker_service_last_update
                        account_tracker = prefs.get('account_tracker_service_last_update', {})
                        if account_tracker:
                            for gaia_id, info in account_tracker.items():
                                if isinstance(info, dict):
                                    email = info.get('email', '')
                                    if email:
                                        google_accounts.append({
                                            'email': email,
                                            'name': ''
                                        })

                return {
                    'profile_name': profile_name,
                    'google_accounts': google_accounts,
                    'has_google_account': len(google_accounts) > 0
                }

        return None
    except Exception as e:
        print(f"Error reading profile {profile_path}: {e}")
        return None

def get_active_chrome_window():
    """Get the active Chrome window/tab title (macOS)"""
    try:
        script = '''
        tell application "System Events"
            if exists (processes where name is "Google Chrome") then
                tell process "Google Chrome"
                    if frontmost then
                        set windowTitle to name of front window
                        return windowTitle
                    end if
                end tell
            end if
        end tell
        return ""
        '''

        result = subprocess.run(
            ['osascript', '-e', script],
            capture_output=True,
            text=True,
            timeout=2
        )

        if result.returncode == 0:
            return result.stdout.strip()
        return None
    except:
        return None

def detect_google_account_from_title(title):
    """Try to detect Google account from window title"""
    # Gmail format: "Account Name - Gmail"
    # Google Drive: "Account Name - Google Drive"
    if title:
        if " - Gmail" in title or " - Google Drive" in title or " - Google" in title:
            parts = title.split(" - ")
            if len(parts) > 0:
                potential_account = parts[0]
                # Check if it looks like an email or name
                if "@" in potential_account or len(potential_account) > 3:
                    return potential_account
    return None

def get_chrome_activity():
    """Get current Chrome profile and Google account activity"""
    try:
        profiles = get_chrome_profiles()
        active_window = get_active_chrome_window()

        # Detect active profile (simplified - checks most recent)
        most_recent_profile = None
        most_recent_time = 0

        for profile in profiles:
            profile_path = profile['path']
            # Check Last Session file modification time
            last_session = Path(profile_path) / "Last Session"
            if last_session.exists():
                mod_time = last_session.stat().st_mtime
                if mod_time > most_recent_time:
                    most_recent_time = mod_time
                    most_recent_profile = profile

        if most_recent_profile:
            profile_info = get_profile_info(most_recent_profile['path'])

            if profile_info:
                # Try to detect account from window title
                detected_account = detect_google_account_from_title(active_window) if active_window else None

                return {
                    'chrome_profile': most_recent_profile['name'],
                    'profile_display_name': profile_info['profile_name'],
                    'google_accounts': profile_info['google_accounts'],
                    'active_window_title': active_window,
                    'detected_account': detected_account,
                    'has_google_account': profile_info['has_google_account'],
                    'chrome_is_active': active_window is not None
                }

        return None
    except Exception as e:
        print(f"Error getting Chrome activity: {e}")
        return None

def main():
    """Main watcher loop"""
    # Initialize client
    client = ActivityWatchClient("aw-watcher-chrome-profiles", testing=False)

    # Get hostname
    hostname = client.client_hostname
    bucket_id = f"aw-watcher-chrome-profiles_{hostname}"

    # Create bucket
    event_type = "chrome.profile.activity"
    try:
        client.create_bucket(bucket_id, event_type=event_type)
        print(f"✅ Created bucket: {bucket_id}")
    except Exception as e:
        print(f"Bucket already exists or error: {e}")

    print(f"🚀 Chrome profile watcher started (polling every {POLL_INTERVAL}s)")
    print(f"📊 Sending data to: http://localhost:5600")
    print(f"🪣 Bucket: {bucket_id}")
    print(f"📂 Chrome profiles found: {len(get_chrome_profiles())}")
    print("Press Ctrl+C to stop\n")

    last_data = None

    try:
        while True:
            # Get Chrome activity
            chrome_activity = get_chrome_activity()

            if chrome_activity and chrome_activity['chrome_is_active']:
                # Convert to string for comparison
                current_data_str = json.dumps(chrome_activity, sort_keys=True)

                # Only send event if data changed or Chrome is active
                if current_data_str != last_data:
                    # Create event
                    event = Event(
                        timestamp=datetime.now(),
                        duration=0,
                        data=chrome_activity
                    )

                    # Send heartbeat
                    try:
                        client.heartbeat(bucket_id, event, pulsetime=PULSETIME)

                        timestamp_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        profile_str = f"{chrome_activity['profile_display_name']} ({chrome_activity['chrome_profile']})"

                        if chrome_activity['google_accounts']:
                            accounts_str = ", ".join([acc['email'] for acc in chrome_activity['google_accounts']])
                            print(f"🌐 [{timestamp_str}] {profile_str}")
                            print(f"   📧 Google Accounts: {accounts_str}")
                        else:
                            print(f"🌐 [{timestamp_str}] {profile_str} (No Google account)")

                        if chrome_activity['detected_account']:
                            print(f"   👤 Active: {chrome_activity['detected_account']}")

                        last_data = current_data_str
                    except Exception as e:
                        print(f"❌ Error sending heartbeat: {e}")

            # Wait before next poll
            time.sleep(POLL_INTERVAL)

    except KeyboardInterrupt:
        print("\n\n🛑 Chrome profile watcher stopped")

if __name__ == "__main__":
    main()
