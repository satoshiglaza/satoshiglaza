"""Loopback-only link shortener with an explicit destination list."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlsplit
import csv
from pathlib import Path
import uuid

LINKS = {"code":"https://github.com/satoshiglaza", "updates":"https://x.com/satoshiglaza"}


class Redirect(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        key = urlsplit(self.path).path[1:]
        if key not in LINKS:
            self.send_error(404)
            return
        with Path("clicks.csv").open("a", newline="") as f:
            writer = csv.writer(f)
            if not f.tell():
                writer.writerow(["event_id","campaign"])
            writer.writerow([uuid.uuid4().hex, key])
        self.send_response(302)
        self.send_header("Location", LINKS[key])
        self.send_header("Cache-Control", "no-store")
        self.end_headers()


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8765), Redirect).serve_forever()
