#!/usr/bin/env python3
"""
ActivityWatch Git/GitHub Watcher
Tracks git repository activity, branches, commits, and GitHub interactions
"""

from aw_client import ActivityWatchClient
from aw_core.models import Event
from datetime import datetime
import time
import os
import subprocess
import json

# Configuration
POLL_INTERVAL = 30  # seconds (less frequent for git)
PULSETIME = 300  # 5 minutes - merge git sessions

def run_git_command(cmd):
    """Run a git command and return output"""
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=2,
            cwd=os.getcwd()
        )
        if result.returncode == 0:
            return result.stdout.strip()
        return None
    except:
        return None

def get_git_info():
    """Get comprehensive git repository information"""
    try:
        # Check if in git repository
        toplevel = run_git_command(['git', 'rev-parse', '--show-toplevel'])
        if not toplevel:
            return None

        # Get repository name
        repo_name = os.path.basename(toplevel)

        # Get current branch
        branch = run_git_command(['git', 'rev-parse', '--abbrev-ref', 'HEAD'])

        # Get remote URL
        remote_url = run_git_command(['git', 'remote', 'get-url', 'origin'])

        # Parse GitHub info from remote URL
        github_repo = None
        github_owner = None
        if remote_url and 'github.com' in remote_url:
            # Handle both HTTPS and SSH URLs
            if remote_url.startswith('https://github.com/'):
                parts = remote_url.replace('https://github.com/', '').replace('.git', '').split('/')
            elif remote_url.startswith('git@github.com:'):
                parts = remote_url.replace('git@github.com:', '').replace('.git', '').split('/')
            else:
                parts = []

            if len(parts) >= 2:
                github_owner = parts[0]
                github_repo = parts[1]

        # Get status (modified files count)
        status_output = run_git_command(['git', 'status', '--porcelain'])
        if status_output:
            modified_files = len(status_output.split('\n'))
            has_changes = True
        else:
            modified_files = 0
            has_changes = False

        # Get last commit info
        last_commit_hash = run_git_command(['git', 'rev-parse', '--short', 'HEAD'])
        last_commit_msg = run_git_command(['git', 'log', '-1', '--pretty=%s'])
        last_commit_author = run_git_command(['git', 'log', '-1', '--pretty=%an'])

        # Check if ahead/behind remote
        tracking_branch = run_git_command(['git', 'rev-parse', '--abbrev-ref', '@{upstream}'])
        commits_ahead = 0
        commits_behind = 0

        if tracking_branch:
            ahead_output = run_git_command(['git', 'rev-list', '--count', f'{tracking_branch}..HEAD'])
            behind_output = run_git_command(['git', 'rev-list', '--count', f'HEAD..{tracking_branch}'])

            commits_ahead = int(ahead_output) if ahead_output else 0
            commits_behind = int(behind_output) if behind_output else 0

        return {
            'repo_name': repo_name,
            'repo_path': toplevel,
            'branch': branch,
            'remote_url': remote_url,
            'github_owner': github_owner,
            'github_repo': github_repo,
            'is_github': bool(github_owner and github_repo),
            'has_changes': has_changes,
            'modified_files': modified_files,
            'last_commit_hash': last_commit_hash,
            'last_commit_msg': last_commit_msg,
            'last_commit_author': last_commit_author,
            'commits_ahead': commits_ahead,
            'commits_behind': commits_behind
        }
    except Exception as e:
        print(f"Error getting git info: {e}")
        return None

def main():
    """Main watcher loop"""
    # Initialize client
    client = ActivityWatchClient("aw-watcher-git", testing=False)

    # Get hostname
    hostname = client.client_hostname
    bucket_id = f"aw-watcher-git_{hostname}"

    # Create bucket
    event_type = "git.activity"
    try:
        client.create_bucket(bucket_id, event_type=event_type)
        print(f"✅ Created bucket: {bucket_id}")
    except Exception as e:
        print(f"Bucket already exists or error: {e}")

    print(f"🚀 Git watcher started (polling every {POLL_INTERVAL}s)")
    print(f"📊 Sending data to: http://localhost:5600")
    print(f"🪣 Bucket: {bucket_id}")
    print("Press Ctrl+C to stop\n")

    last_repo = None

    try:
        while True:
            # Get git information
            git_info = get_git_info()

            if git_info:
                current_repo = f"{git_info['repo_name']}:{git_info['branch']}"

                # Only log if we're in a different repo/branch or have changes
                if current_repo != last_repo or git_info['has_changes']:
                    # Create event
                    event = Event(
                        timestamp=datetime.now(),
                        duration=0,
                        data=git_info
                    )

                    # Send heartbeat
                    try:
                        client.heartbeat(bucket_id, event, pulsetime=PULSETIME)

                        status_emoji = "🔴" if git_info['has_changes'] else "🟢"
                        github_info = f" (GitHub: {git_info['github_owner']}/{git_info['github_repo']})" if git_info['is_github'] else ""
                        ahead_behind = ""
                        if git_info['commits_ahead'] > 0:
                            ahead_behind += f" ↑{git_info['commits_ahead']}"
                        if git_info['commits_behind'] > 0:
                            ahead_behind += f" ↓{git_info['commits_behind']}"

                        timestamp_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        print(f"{status_emoji} [{timestamp_str}] {git_info['repo_name']} @ {git_info['branch']}{ahead_behind}{github_info}")
                        if git_info['has_changes']:
                            print(f"   📝 {git_info['modified_files']} file(s) modified")

                        last_repo = current_repo
                    except Exception as e:
                        print(f"❌ Error sending heartbeat: {e}")

            # Wait before next poll
            time.sleep(POLL_INTERVAL)

    except KeyboardInterrupt:
        print("\n\n🛑 Git watcher stopped")

if __name__ == "__main__":
    main()
