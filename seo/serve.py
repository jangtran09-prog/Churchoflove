#!/usr/bin/env python3
"""Local preview only: serves out/ with clean URLs (/rosary -> rosary.html), assets from preview-assets/."""
import http.server, pathlib, sys

HERE = pathlib.Path(__file__).parent


class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        rel = path.split("?")[0].split("#")[0].strip("/")
        for cand in (HERE / "out" / rel, HERE / "out" / (rel + ".html"), HERE / "preview-assets" / rel):
            if cand.is_file():
                return str(cand)
        return str(HERE / "out" / (rel or "index.html"))


http.server.ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1]) if len(sys.argv) > 1 else 8765), H).serve_forever()
