import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

from pantry.server import Handler


class ServerTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        handler = type("TestHandler", (Handler,), {"db_path": str(Path(self.tmp.name) / "t.db")})
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.base = f"http://127.0.0.1:{self.server.server_port}"

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()
        self.tmp.cleanup()

    def call(self, method: str, path: str, body: object = None) -> tuple[int, str]:
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(self.base + path, data=data, method=method)
        try:
            with urllib.request.urlopen(req) as resp:
                return resp.status, resp.read().decode()
        except urllib.error.HTTPError as err:
            return err.code, err.read().decode()

    def test_create_read_delete(self) -> None:
        status, body = self.call("POST", "/items", {"name": "rice", "expires": "2027-03-01"})
        self.assertEqual(status, 201)
        item_id = json.loads(body)["id"]
        status, body = self.call("GET", f"/items/{item_id}")
        self.assertEqual((status, json.loads(body)["name"]), (200, "rice"))
        self.assertEqual(self.call("DELETE", f"/items/{item_id}")[0], 204)
        self.assertEqual(self.call("GET", f"/items/{item_id}")[0], 404)

    def test_bad_input_is_a_400_with_an_error(self) -> None:
        status, body = self.call("POST", "/items", {"quantity": 3})
        self.assertEqual(status, 400)
        self.assertIn("error", json.loads(body))

    def test_cors_preflight_allows_the_page_to_post_and_delete(self) -> None:
        req = urllib.request.Request(self.base + "/items", method="OPTIONS")
        with urllib.request.urlopen(req) as resp:
            self.assertEqual(resp.status, 204)
            self.assertEqual(resp.headers["Access-Control-Allow-Methods"], "GET, POST, DELETE")
            self.assertEqual(resp.headers["Access-Control-Allow-Headers"], "Content-Type")

    def test_stats_counts_items(self) -> None:
        self.call("POST", "/items", {"name": "old milk", "expires": "2020-01-01"})
        self.call("POST", "/items", {"name": "salt"})
        status, body = self.call("GET", "/stats")
        self.assertEqual((status, json.loads(body)), (200, {"items": 2, "expired": 1}))

    def test_export_csv(self) -> None:
        self.call("POST", "/items", {"name": "oats", "quantity": 2})
        status, body = self.call("GET", "/export.csv")
        self.assertEqual(status, 200)
        self.assertEqual(body.splitlines(), ["id,name,quantity,expires", "1,oats,2,"])

    def test_export_csv_before_any_item(self) -> None:
        status, body = self.call("GET", "/export.csv")
        self.assertEqual((status, body), (200, "id,name,quantity,expires\r\n"))
