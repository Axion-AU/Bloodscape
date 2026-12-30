#!/usr/bin/env python3
"""Real socket fixture test. No external network or production browsing."""
from http.server import BaseHTTPRequestHandler, HTTPServer
import subprocess
import sys
import threading

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            content = b"<html><title>Live loopback</title><h1>Bloodscape HTTP works</h1><p>Actual socket response.</p></html>"
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)
        else:
            self.send_response(302)
            self.send_header("Location", "https://example.com")
            self.end_headers()

def main(binary):
    server = HTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        url = f"http://127.0.0.1:{server.server_port}"
        result = subprocess.run([binary, "--headless-local", url + "/"], capture_output=True,
                                text=True, timeout=15)
        assert result.returncode == 0 and "Bloodscape HTTP works" in result.stdout, result
        refused = subprocess.run([binary, "--headless-local", url + "/redirect"],
                                 capture_output=True, text=True, timeout=15)
        assert refused.returncode == 1 and "HTTP 302" in refused.stdout, refused
        print("Real loopback transport and redirect refusal: PASS")
    finally:
        server.shutdown()
        server.server_close()

if __name__ == "__main__":
    main(sys.argv[1])
