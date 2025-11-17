#!/bin/bash
# Start custom ActivityWatch watchers
# Usage: ./start-custom-watchers.sh [terminal|git|all]

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
VENV_PYTHON="$PROJECT_DIR/venv/bin/python3"
LOG_DIR="$HOME/Library/Application Support/activitywatch/logs"
mkdir -p "$LOG_DIR"

# Check if venv exists
if [ ! -f "$VENV_PYTHON" ]; then
    echo "❌ Virtual environment not found at $PROJECT_DIR/venv"
    echo "Please run: cd $PROJECT_DIR && python3 -m venv venv && source venv/bin/activate && pip install aw-client psutil"
    exit 1
fi

start_terminal_watcher() {
    echo "🚀 Starting terminal watcher..."
    "$VENV_PYTHON" "$SCRIPT_DIR/aw-watcher-terminal.py" > "$LOG_DIR/aw-watcher-terminal.log" 2>&1 &
    echo $! > "$LOG_DIR/aw-watcher-terminal.pid"
    echo "✅ Terminal watcher started (PID: $(cat "$LOG_DIR/aw-watcher-terminal.pid"))"
    echo "   Log: $LOG_DIR/aw-watcher-terminal.log"
}

start_git_watcher() {
    echo "🚀 Starting git watcher..."
    "$VENV_PYTHON" "$SCRIPT_DIR/aw-watcher-git.py" > "$LOG_DIR/aw-watcher-git.log" 2>&1 &
    echo $! > "$LOG_DIR/aw-watcher-git.pid"
    echo "✅ Git watcher started (PID: $(cat "$LOG_DIR/aw-watcher-git.pid"))"
    echo "   Log: $LOG_DIR/aw-watcher-git.log"
}

start_chrome_watcher() {
    echo "🚀 Starting Chrome profile watcher..."
    "$VENV_PYTHON" "$SCRIPT_DIR/aw-watcher-chrome-profiles.py" > "$LOG_DIR/aw-watcher-chrome-profiles.log" 2>&1 &
    echo $! > "$LOG_DIR/aw-watcher-chrome-profiles.pid"
    echo "✅ Chrome profile watcher started (PID: $(cat "$LOG_DIR/aw-watcher-chrome-profiles.pid"))"
    echo "   Log: $LOG_DIR/aw-watcher-chrome-profiles.log"
}

start_claude_watcher() {
    echo "🚀 Starting Claude activity watcher..."
    "$VENV_PYTHON" "$SCRIPT_DIR/aw-watcher-claude.py" > "$LOG_DIR/aw-watcher-claude.log" 2>&1 &
    echo $! > "$LOG_DIR/aw-watcher-claude.pid"
    echo "✅ Claude activity watcher started (PID: $(cat "$LOG_DIR/aw-watcher-claude.pid"))"
    echo "   Log: $LOG_DIR/aw-watcher-claude.log"
}

start_claude_tools_watcher() {
    echo "🚀 Starting Claude tool usage watcher..."
    "$VENV_PYTHON" "$SCRIPT_DIR/aw-watcher-claude-tools.py" > "$LOG_DIR/aw-watcher-claude-tools.log" 2>&1 &
    echo $! > "$LOG_DIR/aw-watcher-claude-tools.pid"
    echo "✅ Claude tool usage watcher started (PID: $(cat "$LOG_DIR/aw-watcher-claude-tools.pid"))"
    echo "   Log: $LOG_DIR/aw-watcher-claude-tools.log"
}

stop_watchers() {
    echo "🛑 Stopping custom watchers..."

    if [ -f "$LOG_DIR/aw-watcher-terminal.pid" ]; then
        kill $(cat "$LOG_DIR/aw-watcher-terminal.pid") 2>/dev/null
        rm "$LOG_DIR/aw-watcher-terminal.pid"
        echo "   Stopped terminal watcher"
    fi

    if [ -f "$LOG_DIR/aw-watcher-git.pid" ]; then
        kill $(cat "$LOG_DIR/aw-watcher-git.pid") 2>/dev/null
        rm "$LOG_DIR/aw-watcher-git.pid"
        echo "   Stopped git watcher"
    fi

    if [ -f "$LOG_DIR/aw-watcher-chrome-profiles.pid" ]; then
        kill $(cat "$LOG_DIR/aw-watcher-chrome-profiles.pid") 2>/dev/null
        rm "$LOG_DIR/aw-watcher-chrome-profiles.pid"
        echo "   Stopped Chrome profile watcher"
    fi

    if [ -f "$LOG_DIR/aw-watcher-claude.pid" ]; then
        kill $(cat "$LOG_DIR/aw-watcher-claude.pid") 2>/dev/null
        rm "$LOG_DIR/aw-watcher-claude.pid"
        echo "   Stopped Claude activity watcher"
    fi

    if [ -f "$LOG_DIR/aw-watcher-claude-tools.pid" ]; then
        kill $(cat "$LOG_DIR/aw-watcher-claude-tools.pid") 2>/dev/null
        rm "$LOG_DIR/aw-watcher-claude-tools.pid"
        echo "   Stopped Claude tool usage watcher"
    fi
}

