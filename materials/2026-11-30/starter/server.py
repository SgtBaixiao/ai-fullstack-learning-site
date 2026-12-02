import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path


ROWS = [{"title": "模块阅读", "minutes": 8}, {"title": "工具调用", "minutes": 12}]


class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        replies = {
            "/api/readings?case=ok": (200, {"rows": ROWS}),
            "/api/readings?case=empty": (200, {"rows": []}),
            "/api/readings?case=fail": (503, {"message": "目录暂不可用"}),
        }
        if not self.path.startswith("/api/"):
            return super().do_GET()
        status, payload = replies.get(self.path, (404, {"message": "找不到接口"}))
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8803)
    args = parser.parse_args()
    handler = partial(Handler, directory=str(Path(__file__).resolve().parent))
    with ThreadingHTTPServer(("127.0.0.1", args.port), handler) as server:
        print(f"http://127.0.0.1:{server.server_port}/", flush=True)
        server.serve_forever()
