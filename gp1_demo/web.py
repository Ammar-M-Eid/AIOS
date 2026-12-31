"""Local HTTP projection. Only SELECT connections, no request body or action routes."""

import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from . import runtime, storage
from .telemetry import capabilities


def history(home):
    rows = storage.window(home, 90)
    return [
        dict(
            utc=f["utc"],
            run=f["run"],
            mono_ns=f["mono_ns"],
            cpu=f["host"]["cpu_pct"]["cpu"],
            ram=100 * (1 - m["MemAvailable"] / m["MemTotal"])
            if (m := f["host"]["memory_bytes"])
            else None,
            pressure={
                k: v["some"]["avg10_pct"] if v else None
                for k, v in f["host"]["psi"].items()
            },
        )
        for f in rows
        if f["run"] == rows[-1]["run"]
    ]


class DashboardServer(ThreadingHTTPServer):
    home: Path
    projection_only = False


class Handler(BaseHTTPRequestHandler):
    server: DashboardServer

    def log_message(self, *args):
        pass

    def do_GET(self):
        if self.headers.get("Host") not in (
            f"127.0.0.1:{self.server.server_port}",
            f"localhost:{self.server.server_port}",
        ):
            return self.send_error(403)
        if self.headers.get("Sec-Fetch-Site") == "cross-site":
            return self.send_error(403)
        home = self.server.home
        routes = {
            "/api/status": runtime.status,
            "/api/history": history,
            "/api/audit": storage.events,
            "/api/capabilities": lambda _: capabilities(),
        }
        if self.path == "/":
            content = Path(__file__).with_name("dashboard.html").read_bytes()
            mime = "text/html"
        elif self.path in routes:
            try:
                if self.server.projection_only:
                    from .projection import read

                    data = read(home, self.path)
                else:
                    data = routes[self.path](home)
                content = storage.encode(data).encode()
            except (sqlite3.Error, OSError, ValueError, KeyError, TypeError,
                    ArithmeticError, RuntimeError, AttributeError, IndexError):
                return self.send_error(503)
            mime = "application/json"
        else:
            return self.send_error(404)
        self.send_response(200)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
            "connect-src 'self'; frame-ancestors 'none'; base-uri 'none'",
        )
        self.end_headers()
        self.wfile.write(content)


def server(home, port, *, projection_only=False):
    http = DashboardServer(("127.0.0.1", port), Handler)
    http.home = home
    http.projection_only = projection_only
    return http


def serve(home, port):
    with server(home, port) as http:
        print(f"AIOS dashboard: http://127.0.0.1:{port}", flush=True)
        http.serve_forever()