status_watchers() {
    echo "📊 Custom Watcher Status:"
    echo ""

    if [ -f "$LOG_DIR/aw-watcher-terminal.pid" ]; then
        PID=$(cat "$LOG_DIR/aw-watcher-terminal.pid")
        if ps -p $PID > /dev/null 2>&1; then
            echo "✅ Terminal watcher: Running (PID: $PID)"
        else
            echo "❌ Terminal watcher: Stopped (stale PID file)"
        fi
    else
        echo "⚪ Terminal watcher: Not running"
    fi

    if [ -f "$LOG_DIR/aw-watcher-git.pid" ]; then
        PID=$(cat "$LOG_DIR/aw-watcher-git.pid")
        if ps -p $PID > /dev/null 2>&1; then
            echo "✅ Git watcher: Running (PID: $PID)"
        else
            echo "❌ Git watcher: Stopped (stale PID file)"
        fi
    else
        echo "⚪ Git watcher: Not running"
    fi

    if [ -f "$LOG_DIR/aw-watcher-chrome-profiles.pid" ]; then
        PID=$(cat "$LOG_DIR/aw-watcher-chrome-profiles.pid")
        if ps -p $PID > /dev/null 2>&1; then
            echo "✅ Chrome profile watcher: Running (PID: $PID)"
        else
            echo "❌ Chrome profile watcher: Stopped (stale PID file)"
        fi
    else
        echo "⚪ Chrome profile watcher: Not running"
    fi

    if [ -f "$LOG_DIR/aw-watcher-claude.pid" ]; then
        PID=$(cat "$LOG_DIR/aw-watcher-claude.pid")
        if ps -p $PID > /dev/null 2>&1; then
            echo "✅ Claude activity watcher: Running (PID: $PID)"
        else
            echo "❌ Claude activity watcher: Stopped (stale PID file)"
        fi
    else
        echo "⚪ Claude activity watcher: Not running"
    fi

    if [ -f "$LOG_DIR/aw-watcher-claude-tools.pid" ]; then
        PID=$(cat "$LOG_DIR/aw-watcher-claude-tools.pid")
        if ps -p $PID > /dev/null 2>&1; then
            echo "✅ Claude tool usage watcher: Running (PID: $PID)"
        else
            echo "❌ Claude tool usage watcher: Stopped (stale PID file)"
        fi
    else
        echo "⚪ Claude tool usage watcher: Not running"
    fi

    echo ""
    echo "Logs location: $LOG_DIR/"
}

case "${1:-all}" in
    terminal)
        start_terminal_watcher
        ;;
    git)
        start_git_watcher
        ;;
    chrome)
        start_chrome_watcher
        ;;
    claude)
        start_claude_watcher
        start_claude_tools_watcher
        ;;
    claude-activity)
        start_claude_watcher
        ;;
    claude-tools)
        start_claude_tools_watcher
        ;;
    all)
        start_terminal_watcher
        start_git_watcher
        start_chrome_watcher
        start_claude_watcher
        start_claude_tools_watcher
        ;;
    stop)
        stop_watchers
        ;;
    status)
        status_watchers
        ;;
    restart)
        stop_watchers
        sleep 2
        start_terminal_watcher
        start_git_watcher
        start_chrome_watcher
        start_claude_watcher
        start_claude_tools_watcher
        ;;
    *)
        echo "Usage: $0 [terminal|git|chrome|claude|claude-activity|claude-tools|all|stop|status|restart]"
        echo ""
        echo "Commands:"
        echo "  terminal       - Start only terminal watcher"
        echo "  git            - Start only git watcher"
        echo "  chrome         - Start only Chrome profile watcher"
        echo "  claude         - Start both Claude watchers (activity + tools)"
        echo "  claude-activity - Start only Claude activity watcher"
        echo "  claude-tools   - Start only Claude tool usage watcher"
        echo "  all            - Start all watchers (default)"
        echo "  stop           - Stop all watchers"
        echo "  status         - Show watcher status"
        echo "  restart        - Restart all watchers"
        exit 1
        ;;
esac
