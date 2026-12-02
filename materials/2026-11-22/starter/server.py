"""A small localhost-only teaching server; not a deployment server."""
import argparse
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from service import list_readings, parse_max_minutes

ROOT = Path(__file__).resolve().parent


class ReadingHandler(BaseHTTPRequestHandler):
    # Keep the stdlib default: HTTP/1.0 responses, close after each response.
    def send_payload(self, status, payload, content_type, headers=None):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        for key, value in (headers or {}).items():
            self.send_header(key, value)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(payload)

    def send_json(self, status, data, headers=None):
        payload = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_payload(status, payload, "application/json; charset=utf-8", headers)

    def do_GET(self):
        target = urlsplit(self.path)
        if target.path in ("/", "/app.js"):
            filename = "index.html" if target.path == "/" else "app.js"
            kind = "text/html" if filename.endswith(".html") else "text/javascript"
            self.send_payload(200, (ROOT / filename).read_bytes(), kind + "; charset=utf-8")
            return
        if target.path != "/api/readings":
            self.send_json(404, {"error": {"code": "not_found", "message": "没有这个地址"}})
            return
        try:
            query = parse_qs(target.query, keep_blank_values=True)
            if set(query) - {"max_minutes"}:
                raise ValueError("只支持max_minutes参数")
            values = query.get("max_minutes", [])
            if len(values) > 1:
                raise ValueError("max_minutes只能出现一次")
            maximum = parse_max_minutes(values[0] if values else None)
        except ValueError as error:
            self.send_json(400, {"error": {"code": "invalid_query", "message": str(error)}})
            return
        readings = list_readings(maximum)
        self.send_json(200, {"items": readings, "count": len(readings), "max_minutes": maximum})

    def do_HEAD(self):
        self.do_GET()

    def do_POST(self):
        # The teaching API exposes no write operation and never reads a POST body.
        if urlsplit(self.path).path != "/api/readings":
            self.send_json(404, {"error": {"code": "not_found", "message": "没有这个地址"}})
            return
        self.send_json(405, {"error": {"code": "method_not_allowed", "message": "此地址只支持GET和HEAD"}},
                       {"Allow": "GET, HEAD"})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8800)
    args = parser.parse_args()
    with HTTPServer(("127.0.0.1", args.port), ReadingHandler) as server:
        print("阅读API已启动：http://127.0.0.1:{}".format(server.server_port), flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
