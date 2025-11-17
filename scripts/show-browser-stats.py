#!/usr/bin/env python3
"""
Show browser activity statistics
"""

from aw_client import ActivityWatchClient
from datetime import datetime, timedelta
from collections import defaultdict
from urllib.parse import urlparse

def main():
    client = ActivityWatchClient()

    # Find web watcher bucket
    buckets = client.get_buckets()
    web_bucket = None

    for bucket_id in buckets.keys():
        if "web" in bucket_id.lower():
            web_bucket = bucket_id
            break

    if not web_bucket:
        print("❌ No web watcher bucket found")
        print("Make sure the browser extension is installed and running")
        return

    print(f"📊 Browser Activity Statistics")
    print(f"{'=' * 60}\n")
    print(f"Bucket: {web_bucket}\n")

    # Get today's events
    today = datetime.now().replace(hour=0, minute=0, second=0)
    events = client.get_events(web_bucket, start=today)

    if not events:
        print("⏳ No browser events recorded today yet")
        print("\nTips:")
        print("  1. Browse some websites in Chrome")
        print("  2. Wait 10-30 seconds")
        print("  3. Run this script again")
        return

    # Analyze by domain
    by_domain = defaultdict(float)
    by_url = defaultdict(float)
    total_time = 0

    for e in events:
        url = e["data"].get("url", "")
        title = e["data"].get("title", "")
        duration = e["duration"]

        # Convert timedelta to seconds
        if hasattr(duration, 'total_seconds'):
            duration = duration.total_seconds()

        total_time += duration

        if url:
            # Extract domain
            try:
                domain = urlparse(url).netloc
                by_domain[domain] += duration
                by_url[url] = {
                    'duration': by_url.get(url, {'duration': 0})['duration'] + duration,
                    'title': title
                }
            except:
                pass

    print(f"📈 Summary:")
    print(f"  Total browsing time: {total_time/3600:.2f} hours ({total_time/60:.0f} minutes)")
    print(f"  Total events: {len(events)}")
    print(f"  Unique domains: {len(by_domain)}")
    print(f"  Unique pages: {len(by_url)}\n")

    # Top domains
    print(f"🌐 Top Domains Today:")
    for domain, duration in sorted(by_domain.items(), key=lambda x: x[1], reverse=True)[:10]:
        print(f"  {domain:40s} {duration/60:6.1f} min ({duration/3600:.2f}h)")

    # Top pages
    print(f"\n📄 Top Pages Today:")
    sorted_urls = sorted(by_url.items(), key=lambda x: x[1]['duration'], reverse=True)[:10]
    for url, data in sorted_urls:
        title = data['title'][:50] if data['title'] else "No title"
        duration = data['duration']
        print(f"  {duration/60:6.1f} min - {title}")
        print(f"           {url[:70]}")

if __name__ == "__main__":
    main()
