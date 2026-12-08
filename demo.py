"""Scripted end-to-end demonstration (works on a temporary copy of the data)."""
import shutil
import tempfile
from pathlib import Path

from taskmanager import TaskManager, TaskStorage, TaskError
from taskmanager.config import DATA_FILE
from taskmanager.sample_data import REFERENCE_TODAY


def step(title):
    print(f"\n### {title}")


def attempt(label, func):
    """Run func; show success output or the handled error message."""
    try:
        result = func()
        print(f"[OK]    {label}")
        return result
    except TaskError as exc:
        print(f"[ERROR] {label}\n        -> {type(exc).__name__}: {exc}")


def run_demo():
    tmp = Path(tempfile.mkdtemp()) / "tasks.csv"
    shutil.copy(DATA_FILE, tmp)
    m = TaskManager(TaskStorage(tmp), today=REFERENCE_TODAY)
    print(f"Demo date: {m.today} | loaded {len(m.tasks)} tasks from a temporary copy")

    step("ADD (valid) - priority auto-suggested from due date")
    t = attempt("add 'Submit project report' due 2026-12-08",
                lambda: m.add_task("Submit project report", "Study", due_date="2026-12-08", estimated_minutes=90))
    print(m.format_table([t]))

    step("ADD (invalid inputs are rejected, data unchanged)")
    attempt("empty title", lambda: m.add_task("   "))
    attempt("bad category 'Gaming'", lambda: m.add_task("X", category="Gaming"))
    attempt("impossible date 2026-02-30", lambda: m.add_task("X", due_date="2026-02-30"))
    attempt("due before created", lambda: m.add_task("X", due_date="2026-12-01"))
    attempt("estimate 'abc'", lambda: m.add_task("X", estimated_minutes="abc"))
    attempt("estimate 0 (below boundary)", lambda: m.add_task("X", estimated_minutes=0))
    attempt("estimate 1441 (above boundary)", lambda: m.add_task("X", estimated_minutes=1441))
    print(f"Task count still {len(m.tasks)} (expected 91)")

    step("SEARCH")
    print(m.format_table(m.sorted_tasks(m.search("report", status="Pending"), by="due")))

    step("UPDATE")
    attempt("set status In Progress", lambda: m.update_task(t.id, status="In Progress"))
    attempt("update with bad priority 'Urgent'", lambda: m.update_task(t.id, priority="Urgent"))
    attempt("update unknown task 9999", lambda: m.update_task(9999, title="Nope"))
    print(m.format_table([m.get(t.id)]))

    step("COMPLETE")
    attempt("complete with 80 actual minutes", lambda: m.complete_task(t.id, actual_minutes=80))
    done = m.get(t.id)
    print(f"status={done.status}, completed_date={done.completed_date}, actual={done.actual_minutes} min")

    step("DELETE")
    attempt("delete task", lambda: m.delete_task(t.id))
    attempt("delete same task again", lambda: m.delete_task(t.id))
    attempt("delete with ID 'abc'", lambda: m.delete_task("abc"))

    step("DISPLAY (top 5 by priority, overdue flagged)")
    print(m.format_table(m.sorted_tasks(m.search(status="Pending"), by="priority")[:5]))

    step("PERSISTENCE - reload from CSV")
    reloaded = TaskManager(TaskStorage(tmp), today=REFERENCE_TODAY)
    print(f"Reloaded {len(reloaded.tasks)} tasks (expected 90 after add + delete)")
    shutil.rmtree(tmp.parent)
