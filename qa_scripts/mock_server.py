"""
Simple Mock HTTP Server for QA Testing
Author: Steve Meka

Usage:
    python qa_scripts/mock_server.py

Endpoints:
    /health  -> 200 OK
    /wrong   -> 404 Not Found
    /slow    -> 200 OK (delayed 2s)
    /error   -> 500 Internal Server Error
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
import time


class MockHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        if self.path == "/health":
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"OK")

        elif self.path == "/slow":
            time.sleep(2)
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"OK")

        elif self.path == "/error":
            self.send_response(500)
            self.end_headers()
            self.wfile.write(b"Internal Server Error")

        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"Not Found")

    def log_message(self, format, *args):
        print(f"[MockServer] {self.address_string()} - {format % args}")


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8000), MockHandler)
    print("Mock server running on http://127.0.0.1:8000")
    print("Endpoints: /health | /wrong | /slow | /error")
    server.serve_forever()
