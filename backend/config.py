"""
X Walrus Vault - Configuration
"""
import os
from pathlib import Path

# --- Walrus Testnet ---
WALRUS_PUBLISHER = "https://publisher.walrus-testnet.walrus.space"
WALRUS_AGGREGATOR = "https://aggregator.walrus-testnet.walrus.space"

# --- Tatum Sui RPC ---
# Ganti dengan API key lo dari dashboard.tatum.io
TATUM_API_KEY = os.environ.get("TATUM_API_KEY", "")
TATUM_SUI_RPC = "https://sui-testnet.gateway.tatum.io"

# --- Project paths ---
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

# File untuk nyimpen history blob
BLOB_STORE_FILE = DATA_DIR / "blobs.json"

# --- X / Xurl Config ---
# Handle akun X yang mau dimonitor
MONITORED_ACCOUNTS = os.environ.get("X_MONITOR_ACCOUNTS", "").split(",")
# Filter kata kunci (kosong = semua tweet)
KEYWORD_FILTER = ""
