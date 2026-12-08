import tempfile
import unittest
from pathlib import Path

from taskmanager import TaskManager, TaskStorage
from taskmanager.analysis import generate_insights, load_dataframe, summarize
from taskmanager.visualization import create_all_charts

TODAY = "2026-12-07"


class TestAnalysis(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "t.csv"
        m = TaskManager(TaskStorage(self.path), today=TODAY)
        a = m.add_task("A", "Work", "High", "2026-12-03", estimated_minutes=60, created_date="2026-12-01")
        b = m.add_task("B", "Work", "Low", "2026-12-04", estimated_minutes=30, created_date="2026-12-01")
        m.add_task("C", "Study", "Low", "2026-12-02", created_date="2026-12-01")  # overdue, open
        m.add_task("D", "Study", "Medium", "2026-12-20", created_date="2026-12-01")
        m.complete_task(a.id, 90, "2026-12-03")   # on time
        m.complete_task(b.id, 30, "2026-12-05")   # late

    def tearDown(self):
        self.tmp.cleanup()

    def test_known_metrics(self):
        s = summarize(load_dataframe(self.path, TODAY))
        self.assertEqual(s["total"], 4)
        self.assertEqual(s["completed"], 2)
        self.assertEqual(s["completion_rate"], 50.0)
        self.assertEqual(s["on_time_rate"], 50.0)
        self.assertEqual(s["overdue"], 1)
        self.assertEqual(s["avg_days_to_complete"], 3.0)
        self.assertEqual(s["total_minutes"], 120)
        self.assertEqual(s["avg_estimation_ratio"], 1.25)  # (90/60 + 30/30) / 2

    def test_category_table(self):
        s = summarize(load_dataframe(self.path, TODAY))
        self.assertEqual(s["by_category"].loc["Work", "completion_rate"], 100.0)
        self.assertEqual(s["by_category"].loc["Study", "completion_rate"], 0.0)

    def test_insights_and_charts(self):
        df = load_dataframe(self.path, TODAY)
        s = summarize(df)
        self.assertGreaterEqual(len(generate_insights(s)), 3)
        with tempfile.TemporaryDirectory() as out:
            files = create_all_charts(df, s, out)
            self.assertEqual(len(files), 5)
            self.assertTrue(all(Path(f).stat().st_size > 1000 for f in files))

    def test_single_task_dataset_does_not_crash(self):
        p = Path(self.tmp.name) / "one.csv"
        TaskManager(TaskStorage(p), today=TODAY).add_task("Only")
        s = summarize(load_dataframe(p, TODAY))
        self.assertEqual(s["completion_rate"], 0.0)
        generate_insights(s)


if __name__ == "__main__":
    unittest.main()
