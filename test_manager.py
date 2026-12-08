import tempfile
import unittest
from pathlib import Path

from taskmanager import TaskManager, TaskStorage
from taskmanager.exceptions import TaskNotFoundError, ValidationError
from taskmanager.manager import suggest_priority

TODAY = "2026-12-07"


class TestManager(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "tasks.csv"
        self.m = TaskManager(TaskStorage(self.path), today=TODAY)

    def tearDown(self):
        self.tmp.cleanup()

    def test_add_assigns_incrementing_ids(self):
        a = self.m.add_task("A")
        b = self.m.add_task("B")
        self.assertEqual((a.id, b.id), (1, 2))

    def test_add_persists_to_csv(self):
        self.m.add_task("Persist me", "Work", "High", "2026-12-10")
        reloaded = TaskManager(TaskStorage(self.path), today=TODAY)
        self.assertEqual(reloaded.tasks[0].title, "Persist me")

    def test_invalid_add_leaves_no_task(self):
        with self.assertRaises(ValidationError):
            self.m.add_task("")
        self.assertEqual(len(self.m.tasks), 0)

    def test_priority_rules(self):
        self.assertEqual(suggest_priority("2026-12-07", TODAY), "High")   # due today
        self.assertEqual(suggest_priority("2026-12-08", TODAY), "High")   # boundary: 1 day
        self.assertEqual(suggest_priority("2026-12-09", TODAY), "Medium")
        self.assertEqual(suggest_priority("2026-12-10", TODAY), "Medium")  # boundary: 3 days
        self.assertEqual(suggest_priority("2026-12-11", TODAY), "Low")
        self.assertEqual(suggest_priority("", TODAY), "Low")

    def test_update_all_or_nothing(self):
        t = self.m.add_task("Orig", "Work", "Low")
        with self.assertRaises(ValidationError):
            self.m.update_task(t.id, title="Changed", priority="Bogus")
        self.assertEqual(self.m.get(t.id).title, "Orig")  # not partially applied

    def test_complete_sets_date_and_reopen_clears(self):
        t = self.m.add_task("Finish")
        self.m.complete_task(t.id, actual_minutes=30)
        self.assertEqual(self.m.get(t.id).completed_date, TODAY)
        self.m.update_task(t.id, status="In Progress")
        self.assertEqual(self.m.get(t.id).completed_date, "")

    def test_completed_before_created_rejected(self):
        t = self.m.add_task("X")
        with self.assertRaises(ValidationError):
            self.m.complete_task(t.id, completed_date="2026-01-01")

    def test_unknown_field_rejected(self):
        t = self.m.add_task("X")
        with self.assertRaises(ValidationError):
            self.m.update_task(t.id, colour="red")

    def test_delete_and_missing(self):
        t = self.m.add_task("Del")
        self.m.delete_task(t.id)
        with self.assertRaises(TaskNotFoundError):
            self.m.delete_task(t.id)
        with self.assertRaises(TaskNotFoundError):
            self.m.get(9999)

    def test_ids_not_reused_after_delete_of_non_last(self):
        a, b = self.m.add_task("A"), self.m.add_task("B")
        self.m.delete_task(a.id)
        self.assertEqual(self.m.add_task("C").id, b.id + 1)

    def test_search_filters(self):
        self.m.add_task("Read Python book", "Study", "High")
        self.m.add_task("Buy milk", "Personal", "Low")
        self.assertEqual(len(self.m.search("python")), 1)
        self.assertEqual(len(self.m.search(category="personal")), 1)
        self.assertEqual(len(self.m.search("zzz")), 0)
        with self.assertRaises(ValidationError):
            self.m.search(category="Nope")

    def test_sort_and_overdue(self):
        self.m.add_task("Late", due_date="2026-12-07", priority="Low", created_date="2026-12-01")
        late = self.m.add_task("Older", due_date="2026-12-02", priority="Low", created_date="2026-12-01")
        self.assertTrue(self.m.is_overdue(late))
        self.assertEqual(self.m.sorted_tasks(by="due")[0].id, late.id)
        with self.assertRaises(ValidationError):
            self.m.sorted_tasks(by="colour")

    def test_empty_table(self):
        self.assertIn("no tasks", self.m.format_table([]))


if __name__ == "__main__":
    unittest.main()
