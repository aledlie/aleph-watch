#!/bin/bash
# Verify ActivityWatch browser extension is working

echo "🔍 Checking ActivityWatch Browser Extension Setup"
echo "=================================================="
echo ""

# Check if ActivityWatch server is running
echo -n "1. ActivityWatch server: "
if curl -s http://localhost:5600/api/0/info > /dev/null 2>&1; then
    echo "✅ Running"
else
    echo "❌ Not running"
    exit 1
fi

# Wait a moment for buckets to be created
echo ""
echo "2. Checking for browser extension buckets..."
sleep 2

# Check for web watcher buckets
WEB_BUCKETS=$(curl -s http://localhost:5600/api/0/buckets/ | jq -r 'keys[]' | grep -E "aw-watcher-web" || echo "")

if [ -z "$WEB_BUCKETS" ]; then
    echo "   ⏳ No web watcher buckets found yet"
    echo ""
    echo "   📝 Next steps:"
    echo "   1. Make sure you've installed the extension"
    echo "   2. Click the extension icon in Chrome toolbar"
    echo "   3. Verify server URL is: http://localhost:5600"
    echo "   4. Browse some websites in Chrome"
    echo "   5. Wait 30 seconds and run this script again"
    echo ""
    exit 0
else
    echo "   ✅ Browser extension bucket(s) found:"
    echo "$WEB_BUCKETS" | while read -r bucket; do
        echo "      • $bucket"
    done
fi

echo ""
echo "3. Checking for recent web events..."

# Check each web bucket for events
echo "$WEB_BUCKETS" | while read -r bucket; do
    EVENT_COUNT=$(curl -s "http://localhost:5600/api/0/buckets/$bucket/events" | jq 'length')

    if [ "$EVENT_COUNT" -gt 0 ]; then
        echo "   ✅ $bucket: $EVENT_COUNT events"

        # Show latest event
        LATEST=$(curl -s "http://localhost:5600/api/0/buckets/$bucket/events?limit=1" | jq -r '.[0].data | "\(.url // "N/A") - \(.title // "N/A")"')
        echo "      Latest: $LATEST"
    else
        echo "   ⏳ $bucket: No events yet (browse some websites and wait)"
    fi
done

echo ""
echo "=================================================="
echo "4. All ActivityWatch Buckets:"
curl -s http://localhost:5600/api/0/buckets/ | jq -r 'keys[]' | while read -r bucket; do
    EVENT_COUNT=$(curl -s "http://localhost:5600/api/0/buckets/$bucket/events" | jq 'length' 2>/dev/null || echo "0")

    if [[ $bucket == *"web"* ]]; then
        echo "   🌐 $bucket ($EVENT_COUNT events)"
    elif [[ $bucket == *"chrome-profiles"* ]]; then
        echo "   👤 $bucket ($EVENT_COUNT events)"
    elif [[ $bucket == *"terminal"* ]]; then
        echo "   🖥️  $bucket ($EVENT_COUNT events)"
    elif [[ $bucket == *"git"* ]]; then
        echo "   🔀 $bucket ($EVENT_COUNT events)"
    elif [[ $bucket == *"window"* ]]; then
        echo "   🪟 $bucket ($EVENT_COUNT events)"
    elif [[ $bucket == *"afk"* ]]; then
        echo "   ⏰ $bucket ($EVENT_COUNT events)"
    else
        echo "   📊 $bucket ($EVENT_COUNT events)"
    fi
done

echo ""
echo "=================================================="
echo "✅ Setup verification complete!"
echo ""
echo "📊 View your data: http://localhost:5600"
