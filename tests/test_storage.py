import tempfile
import unittest
from pathlib import Path

from todo.storage import TaskStore


class TaskStoreTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = TaskStore(Path(self.tmp.name) / "tasks.json")

    def tearDown(self):
        self.tmp.cleanup()

    def test_load_empty(self):
        self.assertEqual(self.store.load(), [])

    def test_add_assigns_incrementing_ids(self):
        a = self.store.add("Acheter du pain")
        b = self.store.add("Réviser Claude Code")
        self.assertEqual((a.id, b.id), (1, 2))
        self.assertEqual(len(self.store.load()), 2)

    def test_mark_done(self):
        task = self.store.add("Faire du sport")
        self.store.mark_done(task.id)
        self.assertTrue(self.store.load()[0].done)

    def test_mark_undone(self):
        task = self.store.add("Faire du sport")
        self.store.mark_done(task.id)
        self.store.mark_undone(task.id)
        self.assertFalse(self.store.load()[0].done)

    def test_mark_undone_unknown_id(self):
        with self.assertRaises(KeyError):
            self.store.mark_undone(42)

    def test_mark_done_unknown_id(self):
        with self.assertRaises(KeyError):
            self.store.mark_done(42)

    def test_delete(self):
        task = self.store.add("À supprimer")
        self.store.delete(task.id)
        self.assertEqual(self.store.load(), [])


if __name__ == "__main__":
    unittest.main()
