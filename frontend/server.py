import json
import mimetypes
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen


PORT = int(os.getenv("PORT", "80"))
RAW_API_BASE_URL = os.getenv("VITE_API_BASE_URL", "").strip().rstrip("/")
API_BASE_URL = "" if RAW_API_BASE_URL in ("", "/api") else RAW_API_BASE_URL
BACKEND_URL = os.getenv("BACKEND_URL", "http://backend-service:8000").rstrip("/")
PUBLIC_DIR = (Path(__file__).resolve().parent / "public").resolve()


class FrontendHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self._dispatch("GET")

    def do_POST(self):
        self._dispatch("POST")

    def do_PUT(self):
        self._dispatch("PUT")

    def do_DELETE(self):
        self._dispatch("DELETE")

    def _dispatch(self, method: str):
        parsed = urlsplit(self.path)
        path = parsed.path

        if path.startswith("/api/"):
            target_path = path[4:]
            self.proxy_request(target_path, parsed.query, method)
            return

        if path.startswith("/events") or path.startswith("/participants") or path in ("/health", "/metrics"):
            self.proxy_request(path, parsed.query, method)
            return

        if method != "GET":
            self.send_error(405, "Method Not Allowed")
            return

        self.serve_static(path)

    def serve_static(self, url_path: str):
        rel = "index.html" if url_path in ("", "/") else url_path.lstrip("/")
        candidate = (PUBLIC_DIR / rel).resolve()
        if not str(candidate).startswith(str(PUBLIC_DIR)) or not candidate.is_file():
            self.send_error(404, "Not Found")
            return

        content_type, _ = mimetypes.guess_type(str(candidate))
        content_type = content_type or "application/octet-stream"

        if candidate.suffix == ".html":
            text = candidate.read_text(encoding="utf-8")
            injection = f"<script>window.__API_BASE_URL__ = {json.dumps(API_BASE_URL)};</script>"
            if "</head>" in text:
                text = text.replace("</head>", f"  {injection}\n</head>", 1)
            else:
                text = injection + text
            body = text.encode("utf-8")
            content_type = "text/html; charset=utf-8"
        else:
            body = candidate.read_bytes()

        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def proxy_request(self, path: str, query: str, method: str):
        body = None
        if method in ("POST", "PUT", "PATCH"):
            try:
                content_length = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                self.send_error(400, "Invalid Content-Length")
                return
            if content_length < 0:
                self.send_error(400, "Invalid Content-Length")
                return
            body = self.rfile.read(content_length) if content_length > 0 else b""

        target = f"{BACKEND_URL}{path}"
        if query:
            target = f"{target}?{query}"

        headers = {}
        if "Content-Type" in self.headers:
            headers["Content-Type"] = self.headers["Content-Type"]
        elif body is not None:
            headers["Content-Type"] = "application/json"

        request = Request(target, data=body, headers=headers, method=method)

        try:
            with urlopen(request, timeout=10) as response:
                self.send_backend_response(
                    response.status,
                    response.headers.get("Content-Type", "application/json"),
                    response.read(),
                )
        except HTTPError as error:
            self.send_backend_response(
                error.code,
                error.headers.get("Content-Type", "application/json"),
                error.read(),
            )
        except (URLError, TimeoutError):
            self.send_error(502, "Backend service is unavailable")

    def send_backend_response(self, status: int, content_type: str, body: bytes):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", PORT), FrontendHandler).serve_forever()
