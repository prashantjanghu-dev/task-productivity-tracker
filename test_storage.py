import tempfile
import unittest
from pathlib import Path

from taskmanager import TaskManager, TaskStorage
from taskmanager.exceptions import StorageError


class TestStorage(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_missing_file_gives_empty_list(self):
        self.assertEqual(TaskStorage(self.dir / "none.csv").load(), [])

    def test_empty_file_gives_empty_list(self):
        p = self.dir / "empty.csv"
        p.write_text("")
        self.assertEqual(TaskStorage(p).load(), [])

    def test_missing_columns_raises(self):
        p = self.dir / "bad.csv"
        p.write_text("id,title\n1,Hello\n")
        with self.assertRaises(StorageError):
            TaskStorage(p).load()

    def test_corrupted_rows_skipped(self):
        p = self.dir / "t.csv"
        m = TaskManager(TaskStorage(p), today="2026-12-07")
        m.add_task("Good")
        with open(p, "a", encoding="utf-8") as fh:
            fh.write("notanumber,Bad,,Work,Low,Pending,2026-12-07,,,,\n")
            fh.write("1,Duplicate id,,Work,Low,Pending,2026-12-07,,,,\n")
        storage = TaskStorage(p)
        tasks = storage.load()
        self.assertEqual(len(tasks), 1)
        self.assertEqual(storage.skipped_rows, 2)

    def test_unwritable_path_raises(self):
        blocker = self.dir / "file.txt"
        blocker.write_text("x")
        with self.assertRaises(StorageError):
            TaskStorage(blocker / "sub" / "tasks.csv").save([])

    def test_special_characters_round_trip(self):
        p = self.dir / "t.csv"
        m = TaskManager(TaskStorage(p), today="2026-12-07")
        m.add_task('Quote "this", comma, ünïcode ✓', description="line, with, commas")
        self.assertEqual(TaskStorage(p).load()[0].title, 'Quote "this", comma, ünïcode ✓')

    def test_json_export(self):
        p = self.dir / "t.csv"
        m = TaskManager(TaskStorage(p), today="2026-12-07")
        m.add_task("Export")
        out = m.storage.export_json(m.tasks, self.dir / "out" / "t.json")
        self.assertTrue(out.exists())


if __name__ == "__main__":
    unittest.main()
