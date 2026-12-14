#!/usr/bin/env python3
"""Lokaler Testserver für docs/ mit CORS- und Private-Network-Access-Headern.

play.workadventu.re lädt die Karte aus dem Browser; Chrome schickt vor dem Zugriff
auf localhost einen OPTIONS-Preflight (Private Network Access), der beantwortet werden muss.
"""
import http.server, os, sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "docs"))


class H(http.server.SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, HEAD, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.send_header("Access-Control-Allow-Private-Network", "true")
        self.send_header("Cache-Control", "no-store")

    def end_headers(self):
        self.cors()
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def log_message(self, fmt, *a):
        sys.stderr.write("%s %s\n" % (self.command, fmt % a))


http.server.ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1]) if len(sys.argv) > 1 else 8765), H).serve_forever()
