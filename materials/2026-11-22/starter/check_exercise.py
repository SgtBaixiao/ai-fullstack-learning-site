"""Test actual HTTP messages against a disposable localhost server."""
from http.client import HTTPConnection
from http.server import HTTPServer
import json
from threading import Thread
import unittest

from server import ReadingHandler


class QuietHandler(ReadingHandler):
    def log_message(self, *args):
        pass


class HTTPChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), QuietHandler)
        cls.thread = Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=3)

    def request(self, path, method="GET"):
        connection = HTTPConnection("127.0.0.1", self.server.server_port, timeout=3)
        try:
            connection.request(method, path)
            response = connection.getresponse()
            body = response.read()
            return response.status, dict(response.getheaders()), body
        finally:
            connection.close()

    def json_request(self, path):
        status, headers, body = self.request(path)
        self.assertEqual(headers["Content-Type"], "application/json; charset=utf-8")
        self.assertEqual(int(headers["Content-Length"]), len(body))
        return status, json.loads(body)

    def test_default(self):
        status, data = self.json_request("/api/readings")
        self.assertEqual(status, 200)
        self.assertEqual((data["max_minutes"], data["count"]), (30, 3))

    def test_inclusive_filter_and_no_mutation(self):
        status, data = self.json_request("/api/readings?max_minutes=12")
        self.assertEqual(status, 200)
        self.assertEqual([r["id"] for r in data["items"]], [1, 3])
        self.assertEqual(self.json_request("/api/readings")[1]["count"], 3)

    def test_empty_result_is_success(self):
        self.assertEqual(self.json_request("/api/readings?max_minutes=1"),
                         (200, {"items": [], "count": 0, "max_minutes": 1}))

    def test_invalid_syntax(self):
        for value in ("abc", "", "12.5", "-1"):
            with self.subTest(value=value):
                status, data = self.json_request("/api/readings?max_minutes=" + value)
                self.assertEqual(status, 400)
                self.assertEqual(data["error"]["code"], "invalid_query")

    def test_duplicate_and_unknown_query(self):
        for query in ("max_minutes=8&max_minutes=15", "other=1"):
            self.assertEqual(self.json_request("/api/readings?" + query)[0], 400)

    def test_missing_route(self):
        self.assertEqual(self.json_request("/api/unknown")[0], 404)

    def test_post_not_allowed(self):
        status, headers, body = self.request("/api/readings", "POST")
        self.assertEqual(status, 405)
        self.assertEqual(headers["Allow"], "GET, HEAD")
        self.assertEqual(json.loads(body)["error"]["code"], "method_not_allowed")

    def test_head_has_no_body(self):
        status, headers, body = self.request("/api/readings", "HEAD")
        self.assertEqual(status, 200)
        self.assertEqual(body, b"")
        self.assertGreater(int(headers["Content-Length"]), 0)

    def test_range_endpoints(self):
        for value in ("1", "60"):
            self.assertEqual(self.json_request("/api/readings?max_minutes=" + value)[0], 200)

    def test_zero_is_rejected(self):
        self.assertEqual(self.json_request("/api/readings?max_minutes=0")[0], 400)

    def test_above_range_is_rejected(self):
        self.assertEqual(self.json_request("/api/readings?max_minutes=61")[0], 400)


if __name__ == "__main__":
    unittest.main(verbosity=2)
