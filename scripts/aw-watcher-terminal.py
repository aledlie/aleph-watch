#!/usr/bin/env python3
"""
ActivityWatch Terminal Watcher
Tracks terminal activity including current directory, shell, and active process
"""

from aw_client import ActivityWatchClient
from aw_core.models import Event
from datetime import datetime
import time
import os
import subprocess
import psutil

# Configuration
POLL_INTERVAL = 10  # seconds
PULSETIME = 60  # seconds - events within this time are merged

def get_terminal_info():
    """Get current terminal information"""
    try:
        # Get current shell
        shell = os.environ.get('SHELL', 'unknown').split('/')[-1]

        # Get current working directory
        cwd = os.getcwd()

        # Get current user
        user = os.environ.get('USER', 'unknown')

        # Try to get the active terminal process
        terminal_app = os.environ.get('TERM_PROGRAM', 'Terminal')

        # Check if in git repository
        try:
            git_result = subprocess.run(
                ['git', 'rev-parse', '--show-toplevel'],
                capture_output=True,
                text=True,
                timeout=1
            )
            if git_result.returncode == 0:
                git_repo = git_result.stdout.strip().split('/')[-1]
                in_git_repo = True
            else:
                git_repo = None
                in_git_repo = False
        except:
            git_repo = None
            in_git_repo = False

        return {
            'shell': shell,
            'cwd': cwd,
            'user': user,
            'terminal_app': terminal_app,
            'git_repo': git_repo,
            'in_git_repo': in_git_repo
        }
    except Exception as e:
        print(f"Error getting terminal info: {e}")
        return None

def main():
    """Main watcher loop"""
    # Initialize client
    client = ActivityWatchClient("aw-watcher-terminal", testing=False)

    # Get hostname
    hostname = client.client_hostname
    bucket_id = f"aw-watcher-terminal_{hostname}"

    # Create bucket
    event_type = "terminal.activity"
    try:
        client.create_bucket(bucket_id, event_type=event_type)
        print(f"✅ Created bucket: {bucket_id}")
    except Exception as e:
        print(f"Bucket already exists or error: {e}")

    print(f"🚀 Terminal watcher started (polling every {POLL_INTERVAL}s)")
    print(f"📊 Sending data to: http://localhost:5600")
    print(f"🪣 Bucket: {bucket_id}")
    print("Press Ctrl+C to stop\n")

    try:
        while True:
            # Get terminal information
            terminal_info = get_terminal_info()

            if terminal_info:
                # Create event
                event = Event(
                    timestamp=datetime.now(),
                    duration=0,
                    data=terminal_info
                )

                # Send heartbeat (will merge with previous event if within pulsetime)
                try:
                    client.heartbeat(bucket_id, event, pulsetime=PULSETIME)
                    timestamp_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    print(f"💓 [{timestamp_str}] {terminal_info['terminal_app']}: {terminal_info['cwd']}" +
                          (f" (git: {terminal_info['git_repo']})" if terminal_info['git_repo'] else ""))
                except Exception as e:
                    print(f"❌ Error sending heartbeat: {e}")

            # Wait before next poll
            time.sleep(POLL_INTERVAL)

    except KeyboardInterrupt:
        print("\n\n🛑 Terminal watcher stopped")

if __name__ == "__main__":
    main()
