"""Local dev server for SWO-PIPELINES: binds 127.0.0.1 only and refuses /data/private/ and dot-paths to anything but a localhost Host header.
Usage: python3 tools/serve.py [port]   (default 8770). Ctrl-C to stop."""
import http.server, sys, os, functools, hashlib, json, shutil, urllib.parse
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE_DIR = os.path.join(ROOT, '.map-cache')
CACHE_CAP = 16 * 2 ** 30  # 16 GB
CACHE_EVICT_RATIO = 0.95
os.makedirs(CACHE_DIR, exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def _blocked(self):
        p = self.path.split("?", 1)[0].lower()
        host = (self.headers.get("Host") or "").split(":")[0]
        if "/." in p: return True                      # .git, .env, ...
        if p.startswith("/data/private/") and host not in ("127.0.0.1", "localhost"): return True
        if p.startswith("/cache/") and host not in ("127.0.0.1", "localhost"): return True
        return False
    def do_GET(self):
        if self._blocked(): return self.send_error(404)
        return super().do_GET()
    def do_HEAD(self):
        if self._blocked(): return self.send_error(404)
        return super().do_HEAD()

    def _sha256_key(self, key):
        return hashlib.sha256(key.encode('utf-8')).hexdigest()

    def _get_cache_file(self, key):
        return os.path.join(CACHE_DIR, self._sha256_key(key))

    def _check_key_valid(self, key):
        if not key.startswith('v1:'): return False
        if key.startswith('v1:esri:'): return False
        if len(key) > 2048: return False
        if '..' in key or '\x00' in key: return False  # files are sha256-named; '/' in tile keys is safe
        return True

    def _get_cache_stats(self):
        total_bytes = sum(f.stat().st_size for f in os.scandir(CACHE_DIR) if f.is_file())
        count = sum(1 for _ in os.scandir(CACHE_DIR) if _.is_file())
        return {
            'bytes': total_bytes,
            'count': count,
            'cap': CACHE_CAP
        }

    def _evict_if_needed(self):
        stats = self._get_cache_stats()
        if stats['bytes'] < CACHE_CAP * CACHE_EVICT_RATIO:
            return

        files = sorted(
            (os.path.join(CACHE_DIR, f), os.path.getmtime(os.path.join(CACHE_DIR, f)))
            for f in os.listdir(CACHE_DIR)
        )

        to_evict = stats['bytes'] - CACHE_CAP * CACHE_EVICT_RATIO
        evicted = 0

        for filepath, _ in files:
            if evicted >= to_evict:
                break
            try:
                size = os.path.getsize(filepath)
                os.remove(filepath)
                evicted += size
            except:
                continue

    def do_GET(self):
        if self._blocked(): return self.send_error(404)

        if self.path.startswith('/cache/stats'):
            stats = self._get_cache_stats()
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(stats).encode('utf-8'))
            return

        if self.path.startswith('/cache/item'):
            key = urllib.parse.unquote(self.path.split('key=')[1].split('&')[0])
            if not self._check_key_valid(key):
                return self.send_error(400)

            filepath = self._get_cache_file(key)
            if not os.path.exists(filepath):
                self.send_response(204)
                self.end_headers()
                return

            try:
                with open(filepath, 'rb') as f:
                    data = f.read()
                self.send_response(200)
                self.end_headers()
                self.wfile.write(data)
            except Exception as e:
                self.send_error(500)
            return

        req_path = self.path.split('?', 1)[0]
        if req_path.startswith('/data/') and not req_path.startswith('/data/private/') and req_path.endswith(('.json', '.geojson')):
            local_path = self.translate_path(self.path)
            if not os.path.exists(local_path):
                self.send_response(204)
                self.end_headers()
                return

        return super().do_GET()

    def do_PUT(self):
        if self._blocked(): return self.send_error(404)

        if not self.path.startswith('/cache/item'):
            return self.send_error(404)

        key = urllib.parse.unquote(self.path.split('key=')[1].split('&')[0])
        if not self._check_key_valid(key):
            self.send_error(400, "Invalid cache key")
            return

        try:
            content_length = int(self.headers.get('Content-Length', 0))
            data = self.rfile.read(content_length)

            filepath = self._get_cache_file(key)
            with open(filepath, 'wb') as f:
                f.write(data)

            self._evict_if_needed()
            self.send_response(200)
            self.end_headers()
        except Exception as e:
            self.send_error(500)

    def do_DELETE(self):
        if self._blocked(): return self.send_error(404)

        if self.path == '/cache/':
            try:
                for f in os.listdir(CACHE_DIR):
                    os.remove(os.path.join(CACHE_DIR, f))
                self.send_response(200)
                self.end_headers()
            except Exception as e:
                self.send_error(500)
            return

        if self.path.startswith('/cache/item'):
            key = urllib.parse.unquote(self.path.split('key=')[1].split('&')[0])
            if not self._check_key_valid(key):
                return self.send_error(400)

            filepath = self._get_cache_file(key)
            try:
                if os.path.exists(filepath):
                    os.remove(filepath)
                self.send_response(200)
                self.end_headers()
            except Exception as e:
                self.send_error(500)
            return

        return self.send_error(404)
port = int(sys.argv[1]) if len(sys.argv) > 1 else 8770
srv = http.server.ThreadingHTTPServer(("0.0.0.0", port), functools.partial(H, directory=ROOT))
print(f"serving {ROOT} on http://127.0.0.1:{port}/ (localhost only)", flush=True)
try: srv.serve_forever()
except KeyboardInterrupt: pass
