"""
Tweet capture script - captures tweets from X and stores them on Walrus.

Supports TWO modes:
1. xurl mode: Uses xurl CLI to fetch tweets (need xurl auth setup)
2. Manual mode: Accepts tweets as CLI arguments (for testing)

Usage:
    python scripts/capture_tweet.py xurl <handle> <count>
    python scripts/capture_tweet.py manual "tweet text" "author" "tweet_url"
"""
import json
import subprocess
import sys
import os
from datetime import datetime, timezone

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.walrus_handler import store_tweet
from backend.tatum_handler import record_blob_onchain


BLOB_STORE_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data", "blobs.json"
)


def load_blobs():
    """Load existing blob records."""
    if os.path.exists(BLOB_STORE_FILE):
        with open(BLOB_STORE_FILE, "r") as f:
            return json.load(f)
    return []


def save_blob(record):
    """Save blob record to local store."""
    blobs = load_blobs()
    blobs.append(record)
    os.makedirs(os.path.dirname(BLOB_STORE_FILE), exist_ok=True)
    with open(BLOB_STORE_FILE, "w") as f:
        json.dump(blobs, f, indent=2, ensure_ascii=False)
    return record


def capture_from_xurl(handle: str, count: int = 5):
    """Capture recent tweets from a user using xurl CLI."""
    try:
        result = subprocess.run(
            ["xurl", "user", handle, "-n", str(count)],
            capture_output=True, text=True, timeout=30
        )
        if result.returncode != 0:
            return {"error": f"xurl failed: {result.stderr}"}
        
        data = json.loads(result.stdout)
        tweets = data.get("data", [])
        if not tweets:
            return {"error": f"No tweets found for @{handle}"}
        
        results = []
        for tweet in tweets:
            tweet_data = {
                "text": tweet.get("text", ""),
                "author": handle,
                "author_id": tweet.get("author_id", ""),
                "tweet_id": tweet.get("id", ""),
                "tweet_url": f"https://x.com/{handle}/status/{tweet.get('id', '')}",
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "stored_at": datetime.now(timezone.utc).isoformat(),
                "source": "xurl",
            }
            
            walrus_result = store_tweet(tweet_data)
            if walrus_result.get("success"):
                # Record on-chain intent
                onchain = record_blob_onchain(
                    walrus_result["blob_id"], tweet_data
                )
                walrus_result["onchain"] = onchain
            
            save_blob(walrus_result)
            results.append(walrus_result)
        
        return {"success": True, "count": len(results), "results": results}
    
    except subprocess.TimeoutExpired:
        return {"error": "xurl timed out"}
    except FileNotFoundError:
        return {"error": "xurl not installed. Run: npm install -g @xdevplatform/xurl"}
    except json.JSONDecodeError as e:
        return {"error": f"Failed to parse xurl output: {e}"}


def capture_manual(text: str, author: str, tweet_url: str = ""):
    """Store a manual tweet entry."""
    tweet_data = {
        "text": text,
        "author": author,
        "author_id": author,
        "tweet_id": "",
        "tweet_url": tweet_url or f"https://x.com/{author}",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "stored_at": datetime.now(timezone.utc).isoformat(),
        "source": "manual",
    }
    
    walrus_result = store_tweet(tweet_data)
    if walrus_result.get("success"):
        onchain = record_blob_onchain(
            walrus_result["blob_id"], tweet_data
        )
        walrus_result["onchain"] = onchain
    
    save_blob(walrus_result)
    return walrus_result


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python scripts/capture_tweet.py xurl <handle> [count]")
        print('  python scripts/capture_tweet.py manual "text" "author" ["tweet_url"]')
        sys.exit(1)
    
    mode = sys.argv[1]
    
    if mode == "xurl":
        if len(sys.argv) < 3:
            print("Error: Need handle")
            sys.exit(1)
        handle = sys.argv[2]
        count = int(sys.argv[3]) if len(sys.argv) > 3 else 5
        result = capture_from_xurl(handle, count)
    elif mode == "manual":
        if len(sys.argv) < 4:
            print("Error: Need text and author")
            sys.exit(1)
        text = sys.argv[2]
        author = sys.argv[3]
        tweet_url = sys.argv[4] if len(sys.argv) > 4 else ""
        result = capture_manual(text, author, tweet_url)
    else:
        print(f"Unknown mode: {mode}")
        sys.exit(1)
    
    print(json.dumps(result, indent=2, ensure_ascii=False))
