"""Serveur web minimal (bibliothèque standard uniquement) pour l'interface todo."""

import json
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .storage import DEFAULT_PATH, TaskStore

STATIC_DIR = Path(__file__).parent / "static"
store = TaskStore(Path(os.environ.get("TODO_FILE", DEFAULT_PATH)))

TASK_STATUS = re.compile(r"^/api/tasks/(\d+)/(done|undone)$")
TASK_ID = re.compile(r"^/api/tasks/(\d+)$")


class Handler(BaseHTTPRequestHandler):
    def _send_json(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self) -> dict:
        length = int(self.headers.get("Content-Length", 0))
        return json.loads(self.rfile.read(length) or b"{}")

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            body = (STATIC_DIR / "index.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path == "/api/tasks":
            self._send_json([t.to_dict() for t in store.load()])
        else:
            self._send_json({"error": "Introuvable"}, 404)

    def do_POST(self):
        if self.path == "/api/tasks":
            title = str(self._read_json().get("title", "")).strip()
            if not title:
                return self._send_json({"error": "Le titre est obligatoire"}, 400)
            return self._send_json(store.add(title).to_dict(), 201)
        if m := TASK_STATUS.match(self.path):
            try:
                task = store.set_done(int(m.group(1)), m.group(2) == "done")
                return self._send_json(task.to_dict())
            except KeyError as exc:
                return self._send_json({"error": exc.args[0]}, 404)
        self._send_json({"error": "Introuvable"}, 404)

    def do_DELETE(self):
        if m := TASK_ID.match(self.path):
            try:
                store.delete(int(m.group(1)))
                return self._send_json({"ok": True})
            except KeyError as exc:
                return self._send_json({"error": exc.args[0]}, 404)
        self._send_json({"error": "Introuvable"}, 404)


def main():
    port = int(os.environ.get("PORT", 8000))
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"Interface todo disponible sur http://localhost:{port}  (Ctrl+C pour arrêter)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nArrêt du serveur.")


if __name__ == "__main__":
    main()
