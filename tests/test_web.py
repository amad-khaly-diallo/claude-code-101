import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest import mock

from todo import web
from todo.storage import TaskStore


class WebApiTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        store = TaskStore(Path(self.tmp.name) / "tasks.json")
        self.store_patch = mock.patch.object(web, "store", store)
        self.store_patch.start()
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), web.Handler)
        self.server.RequestHandlerClass.log_message = lambda *a: None  # silence les logs
        self.base = f"http://127.0.0.1:{self.server.server_address[1]}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.store_patch.stop()
        self.tmp.cleanup()

    def request(self, method, path, body=None):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(self.base + path, data=data, method=method)
        try:
            with urllib.request.urlopen(req) as res:
                return res.status, json.loads(res.read())
        except urllib.error.HTTPError as err:
            return err.code, json.loads(err.read())

    def test_done_then_undone(self):
        self.request("POST", "/api/tasks", {"title": "Tâche"})
        status, task = self.request("POST", "/api/tasks/1/done")
        self.assertEqual((status, task["done"]), (200, True))
        status, task = self.request("POST", "/api/tasks/1/undone")
        self.assertEqual((status, task["done"]), (200, False))

    def test_undone_unknown_id_returns_404(self):
        status, body = self.request("POST", "/api/tasks/42/undone")
        self.assertEqual(status, 404)
        self.assertIn("42", body["error"])


if __name__ == "__main__":
    unittest.main()
