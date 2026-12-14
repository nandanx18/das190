import json
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

FRONTEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend"))


class TrieNode:
    def __init__(self):
        self.children = {}
        self.is_end = False
        self.frequency = 0


class Trie:
    def __init__(self):
        self.root = TrieNode()
        self.word_count = 0
        self.node_count = 1

    def insert(self, word: str, frequency: int = 1) -> bool:
        cleaned = word.strip().lower()
        if not cleaned:
            return False

        node = self.root
        for ch in cleaned:
            if ch not in node.children:
                node.children[ch] = TrieNode()
                self.node_count += 1
            node = node.children[ch]

        if not node.is_end:
            node.is_end = True
            self.word_count += 1
        node.frequency += max(1, int(frequency))
        return True

    def search_prefix(self, prefix: str, limit: int = 10) -> list[dict]:
        cleaned = prefix.strip().lower()
        if not cleaned:
            return []

        node = self.root
        for ch in cleaned:
            if ch not in node.children:
                return []
            node = node.children[ch]

        results = []
        self._dfs(node, cleaned, results)
        results.sort(key=lambda item: (-item["frequency"], item["word"]))
        return results[:limit]

    def _dfs(self, node: TrieNode, current_word: str, results: list[dict]):
        if node.is_end:
            results.append({"word": current_word, "frequency": node.frequency})
        for ch, child in node.children.items():
            self._dfs(child, current_word + ch, results)


# Initialize Trie with default dictionary
trie = Trie()
INITIAL_WORDS = [
    ("algorithm", 45),
    ("allocate", 18),
    ("alphabet", 22),
    ("analytics", 34),
    ("application", 50),
    ("autocomplete", 65),
    ("automation", 29),
    ("backend", 48),
    ("binary", 31),
    ("browser", 27),
    ("cache", 33),
    ("compiler", 24),
    ("database", 52),
    ("datastructure", 41),
    ("deployment", 19),
    ("dictionary", 37),
    ("endpoint", 44),
    ("frontend", 49),
    ("framework", 28),
    ("function", 39),
    ("javascript", 55),
    ("json", 60),
    ("network", 32),
    ("optimization", 25),
    ("prefix", 58),
    ("python", 62),
    ("request", 36),
    ("response", 35),
    ("server", 53),
    ("trie", 70),
]
for w, freq in INITIAL_WORDS:
    trie.insert(w, freq)


class AutocompleteHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=FRONTEND_DIR, **kwargs)

    def _send_json(self, status_code: int, payload: dict):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self._send_json(200, {"status": "ok"})

    def do_GET(self):
        parsed = urlparse(self.path)

        if parsed.path == "/api/autocomplete":
            params = parse_qs(parsed.query)
            query = params.get("q", [""])[0]
            try:
                limit = int(params.get("limit", ["10"])[0])
            except ValueError:
                limit = 10

            suggestions = trie.search_prefix(query, limit=limit)
            self._send_json(
                200,
                {
                    "query": query,
                    "count": len(suggestions),
                    "suggestions": suggestions,
                },
            )
            return

        if parsed.path == "/api/stats":
            self._send_json(
                200,
                {
                    "total_words": trie.word_count,
                    "total_nodes": trie.node_count,
                },
            )
            return

        # Serve static frontend files (index.html, style.css, app.js)
        super().do_GET()

    def do_POST(self):
        parsed = urlparse(self.path)

        if parsed.path == "/api/insert":
            content_length = int(self.headers.get("Content-Length", 0))
            raw_body = self.rfile.read(content_length)
            try:
                data = json.loads(raw_body.decode("utf-8"))
            except json.JSONDecodeError:
                self._send_json(400, {"error": "Invalid JSON payload"})
                return

            word = str(data.get("word", "")).strip()
            frequency = data.get("frequency", 1)

            if not word:
                self._send_json(400, {"error": "Field 'word' is required"})
                return

            trie.insert(word, frequency)
            self._send_json(
                201,
                {
                    "message": f"Inserted '{word.lower()}'",
                    "total_words": trie.word_count,
                    "total_nodes": trie.node_count,
                },
            )
            return

        self._send_json(404, {"error": "Endpoint not found"})


def run(host: str = "127.0.0.1", port: int = 5000):
    server = ThreadingHTTPServer((host, port), AutocompleteHandler)
    print(f"Trie Autocomplete Full-Stack Server running at http://{host}:{port}")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server...")
        server.server_close()


if __name__ == "__main__":
    run()
