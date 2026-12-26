"""Local static preview with extensionless routes, matching the deployment URLs.
Run: python tools/preview.py (from any working directory).
"""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)
    def send_head(self):
        url = urlsplit(self.path)
        requested = unquote(url.path).strip("/")
        local = (ROOT / requested).resolve()
        if not local.is_relative_to(ROOT):
            self.send_error(403)
            return None
        candidates = [local / "index.html", local.with_suffix(".html")] if not local.suffix else []
        if local.is_file():
            candidates.insert(0, local)
        for candidate in candidates:
            if candidate.is_file() and candidate.is_relative_to(ROOT):
                self.path = "/" + candidate.relative_to(ROOT).as_posix()
                return super().send_head()
        self.send_response(404)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        return (ROOT / "404.html").open("rb")

if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 8000), Handler)
    print("KitchenGadgetora preview: http://localhost:8000")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
