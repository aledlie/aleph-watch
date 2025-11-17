#!/usr/bin/env python3
"""
ActivityWatch Claude Code Tool Usage Tracker
Tracks specific Claude tool usage patterns (Read, Write, Edit, Bash, etc.)
"""

from aw_client import ActivityWatchClient
from aw_core.models import Event
from datetime import datetime
import time
import os
import json
import subprocess
from pathlib import Path
from collections import defaultdict, deque

# Configuration
POLL_INTERVAL = 10  # seconds
PULSETIME = 120  # 2 minutes - merge tool usage sessions

# Tool detection patterns
TOOL_PATTERNS = {
    'Read': ['.py', '.ts', '.js', '.tsx', '.md', '.json', '.yaml', '.toml'],
    'Write': ['new file', 'created'],
    'Edit': ['modified', 'updated'],
    'Bash': ['.sh', 'executed', 'command'],
    'WebSearch': ['search', 'query'],
    'Task': ['agent', 'subprocess']
}

class ClaudeToolTracker:
    def __init__(self):
        self.tool_usage_history = deque(maxlen=100)
        self.session_tools = defaultdict(int)
        self.files_by_tool = defaultdict(list)
        self.last_check_time = time.time()

    def detect_recent_file_changes(self):
        """Detect recent file changes to infer tool usage"""
        detected_tools = defaultdict(int)
        recent_files = []

        try:
            cwd = os.getcwd()
            cutoff_time = self.last_check_time

            for root, dirs, files in os.walk(cwd):
                # Skip common ignore patterns
                dirs[:] = [d for d in dirs if not d.startswith('.') and
                          d not in ['node_modules', 'venv', '__pycache__', 'dist', 'build']]

                for file in files:
                    if file.startswith('.'):
                        continue

                    file_path = os.path.join(root, file)
                    try:
                        stat_info = os.stat(file_path)
                        mtime = stat_info.st_mtime
                        ctime = stat_info.st_ctime

                        # Check if file was modified or created recently
                        if mtime > cutoff_time or ctime > cutoff_time:
                            is_new = ctime > cutoff_time
                            relative_path = os.path.relpath(file_path, cwd)

                            file_info = {
                                'path': relative_path,
                                'name': file,
                                'is_new': is_new,
                                'mtime': mtime
                            }
                            recent_files.append(file_info)

                            # Infer tool usage
                            if is_new:
                                detected_tools['Write'] += 1
                                self.files_by_tool['Write'].append(relative_path)
                            else:
                                detected_tools['Edit'] += 1
                                self.files_by_tool['Edit'].append(relative_path)

                            # Check for specific file types (Read inference)
                            ext = Path(file).suffix
                            if ext in ['.md', '.txt', '.json', '.yaml', '.toml']:
                                detected_tools['Read'] += 1

                    except Exception as e:
                        continue

            # Update last check time
            self.last_check_time = time.time()

        except Exception as e:
            print(f"Error detecting file changes: {e}")

        return {
            'detected_tools': dict(detected_tools),
            'recent_files': recent_files
        }

    def detect_bash_activity(self):
        """Detect if bash commands were likely executed"""
        bash_indicators = 0

        try:
            # Check for recently modified shell scripts
            cwd = os.getcwd()
            for root, dirs, files in os.walk(cwd):
                dirs[:] = [d for d in dirs if not d.startswith('.')]

                for file in files:
                    if file.endswith('.sh'):
                        file_path = os.path.join(root, file)
                        try:
                            mtime = os.path.getmtime(file_path)
                            if mtime > self.last_check_time - POLL_INTERVAL:
                                bash_indicators += 1
                        except:
                            continue

            # Check for log files (might indicate command output)
            log_patterns = ['*.log', 'output.txt', 'result.txt']
            for pattern in log_patterns:
                for file_path in Path(cwd).rglob(pattern):
                    try:
                        if file_path.stat().st_mtime > self.last_check_time - POLL_INTERVAL:
                            bash_indicators += 1
                    except:
                        continue

        except Exception as e:
            pass

        return bash_indicators

    def is_claude_active(self):
        """Check if Claude Code window is active"""
        try:
            script = '''
            tell application "System Events"
                set frontApp to first application process whose frontmost is true
                set appName to name of frontApp
                return appName
            end tell
            '''

            result = subprocess.run(
                ['osascript', '-e', script],
                capture_output=True,
                text=True,
                timeout=2
            )

            if result.returncode == 0:
                app_name = result.stdout.strip().lower()
                return 'claude' in app_name
            return False
        except:
            return False

    def get_project_info(self):
        """Get current project information"""
        try:
            cwd = os.getcwd()
            project_name = os.path.basename(cwd)

            # Check for git repo
            try:
                git_result = subprocess.run(
                    ['git', 'rev-parse', '--show-toplevel'],
                    capture_output=True,
                    text=True,
                    timeout=1
                )
                if git_result.returncode == 0:
                    repo_path = git_result.stdout.strip()
                    project_name = os.path.basename(repo_path)
            except:
                pass

            return {
                'project_name': project_name,
                'working_directory': cwd
            }
        except:
            return {
                'project_name': 'Unknown',
                'working_directory': os.getcwd()
            }

    def get_tool_activity(self):
        """Get current tool usage activity"""
        # Check if Claude is active
        claude_active = self.is_claude_active()

        # Detect file changes (implies tool usage)
        file_activity = self.detect_recent_file_changes()
        detected_tools = file_activity['detected_tools']
        recent_files = file_activity['recent_files']

        # Check for bash activity
        bash_count = self.detect_bash_activity()
        if bash_count > 0:
            detected_tools['Bash'] = bash_count

        # Get project info
        project_info = self.get_project_info()

        # Update session tools
        for tool, count in detected_tools.items():
            self.session_tools[tool] += count

        # Only return data if there's activity
        if detected_tools or claude_active:
            return {
                'claude_active': claude_active,
                'tools_used': detected_tools,
                'total_tools_session': dict(self.session_tools),
                'recent_files_count': len(recent_files),
                'recent_files': [f['path'] for f in recent_files[:5]],
                'project_name': project_info['project_name'],
                'working_directory': project_info['working_directory'],
                'file_types_modified': self._get_file_types(recent_files)
            }

        return None

    def _get_file_types(self, files):
        """Get file type breakdown"""
        type_counts = defaultdict(int)
        for f in files:
            ext = Path(f['name']).suffix
            if ext:
                type_counts[ext] += 1
        return dict(type_counts)

