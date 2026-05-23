"""
Simple API server for X Walrus Vault gallery.
Run: python scripts/serve_api.py
"""
import json
import os
import sys
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

# Add project root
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


class GalleryHandler(BaseHTTPRequestHandler):
    def _send_json(self, data, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode("utf-8"))
    
    def _send_html(self, html, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(html.encode("utf-8"))
    
    def do_OPTIONS(self):
        self._send_json({})
    
    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path.rstrip("/")
        qs = parse_qs(parsed.query)
        
        if path == "/api/gallery":
            # Get all stored blobs
            blobs = load_blobs()
            
            # Optional filters
            author = qs.get("author", [None])[0]
            limit = int(qs.get("limit", ["50"])[0])
            
            if author:
                blobs = [b for b in blobs if b.get("tweet", {}).get("author", "").lower() == author.lower()]
            
            blobs.sort(key=lambda b: b.get("tweet", {}).get("stored_at", ""), reverse=True)
            self._send_json({"success": True, "count": len(blobs[:limit]), "blobs": blobs[:limit]})
        
        elif path == "/api/stats":
            blobs = load_blobs()
            authors = {}
            for b in blobs:
                author = b.get("tweet", {}).get("author", "unknown")
                authors[author] = authors.get(author, 0) + 1
            
            total_size = sum(b.get("size", 0) for b in blobs if b.get("size"))
            
            self._send_json({
                "success": True,
                "total_tweets": len(blobs),
                "total_size_bytes": total_size,
                "total_size_kb": round(total_size / 1024, 2),
                "authors": authors,
            })
        
        elif path == "" or path == "/":
            self._send_html(HTML_GALLERY)
        
        else:
            self._send_json({"error": "Not found"}, 404)
    
    def log_message(self, format, *args):
        pass  # Suppress logs for cleaner output


HTML_GALLERY = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>X Walrus Vault</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: #0a0a0f;
            color: #e0e0e0;
            min-height: 100vh;
        }
        .header {
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
            padding: 40px 20px;
            text-align: center;
            border-bottom: 1px solid #1e3a5f;
        }
        .header h1 {
            font-size: 2.2em;
            background: linear-gradient(90deg, #00d4ff, #7b2ff7);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 8px;
        }
        .header p {
            color: #8899aa;
            font-size: 1.1em;
        }
        .header .stats {
            margin-top: 15px;
            display: flex;
            justify-content: center;
            gap: 30px;
            flex-wrap: wrap;
        }
        .header .stats span {
            background: rgba(255,255,255,0.05);
            padding: 8px 20px;
            border-radius: 20px;
            border: 1px solid #1e3a5f;
            font-size: 0.9em;
        }
        .header .stats strong {
            color: #00d4ff;
        }
        .container {
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
        }
        .tweet-card {
            background: #111120;
            border: 1px solid #1a1a3e;
            border-radius: 12px;
            padding: 20px;
            margin-bottom: 16px;
            transition: border-color 0.2s;
        }
        .tweet-card:hover {
            border-color: #2a2a5e;
        }
        .tweet-author {
            display: flex;
            align-items: center;
            gap: 10px;
            margin-bottom: 10px;
        }
        .tweet-author .avatar {
            width: 40px;
            height: 40px;
            border-radius: 50%;
            background: linear-gradient(135deg, #00d4ff, #7b2ff7);
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: bold;
            font-size: 1.1em;
            color: white;
        }
        .tweet-author .name {
            font-weight: 600;
            color: #e0e0e0;
        }
        .tweet-author .handle {
            color: #667788;
            font-size: 0.9em;
        }
        .tweet-text {
            font-size: 1.05em;
            line-height: 1.5;
            margin-bottom: 12px;
            white-space: pre-wrap;
            word-wrap: break-word;
        }
        .tweet-meta {
            display: flex;
            gap: 15px;
            font-size: 0.85em;
            color: #667788;
            flex-wrap: wrap;
        }
        .tweet-meta a {
            color: #00d4ff;
            text-decoration: none;
        }
        .tweet-meta a:hover {
            text-decoration: underline;
        }
        .walrus-badge {
            display: inline-flex;
            align-items: center;
            gap: 4px;
            background: #0a2a1f;
            color: #00e676;
            padding: 3px 10px;
            border-radius: 12px;
            font-size: 0.8em;
            border: 1px solid #1a4a2f;
            cursor: pointer;
        }
        .walrus-badge:hover {
            background: #0d3a2a;
        }
        .timestamp {
            font-size: 0.85em;
            color: #555;
        }
        .loading {
            text-align: center;
            padding: 60px;
            color: #667788;
        }
        .empty {
            text-align: center;
            padding: 60px;
            color: #667788;
        }
        .footer {
            text-align: center;
            padding: 30px;
            color: #444;
            font-size: 0.85em;
        }
        .filter-bar {
            display: flex;
            gap: 10px;
            margin-bottom: 20px;
            flex-wrap: wrap;
        }
        .filter-bar input {
            flex: 1;
            min-width: 200px;
            background: #111120;
            border: 1px solid #1a1a3e;
            color: #e0e0e0;
            padding: 10px 15px;
            border-radius: 8px;
            font-size: 0.9em;
        }
        .filter-bar input:focus {
            outline: none;
            border-color: #00d4ff;
        }
        button {
            background: #1a3a5f;
            color: white;
            border: none;
            padding: 10px 20px;
            border-radius: 8px;
            cursor: pointer;
            font-size: 0.9em;
        }
        button:hover {
            background: #1e4a7f;
        }
        .blob-id {
            font-family: monospace;
            font-size: 0.8em;
            color: #556;
            word-break: break-all;
            margin-top: 8px;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>🏛️ X Walrus Vault</h1>
        <p>Every tweet, stored forever on Walrus. Immutable. Decentralized. Permanent.</p>
        <div class="stats" id="stats">
            <span>Loading stats...</span>
        </div>
    </div>
    <div class="container">
        <div class="filter-bar">
            <input type="text" id="authorFilter" placeholder="Filter by author (@handle)" oninput="loadGallery()">
            <button onclick="refreshData()">🔄 Refresh</button>
        </div>
        <div id="gallery">
            <div class="loading">Loading tweets from Walrus vault...</div>
        </div>
    </div>
    <div class="footer">
        Powered by <a href="https://tatum.io" style="color:#00d4ff;text-decoration:none;">Tatum</a> RPC + <a href="https://www.walrus.xyz" style="color:#00e676;text-decoration:none;">Walrus</a> Storage
    </div>

    <script>
        async function loadGallery() {
            const gallery = document.getElementById('gallery');
            const author = document.getElementById('authorFilter').value.trim();
            
            let url = '/api/gallery?limit=100';
            if (author) url += '&author=' + encodeURIComponent(author);
            
            try {
                const resp = await fetch(url);
                const data = await resp.json();
                
                if (!data.success || data.count === 0) {
                    gallery.innerHTML = '<div class="empty">No tweets in the vault yet.<br>Store some tweets first!</div>';
                    return;
                }
                
                gallery.innerHTML = data.blobs.map(b => renderTweet(b)).join('');
            } catch (e) {
                gallery.innerHTML = '<div class="empty">Failed to load. Make sure the API is running.</div>';
            }
        }

        function renderTweet(b) {
            const tweet = b.tweet || {};
            const text = tweet.text || 'No text';
            const author = tweet.author || 'unknown';
            const tweetUrl = tweet.tweet_url || '#';
            const storedAt = tweet.stored_at ? new Date(tweet.stored_at).toLocaleString() : 'unknown';
            const blobId = b.blob_id || '';
            const blobUrl = b.blob_url || '#';
            const initial = author.charAt(0).toUpperCase();
            
            return `
                <div class="tweet-card">
                    <div class="tweet-author">
                        <div class="avatar">${initial}</div>
                        <div>
                            <div class="name">${author}</div>
                        </div>
                    </div>
                    <div class="tweet-text">${escapeHtml(text)}</div>
                    <div class="tweet-meta">
                        <a href="${tweetUrl}" target="_blank">🔗 View on X</a>
                        <span class="walrus-badge" onclick="navigator.clipboard.writeText('${blobId}'); this.textContent='✅ Copied!'">🧊 Walrus: ${blobId.substring(0, 12)}...</span>
                        <span>${storedAt}</span>
                    </div>
                    <div class="blob-id">blob://${blobId}</div>
                </div>
            `;
        }

        function escapeHtml(text) {
            const div = document.createElement('div');
            div.textContent = text;
            return div.innerHTML;
        }

        async function refreshData() {
            document.getElementById('gallery').innerHTML = '<div class="loading">⟳ Refreshing...</div>';
            loadGallery();
            loadStats();
        }

        async function loadStats() {
            try {
                const resp = await fetch('/api/stats');
                const data = await resp.json();
                if (data.success) {
                    const authors = Object.entries(data.authors).map(([a, c]) => `${a}: ${c}`).join(' · ');
                    document.getElementById('stats').innerHTML = `
                        <span>📝 <strong>${data.total_tweets}</strong> tweets stored</span>
                        <span>💾 <strong>${data.total_size_kb} KB</strong> on Walrus</span>
                        <span>👤 ${authors}</span>
                    `;
                }
            } catch (e) {}
        }

        loadGallery();
        loadStats();
    </script>
</body>
</html>
"""


def run_server(port=8080):
    server = HTTPServer(("0.0.0.0", port), GalleryHandler)
    print(f"🚀 X Walrus Vault running at http://localhost:{port}")
    print(f"   Gallery: http://localhost:{port}")
    print(f"   API:     http://localhost:{port}/api/gallery")
    print(f"   Stats:   http://localhost:{port}/api/stats")
    print("   Press Ctrl+C to stop")
    server.serve_forever()


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    run_server(port)
