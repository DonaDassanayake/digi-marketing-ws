"""Serve the Afterburn site and save inquiries in a local SQLite database."""

import json
import os
import re
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parent
DATABASE = Path(os.environ.get("AFTERBURN_DATABASE", ROOT / "scratch" / "inquiries.sqlite3"))
ASSETS = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/index.html": ("index.html", "text/html; charset=utf-8"),
    "/style.css": ("style.css", "text/css; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
    "/assets/hero.webp": ("assets/hero.webp", "image/webp"),
    "/assets/OpenAISans-Regular.woff2": ("assets/OpenAISans-Regular.woff2", "font/woff2"),
    "/assets/OpenAISans-Bold.woff2": ("assets/OpenAISans-Bold.woff2", "font/woff2"),
}


class Handler(BaseHTTPRequestHandler):
    def respond(self, status, content_type, body, head=False):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        if not head:
            self.wfile.write(body)

    def serve_asset(self, head=False):
        asset = ASSETS.get(urlsplit(self.path).path)
        if asset is None:
            self.send_error(404)
            return
        filename, content_type = asset
        self.respond(200, content_type, (ROOT / filename).read_bytes(), head)

    def do_GET(self):
        self.serve_asset()

    def do_HEAD(self):
        self.serve_asset(head=True)

    def inquiry_response(self, status, message):
        if "text/html" in self.headers.get("Accept", ""):
            body = f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Afterburn inquiry</title><link rel="stylesheet" href="/style.css"><main class="wrap section"><p>{message}</p><a class="button dark" href="/#contact">BACK TO AFTERBURN</a></main></html>'
            self.respond(status, "text/html; charset=utf-8", body.encode())
            return
        self.respond(status, "application/json", json.dumps({"message": message}).encode())

    def do_POST(self):
        if self.path != "/api/inquiries":
            self.send_error(404)
            return
        if self.headers.get_content_type() != "application/x-www-form-urlencoded":
            self.inquiry_response(415, "Please submit the inquiry form.")
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 45_000:
                raise ValueError
            fields = parse_qs(self.rfile.read(size).decode(), max_num_fields=8)
        except ValueError:
            self.inquiry_response(400, "Please check your inquiry and try again.")
            return

        name, email, message = (fields.get(key, [""])[0].strip() for key in ("name", "email", "message"))
        if not (0 < len(name) <= 120 and 0 < len(email) <= 254 and 0 < len(message) <= 3000
                and re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email)):
            self.inquiry_response(400, "Enter your name, a valid email, and a brief message.")
            return

        try:
            with sqlite3.connect(DATABASE) as connection:
                connection.execute(
                    "INSERT INTO inquiries (name, email, message) VALUES (?, ?, ?)",
                    (name, email, message),
                )
        except sqlite3.Error:
            self.inquiry_response(503, "Your inquiry could not be saved. Please try again.")
            return
        self.inquiry_response(201, "Thanks. Your inquiry has been received.")


if __name__ == "__main__":
    os.umask(0o077)
    DATABASE.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DATABASE) as connection:
        connection.execute(
            """CREATE TABLE IF NOT EXISTS inquiries (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                message TEXT NOT NULL,
                received_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )"""
        )
    with ThreadingHTTPServer(("0.0.0.0", int(os.environ.get("PORT", "3000"))), Handler) as server:
        server.serve_forever()
