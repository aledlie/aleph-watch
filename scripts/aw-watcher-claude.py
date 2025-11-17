#!/usr/bin/env python3
"""
ActivityWatch Claude Code Activity Watcher
Tracks Claude Code sessions, tool usage, and AI-assisted development work
"""

from aw_client import ActivityWatchClient
from aw_core.models import Event
from datetime import datetime
import time
import os
import json
import subprocess
from pathlib import Path
from collections import defaultdict

# Configuration
POLL_INTERVAL = 15  # seconds
PULSETIME = 180  # 3 minutes - merge Claude sessions
SESSION_TIMEOUT = 300  # 5 minutes of inactivity = session end

# Claude Code detection patterns
CLAUDE_PROCESSES = ["claude", "Claude"]
CLAUDE_APP_PATHS = [
    "/Applications/Claude.app",
    "Claude Code",
    "claude-code"
]

class ClaudeActivityTracker:
    def __init__(self):
        self.last_activity_time = None
        self.current_session = None
        self.tool_usage = defaultdict(int)
        self.files_accessed = set()
        self.session_start = None

    def is_claude_running(self):
        """Check if Claude Code is currently running"""
        try:
            # Check for Claude process
            result = subprocess.run(
                ['pgrep', '-f', 'claude'],
                capture_output=True,
                text=True,
                timeout=2
            )
            return result.returncode == 0
        except:
            return False

    def get_active_window_title(self):
        """Get the active window title (macOS)"""
        try:
            script = '''
            tell application "System Events"
                set frontApp to first application process whose frontmost is true
                set appName to name of frontApp
                try
                    set windowTitle to name of front window of frontApp
                    return appName & " - " & windowTitle
                on error
                    return appName
                end try
            end tell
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

    def is_claude_active(self):
        """Check if Claude Code window is active"""
        title = self.get_active_window_title()
        if title:
            # Check for Claude in window title or app name
            title_lower = title.lower()
            return any(pattern.lower() in title_lower for pattern in CLAUDE_PROCESSES + ["claude code"])
        return False

    def detect_tool_usage(self):
        """Detect recent tool usage by monitoring file changes"""
        tool_activity = {}

        try:
            # Get current working directory
            cwd = os.getcwd()

            # Check for recent file modifications (last 60 seconds)
            recent_files = []
            cutoff_time = time.time() - 60

            for root, dirs, files in os.walk(cwd):
                # Skip hidden directories and common ignore patterns
                dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ['node_modules', 'venv', '__pycache__']]

                for file in files:
                    if file.startswith('.'):
                        continue

                    file_path = os.path.join(root, file)
                    try:
                        mtime = os.path.getmtime(file_path)
                        if mtime > cutoff_time:
                            recent_files.append({
                                'path': file_path,
                                'mtime': mtime,
                                'name': file
                            })
                    except:
                        continue

            # Infer tool usage from file patterns
            if recent_files:
                tool_activity['files_modified'] = len(recent_files)
                tool_activity['recent_files'] = [f['name'] for f in sorted(recent_files, key=lambda x: x['mtime'], reverse=True)[:5]]

                # Detect file types
                file_types = defaultdict(int)
                for f in recent_files:
                    ext = Path(f['name']).suffix
                    if ext:
                        file_types[ext] += 1

                tool_activity['file_types'] = dict(file_types)

        except Exception as e:
            pass

        return tool_activity

    def get_project_context(self):
        """Get current project context"""
        try:
            cwd = os.getcwd()
            project_name = os.path.basename(cwd)

            # Check if in git repository
            git_result = subprocess.run(
                ['git', 'rev-parse', '--show-toplevel'],
                capture_output=True,
                text=True,
                timeout=1
            )

            in_git_repo = git_result.returncode == 0
            if in_git_repo:
                repo_path = git_result.stdout.strip()
                project_name = os.path.basename(repo_path)

            return {
                'project_name': project_name,
                'working_directory': cwd,
                'in_git_repo': in_git_repo
            }
        except:
            return {
                'project_name': 'Unknown',
                'working_directory': os.getcwd(),
                'in_git_repo': False
            }

    def get_claude_activity(self):
        """Get current Claude Code activity"""
        # Check if Claude is active
        is_active = self.is_claude_active()
        is_running = self.is_claude_running()

        if not is_active and not is_running:
            # Claude not active - check for session timeout
            if self.last_activity_time:
                inactive_time = time.time() - self.last_activity_time
                if inactive_time > SESSION_TIMEOUT:
                    self.current_session = None
                    self.session_start = None
            return None

        # Update last activity time
        self.last_activity_time = time.time()

        # Start new session if needed
        if not self.current_session:
            self.session_start = datetime.now()
            self.current_session = {
                'session_id': int(time.time()),
                'start_time': self.session_start.isoformat()
            }

        # Get tool usage and project context
        tool_activity = self.detect_tool_usage()
        project_context = self.get_project_context()

        # Get window title for additional context
        window_title = self.get_active_window_title()

        # Calculate session duration
        session_duration = 0
        if self.session_start:
            session_duration = (datetime.now() - self.session_start).total_seconds()

        return {
            'claude_is_active': is_active,
            'claude_is_running': is_running,
            'session_id': self.current_session.get('session_id'),
            'session_duration': session_duration,
            'window_title': window_title,
            'project_name': project_context['project_name'],
            'working_directory': project_context['working_directory'],
            'in_git_repo': project_context['in_git_repo'],
            'files_modified': tool_activity.get('files_modified', 0),
            'recent_files': tool_activity.get('recent_files', []),
            'file_types': tool_activity.get('file_types', {}),
            'timestamp': datetime.now().isoformat()
        }

def main():
    """Main watcher loop"""
    # Initialize client
    client = ActivityWatchClient("aw-watcher-claude", testing=False)

    # Get hostname
    hostname = client.client_hostname
    bucket_id = f"aw-watcher-claude_{hostname}"

    # Create bucket
    event_type = "claude.activity"
    try:
        client.create_bucket(bucket_id, event_type=event_type)
        print(f"✅ Created bucket: {bucket_id}")
    except Exception as e:
        print(f"Bucket already exists or error: {e}")

    print(f"🚀 Claude activity watcher started (polling every {POLL_INTERVAL}s)")
    print(f"📊 Sending data to: http://localhost:5600")
    print(f"🪣 Bucket: {bucket_id}")
    print(f"🤖 Monitoring Claude Code sessions and tool usage")
    print("Press Ctrl+C to stop\n")

    tracker = ClaudeActivityTracker()
    last_data = None

    try:
        while True:
            # Get Claude activity
            claude_activity = tracker.get_claude_activity()

            if claude_activity:
                # Convert to string for comparison
                current_data_str = json.dumps({
                    k: v for k, v in claude_activity.items()
                    if k not in ['timestamp', 'session_duration']
                }, sort_keys=True)

                # Only send event if data changed or Claude is active
                if current_data_str != last_data or claude_activity['claude_is_active']:
                    # Create event
                    event = Event(
                        timestamp=datetime.now(),
                        duration=0,
                        data=claude_activity
                    )

                    # Send heartbeat
                    try:
                        client.heartbeat(bucket_id, event, pulsetime=PULSETIME)

                        timestamp_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        status_emoji = "🟢" if claude_activity['claude_is_active'] else "🟡"

                        session_info = ""
                        if claude_activity['session_duration'] > 0:
                            session_mins = claude_activity['session_duration'] / 60
                            session_info = f" (Session: {session_mins:.1f}m)"

                        print(f"{status_emoji} [{timestamp_str}] {claude_activity['project_name']}{session_info}")

                        if claude_activity['files_modified'] > 0:
                            print(f"   📝 {claude_activity['files_modified']} files modified")
                            if claude_activity['recent_files']:
                                print(f"   📄 Recent: {', '.join(claude_activity['recent_files'][:3])}")

                        if claude_activity['file_types']:
                            types_str = ', '.join([f"{ext}({count})" for ext, count in list(claude_activity['file_types'].items())[:3]])
                            print(f"   🔧 Types: {types_str}")

                        last_data = current_data_str
                    except Exception as e:
                        print(f"❌ Error sending heartbeat: {e}")

            # Wait before next poll
            time.sleep(POLL_INTERVAL)

    except KeyboardInterrupt:
        print("\n\n🛑 Claude activity watcher stopped")

        # Print session summary if there was a session
        if tracker.current_session and tracker.session_start:
            duration = (datetime.now() - tracker.session_start).total_seconds()
            print(f"\n📊 Session Summary:")
            print(f"   Duration: {duration/60:.1f} minutes")
            print(f"   Session ID: {tracker.current_session['session_id']}")

if __name__ == "__main__":
    main()