def main():
    """Main watcher loop"""
    # Initialize client
    client = ActivityWatchClient("aw-watcher-claude-tools", testing=False)

    # Get hostname
    hostname = client.client_hostname
    bucket_id = f"aw-watcher-claude-tools_{hostname}"

    # Create bucket
    event_type = "claude.tools"
    try:
        client.create_bucket(bucket_id, event_type=event_type)
        print(f"✅ Created bucket: {bucket_id}")
    except Exception as e:
        print(f"Bucket already exists or error: {e}")

    print(f"🚀 Claude tool usage watcher started (polling every {POLL_INTERVAL}s)")
    print(f"📊 Sending data to: http://localhost:5600")
    print(f"🪣 Bucket: {bucket_id}")
    print(f"🔧 Tracking: Read, Write, Edit, Bash, and more")
    print("Press Ctrl+C to stop\n")

    tracker = ClaudeToolTracker()

    try:
        while True:
            # Get tool activity
            tool_activity = tracker.get_tool_activity()

            if tool_activity and (tool_activity['tools_used'] or tool_activity['claude_active']):
                # Create event
                event = Event(
                    timestamp=datetime.now(),
                    duration=0,
                    data=tool_activity
                )

                # Send heartbeat
                try:
                    client.heartbeat(bucket_id, event, pulsetime=PULSETIME)

                    timestamp_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    status = "🤖" if tool_activity['claude_active'] else "💤"

                    print(f"{status} [{timestamp_str}] {tool_activity['project_name']}")

                    if tool_activity['tools_used']:
                        tools_str = ', '.join([f"{tool}({count})" for tool, count in tool_activity['tools_used'].items()])
                        print(f"   🔧 Tools: {tools_str}")

                    if tool_activity['recent_files']:
                        files_preview = ', '.join(tool_activity['recent_files'][:3])
                        if len(tool_activity['recent_files']) > 3:
                            files_preview += f" (+{len(tool_activity['recent_files']) - 3} more)"
                        print(f"   📄 Files: {files_preview}")

                except Exception as e:
                    print(f"❌ Error sending heartbeat: {e}")

            # Wait before next poll
            time.sleep(POLL_INTERVAL)

    except KeyboardInterrupt:
        print("\n\n🛑 Claude tool usage watcher stopped")

        # Print session summary
        if tracker.session_tools:
            print(f"\n📊 Session Tool Usage Summary:")
            for tool, count in sorted(tracker.session_tools.items(), key=lambda x: x[1], reverse=True):
                print(f"   {tool}: {count} times")

if __name__ == "__main__":
    main()
