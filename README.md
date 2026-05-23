# 🏛️ X Walrus Vault

> **Tatum x Sui x Walrus Hackathon — Best Walrus Integration Entry**
>
> Every tweet, stored forever on Walrus. Immutable. Decentralized. Permanent.

## 🚀 What It Does

**X Walrus Vault** automatically captures tweets from X (Twitter) and stores them as immutable blobs on **Walrus**, a decentralized storage protocol built on **Sui**. Each tweet becomes a permanent, content-addressed record that can be verified by anyone.

### Features
- ✅ **Auto-capture** — Monitors X accounts and stores every tweet
- ✅ **Walrus Storage** — Each tweet = one Walrus blob (immutable, verifiable)
- ✅ **Tatum Sui RPC** — On-chain verification via Sui network
- ✅ **Public Gallery** — Browse all stored tweets with Walrus badges
- ✅ **Verification** — Anyone can verify: `curl https://aggregator.walrus-testnet.walrus.space/v1/{BLOB_ID}`
- ✅ **Cron Job** — Runs automatically on schedule

## 🧠 Architecture

```
┌──────────┐    ┌──────────────┐    ┌──────────────────┐
│  X API   │───▶│  Walrus SDK  │───▶│  Walrus Blob     │
│  (xurl)  │    │  (upload)    │    │  (immutable)     │
└──────────┘    └──────────────┘    └──────────────────┘
                      │                      │
                      ▼                      ▼
               ┌──────────────┐    ┌──────────────────┐
               │  Tatum Sui   │    │  Public Gallery  │
               │  RPC Verify  │    │  (Web UI)        │
               └──────────────┘    └──────────────────┘
```

## 🛠️ Tech Stack

| Component | Technology |
|---|---|
| **Storage** | [Walrus](https://www.walrus.xyz) — decentralized blob storage on Sui |
| **RPC/On-Chain** | [Tatum](https://tatum.io) Sui RPC Gateway |
| **X Integration** | [xurl](https://github.com/xdevplatform/xurl) CLI |
| **Backend** | Python + walrus-python SDK |
| **Frontend** | Vanilla HTML/CSS/JS (no framework needed) |

## 📦 Project Structure

```
xwalrus-vault/
├── backend/
│   ├── __init__.py
│   ├── config.py            # Configuration
│   ├── walrus_handler.py    # Walrus blob upload/retrieve
│   └── tatum_handler.py     # Tatum Sui RPC integration
├── scripts/
│   ├── capture_tweet.py     # Tweet capture (xurl + manual)
│   ├── cron_capture.py      # Cron job automation
│   └── serve_api.py         # Gallery API + Web UI
├── data/
│   └── blobs.json           # Local blob index
├── .env.example
└── README.md
```

## 🧪 Quick Start

### Prerequisites
```bash
# Install dependencies
pip3 install walrus-python requests python-dotenv
npm install -g @xdevplatform/xurl
```

### 1. Setup Tatum API Key
- Go to https://dashboard.tatum.io
- Sign up (free — 100,000 credits lifetime)
- Get your API key
- Set it: `export TATUM_API_KEY=your_key_here`

### 2. Setup X Auth (for auto-capture)
```bash
xurl auth apps add my-app --client-id YOUR_CLIENT_ID --client-secret YOUR_CLIENT_SECRET
xurl auth oauth2 --app my-app
xurl auth default my-app
xurl whoami  # Verify
```

### 3. Store a Tweet Manually (test)
```bash
cd xwalrus-vault
python3 scripts/capture_tweet.py manual "Your tweet text here" "@yourhandle"
```

### 4. Run the Gallery
```bash
python3 scripts/serve_api.py 8080
# Open: http://localhost:8080
```

### 5. Setup Auto-Capture (Cron)
```bash
export X_MONITOR_ACCOUNTS=satyaxbt,Tatum_io,WalrusFoundation
python3 scripts/cron_capture.py
```

## 📊 Gallery Preview

The gallery shows:
- Tweet text and author
- Direct link to X
- **Walrus badge** with blob ID (click to copy)
- On-chain verification status
- Stats: total tweets, storage size, authors

## 🏆 Why This Wins

| Judging Criteria | How We Crush It |
|---|---|
| **Walrus Integration (30%)** | Every tweet = meaningful Walrus blob. Not just a proof-of-concept — real data, permanently stored |
| **Technical Quality (30%)** | Clean Python SDK integration, Tatum RPC, xurl CLI, cron automation |
| **Creativity (20%)** | First-ever X → Walrus archiver. No one else is doing this |
| **Presentation (20%)** | Working gallery, demo-ready, documented |
| **Best Walrus Bonus** | Deepest Walrus integration — store, retrieve, verify, gallery |

## 🔗 Blob Verification

Any stored tweet can be verified independently:

```bash
# Get blob content
curl https://aggregator.walrus-testnet.walrus.space/v1/{BLOB_ID}

# Get blob metadata
curl -I https://aggregator.walrus-testnet.walrus.space/v1/{BLOB_ID}
```

## 📹 Demo

1. Open gallery → shows all archived tweets
2. Each tweet has its Walrus blob ID
3. Click any blob URL to verify on Walrus
4. Stats show total storage

## 👤 Team

[satyaxbt](https://x.com/satyaxbt) — Solo builder

## 📝 License

MIT

---

*Built for the [Tatum x Sui x Walrus Hackathon](https://tatum.io/tatum-x-walrus-hackathon)*
