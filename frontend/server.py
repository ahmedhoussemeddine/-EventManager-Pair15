import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen


PORT = 80
API_BASE_URL = os.getenv("VITE_API_BASE_URL", "/api").rstrip("/")
BACKEND_URL = os.getenv("BACKEND_URL", "http://backend-service:8000")


class FrontendHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed_path = urlsplit(self.path)
        if parsed_path.path in ("/", "/index.html"):
            self.send_index()
        elif API_BASE_URL == "/api" and parsed_path.path == "/api/events/":
            self.proxy_events(parsed_path.query)
        elif parsed_path.path.startswith("/api/"):
            self.send_error(404, "API route not found")
        else:
            self.send_error(404)

    def do_POST(self):
        parsed_path = urlsplit(self.path)
        if API_BASE_URL != "/api" or parsed_path.path != "/api/events/":
            self.send_error(404, "API route not found")
            return

        try:
            content_length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self.send_error(400, "Invalid Content-Length")
            return

        if content_length < 0:
            self.send_error(400, "Invalid Content-Length")
            return

        body = self.rfile.read(content_length)
        self.proxy_events(parsed_path.query, method="POST", body=body)

    def send_index(self):
        with Path(__file__).with_name("index.html").open(
            "r", encoding="utf-8"
        ) as index_file:
            content = index_file.read()

        content = content.replace("http://__LAPTOP_A_IP__:8000", API_BASE_URL)
        body = content.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def proxy_events(self, query, method="GET", body=None):
        path = "/events/"
        if query:
            path = f"{path}?{query}"

        request = Request(
            f"{BACKEND_URL}{path}",
            data=body,
            headers={
                "Content-Type": self.headers.get(
                    "Content-Type", "application/json"
                )
            },
            method=method,
        )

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

    def send_backend_response(self, status, content_type, body):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", PORT), FrontendHandler).serve_forever()
