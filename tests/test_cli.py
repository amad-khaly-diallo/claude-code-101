import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from todo.cli import main


class CliTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        env = {"TODO_FILE": str(Path(self.tmp.name) / "tasks.json")}
        self.env_patch = mock.patch.dict(os.environ, env)
        self.env_patch.start()

    def tearDown(self):
        self.env_patch.stop()
        self.tmp.cleanup()

    def run_cli(self, *args) -> tuple[int, str]:
        out = io.StringIO()
        with redirect_stdout(out):
            code = main(list(args))
        return code, out.getvalue()

    def test_add_then_list(self):
        self.run_cli("add", "Lire", "la", "doc")
        code, out = self.run_cli("list")
        self.assertEqual(code, 0)
        self.assertIn("[ ] #1 Lire la doc", out)

    def test_done_shows_checkmark(self):
        self.run_cli("add", "Tâche")
        self.run_cli("done", "1")
        _, out = self.run_cli("list")
        self.assertIn("[x] #1 Tâche", out)

    def test_undone_removes_checkmark(self):
        self.run_cli("add", "Tâche")
        self.run_cli("done", "1")
        code, _ = self.run_cli("undone", "1")
        _, out = self.run_cli("list")
        self.assertEqual(code, 0)
        self.assertIn("[ ] #1 Tâche", out)


if __name__ == "__main__":
    unittest.main()
