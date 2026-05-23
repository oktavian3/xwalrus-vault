#!/usr/bin/env python3
"""
Cron job: periodically capture tweets from monitored X accounts
and store them on Walrus.

Usage: python scripts/cron_capture.py

Configure via environment variables:
  X_MONITOR_ACCOUNTS: comma-separated handles to watch
  TATUM_API_KEY: your Tatum API key
"""
import json
import os
import sys
import subprocess
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

BLOB_STORE_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data", "blobs.json"
)


def load_blobs():
    if os.path.exists(BLOB_STORE_FILE):
        with open(BLOB_STORE_FILE, "r") as f:
            return json.load(f)
    return []


def get_existing_ids():
    """Get set of existing tweet IDs to avoid duplicates."""
    blobs = load_blobs()
    existing = set()
    for b in blobs:
        tid = b.get("tweet", {}).get("tweet_id")
        if tid:
            existing.add(tid)
    return existing


def capture_using_xurl(handle, count=10):
    """Capture tweets using xurl CLI."""
    try:
        result = subprocess.run(
            ["xurl", "user", handle, "-n", str(count)],
            capture_output=True, text=True, timeout=60
        )
        if result.returncode != 0:
            print(f"  xurl error for @{handle}: {result.stderr[:100]}")
            return []
        
        data = json.loads(result.stdout)
        return data.get("data", [])
    except Exception as e:
        print(f"  Error capturing @{handle}: {e}")
        return []


def store_tweet_to_walrus(tweet_data):
    """Store a tweet to Walrus."""
    from backend.walrus_handler import store_tweet
    result = store_tweet(tweet_data)
    
    if result.get("success"):
        # Save to local store
        blobs = load_blobs()
        blobs.append(result)
        os.makedirs(os.path.dirname(BLOB_STORE_FILE), exist_ok=True)
        with open(BLOB_STORE_FILE, "w") as f:
            json.dump(blobs, f, indent=2, ensure_ascii=False)
        return result
    return result


def main():
    accounts_str = os.environ.get("X_MONITOR_ACCOUNTS", "")
    if not accounts_str:
        print("❌ No accounts to monitor. Set X_MONITOR_ACCOUNTS env var.")
        return
    
    accounts = [a.strip() for a in accounts_str.split(",") if a.strip()]
    existing_ids = get_existing_ids()
    print(f"🔍 Monitoring {len(accounts)} accounts: {', '.join(accounts)}")
    print(f"📚 Existing blobs: {len(existing_ids)}")
    
    total_new = 0
    for handle in accounts:
        print(f"\n📱 Checking @{handle}...")
        tweets = capture_using_xurl(handle)
        if not tweets:
            print(f"  ⏭ No tweets found or xurl not configured")
            continue
        
        new_count = 0
        for tweet in tweets:
            tweet_id = tweet.get("id", "")
            if tweet_id in existing_ids:
                continue
            
            tweet_data = {
                "text": tweet.get("text", ""),
                "author": handle,
                "author_id": tweet.get("author_id", ""),
                "tweet_id": tweet_id,
                "tweet_url": f"https://x.com/{handle}/status/{tweet_id}",
                "timestamp": tweet.get("created_at", datetime.now(timezone.utc).isoformat()),
                "stored_at": datetime.now(timezone.utc).isoformat(),
                "source": "cron",
            }
            
            result = store_tweet_to_walrus(tweet_data)
            if result.get("success"):
                new_count += 1
                total_new += 1
                print(f"  ✅ Stored: {tweet_data['text'][:60]}...")
        
        if new_count == 0:
            print(f"  ⏭ No new tweets")
    
    print(f"\n📊 Report: {total_new} new tweets stored to Walrus")


if __name__ == "__main__":
    main()
