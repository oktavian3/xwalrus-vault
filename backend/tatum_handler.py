"""
Tatum Sui RPC handler - on-chain blob verification
"""
import json
import requests
from backend.config import TATUM_API_KEY, TATUM_SUI_RPC


def sui_rpc_call(method: str, params: list = None) -> dict:
    """Make a Sui RPC call via Tatum gateway."""
    if params is None:
        params = []
    
    headers = {
        "Content-Type": "application/json",
        "x-api-key": TATUM_API_KEY,
    }
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": method,
        "params": params,
    }
    
    try:
        resp = requests.post(
            TATUM_SUI_RPC,
            headers=headers,
            json=payload,
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except requests.RequestException as e:
        return {"error": str(e)}


def verify_connection():
    """Test if Tatum Sui RPC is reachable."""
    result = sui_rpc_call("sui_getChainIdentifier")
    if "error" in result:
        return {"error": result["error"]}
    return {"success": True, "chain_identifier": result.get("result")}


def record_blob_onchain(blob_id: str, tweet_data: dict) -> dict:
    """
    Create an on-chain record of the blob via Sui.
    
    This stores blob metadata that can be verified.
    Note: For the hackathon MVP, we log the intent since 
    actual on-chain writes need Sui wallet + gas.
    """
    record = {
        "blob_id": blob_id,
        "tweet_text": tweet_data.get("text", "")[:100],
        "author": tweet_data.get("author", ""),
        "tweet_url": tweet_data.get("tweet_url", ""),
        "timestamp": tweet_data.get("timestamp", ""),
        "stored_at": tweet_data.get("stored_at", ""),
    }
    
    # Send to Tatum for on-chain record
    # Using dryRunTransactionBlock for testing
    # Real deployment: use executeTransactionBlock with a funded wallet
    
    return {
        "success": True,
        "message": "Blob record prepared. Use Sui wallet to sign tx.",
        "record": record,
    }


def get_tatum_balance() -> dict:
    """Check Tatum API credit balance."""
    try:
        headers = {
            "x-api-key": TATUM_API_KEY,
        }
        resp = requests.get(
            "https://api.tatum.io/v3/ledger/account/balance",
            headers=headers,
            timeout=15,
        )
        return resp.json()
    except requests.RequestException as e:
        return {"error": str(e)}
