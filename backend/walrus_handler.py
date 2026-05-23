"""
Walrus blob upload/download handler
"""
import json
from walrus import WalrusClient
from walrus.client import WalrusAPIError
from backend.config import WALRUS_PUBLISHER, WALRUS_AGGREGATOR

client = WalrusClient(
    publisher_base_url=WALRUS_PUBLISHER,
    aggregator_base_url=WALRUS_AGGREGATOR,
    timeout=60,
)


def store_tweet(tweet_data: dict) -> dict:
    """
    Store tweet data as a Walrus blob.
    
    Args:
        tweet_data: dict with keys 'text', 'author', 'tweet_url', 'timestamp'
    
    Returns:
        dict with blob_id, blob_url, and original tweet_data
    """
    blob_bytes = json.dumps(tweet_data, ensure_ascii=False).encode("utf-8")
    
    try:
        result = client.put_blob(blob_bytes, epochs=10)
    except WalrusAPIError as e:
        return {"error": str(e), "tweet": tweet_data}
    
    blob_id = (
        result.get("blobId")
        or result.get("newlyCreated", {}).get("blobObject", {}).get("blobId")
        or result.get("alreadyCertified", {}).get("blobId")
    )
    
    if not blob_id:
        return {"error": "No blob ID returned", "raw": result, "tweet": tweet_data}
    
    # Blob URL untuk diakses publik
    blob_url = f"https://aggregator.walrus-testnet.walrus.space/v1/{blob_id}"
    
    return {
        "success": True,
        "blob_id": blob_id,
        "blob_url": blob_url,
        "size": len(blob_bytes),
        "tweet": tweet_data,
        "raw": result,
    }


def retrieve_tweet(blob_id: str) -> dict:
    """
    Retrieve tweet data from a Walrus blob.
    """
    try:
        data = client.get_blob(blob_id)
    except WalrusAPIError as e:
        return {"error": str(e)}
    
    try:
        tweet_data = json.loads(data.decode("utf-8"))
        return {"success": True, "blob_id": blob_id, "tweet": tweet_data}
    except json.JSONDecodeError:
        return {
            "success": True,
            "blob_id": blob_id,
            "raw": data.decode("utf-8", errors="replace"),
        }


def get_blob_metadata(blob_id: str) -> dict:
    """Get metadata for a Walrus blob."""
    try:
        meta = client.get_blob_metadata(blob_id)
        return {"success": True, "blob_id": blob_id, "metadata": dict(meta)}
    except WalrusAPIError as e:
        return {"error": str(e)}
