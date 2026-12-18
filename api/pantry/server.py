"""HTTP API for the pantry, on the standard library only.

Run it with: python3 -m pantry.server  (PANTRY_DB and PANTRY_PORT set the file and port)
"""

import json
import os
import re
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

from pantry import db, items
from pantry.export import export_csv
from pantry.stats import pantry_stats

ITEM_PATH = re.compile(r"^/items/(\d+)$")


class Handler(BaseHTTPRequestHandler):
    db_path = os.environ.get("PANTRY_DB", "pantry.sqlite3")

    def send(self, status: int, body: Any, content_type: str = "application/json") -> None:
        data = body.encode() if isinstance(body, str) else json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        if self.path == "/health":
            return self.send(200, {"status": "ok"})
        if self.path == "/stats":
            return self.send(200, pantry_stats(self.db_path))
        if self.path == "/export.csv":
            return self.send(200, export_csv(self.db_path), "text/csv")
        with closing(db.connect(self.db_path)) as conn:
            if self.path == "/items":
                return self.send(200, items.list_items(conn))
            match = ITEM_PATH.match(self.path)
            if match:
                item = items.get_item(conn, int(match.group(1)))
                if item is None:
                    return self.send(404, {"error": "no such item"})
                return self.send(200, item)
        self.send(404, {"error": "not found"})

    def do_POST(self) -> None:
        if self.path != "/items":
            return self.send(404, {"error": "not found"})
        length = int(self.headers.get("Content-Length", 0))
        try:
            payload = json.loads(self.rfile.read(length) or b"null")
        except json.JSONDecodeError:
            return self.send(400, {"error": "body is not valid JSON"})
        with closing(db.connect(self.db_path)) as conn:
            try:
                item = items.add_item(conn, payload)
            except items.ValidationError as err:
                return self.send(400, {"error": str(err)})
        self.send(201, item)

    def do_DELETE(self) -> None:
        match = ITEM_PATH.match(self.path)
        if not match:
            return self.send(404, {"error": "not found"})
        with closing(db.connect(self.db_path)) as conn:
            if not items.delete_item(conn, int(match.group(1))):
                return self.send(404, {"error": "no such item"})
        self.send(204, "")

    def do_OPTIONS(self) -> None:
        # The page is served from another port, so before a JSON POST or a DELETE the
        # browser asks first (a CORS preflight). Without this answer it sends nothing.
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, DELETE")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        pass  # keep test output quiet


def main() -> None:
    port = int(os.environ.get("PANTRY_PORT", "8000"))
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"pantry api listening on http://127.0.0.1:{port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
