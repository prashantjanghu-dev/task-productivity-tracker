"""Interactive menu. All input goes through validators and is retried on error."""
from pathlib import Path

from . import validation as v
from .analysis import format_report, load_dataframe, summarize
from .config import CATEGORIES, CHART_DIR, PRIORITIES, STATUSES
from .exceptions import StorageError, TaskError
from .manager import TaskManager, suggest_priority
from .visualization import create_all_charts

MENU = """
==================== TASK & PRODUCTIVITY TRACKER ====================
 1) Add task            5) Mark task complete
 2) View tasks          6) Delete task
 3) Search / filter     7) Productivity report
 4) Update task         8) Generate charts
 9) Export to JSON      0) Save & exit
======================================================================"""


def ask(prompt, validator=None, optional=False, default=None):
    """Prompt until the input passes `validator` (blank allowed when optional)."""
    while True:
        raw = input(prompt).strip()
        if raw == "" and default is not None:
            return default
        if raw == "" and optional:
            return ""
        try:
            return validator(raw) if validator else raw
        except TaskError as exc:
            print(f"  [!] {exc}")


def _choices(label, options):
    return f"{label} ({'/'.join(options)})"


def add_flow(m: TaskManager):
    title = ask("Title: ", v.validate_title)
    category = ask(_choices("Category", CATEGORIES) + " [Other]: ", v.validate_category, default="Other")
    due = ask("Due date YYYY-MM-DD (optional): ", v.validate_date, optional=True)
    suggested = suggest_priority(due, m.today)
    priority = ask(_choices("Priority", PRIORITIES) + f" [{suggested} suggested]: ",
                   v.validate_priority, default=suggested)
    est = ask("Estimated minutes (optional): ", lambda x: v.validate_minutes(x, label="estimated minutes"), optional=True)
    desc = ask("Description (optional): ", v.validate_description, optional=True)
    try:
        task = m.add_task(title, category, priority, due, desc, est)
        print(f"  Added task #{task.id}: {task.title}")
    except TaskError as exc:
        print(f"  [!] Could not add task: {exc}")


def view_flow(m: TaskManager):
    by = ask("Sort by id/priority/due/category [id]: ", default="id")
    try:
        print(m.format_table(m.sorted_tasks(by=by.lower())))
    except TaskError as exc:
        print(f"  [!] {exc}")


def search_flow(m: TaskManager):
    kw = input("Keyword (blank = any): ")
    cat = input("Category (blank = any): ").strip() or None
    pri = input("Priority (blank = any): ").strip() or None
    sta = input("Status (blank = any): ").strip() or None
    try:
        print(m.format_table(m.sorted_tasks(m.search(kw, cat, pri, sta))))
    except TaskError as exc:
        print(f"  [!] {exc}")


def update_flow(m: TaskManager):
    task = _pick(m)
    if not task:
        return
    print("Press Enter to keep the current value.")
    changes = {}
    fields = [("title", v.validate_title), ("category", v.validate_category),
              ("priority", v.validate_priority), ("status", v.validate_status),
              ("due_date", v.validate_date), ("estimated_minutes", v.validate_minutes)]
    for field, validator in fields:
        value = ask(f"{field} [{getattr(task, field) or '-'}]: ", validator, optional=True)
        if value != "":
            changes[field] = value
    try:
        m.update_task(task.id, **changes)
        print(f"  Updated task #{task.id}." if changes else "  Nothing changed.")
    except TaskError as exc:
        print(f"  [!] Update failed: {exc}")


def complete_flow(m: TaskManager):
    task = _pick(m)
    if not task:
        return
    actual = ask("Actual minutes spent (optional): ", lambda x: v.validate_minutes(x, label="actual minutes"), optional=True)
    try:
        m.complete_task(task.id, actual)
        print(f"  Task #{task.id} marked Completed on {task.completed_date}.")
    except TaskError as exc:
        print(f"  [!] {exc}")


def delete_flow(m: TaskManager):
    task = _pick(m)
    if task and input(f"Delete '{task.title}'? (y/N): ").strip().lower() == "y":
        m.delete_task(task.id)
        print("  Deleted.")
    elif task:
        print("  Cancelled.")


def _pick(m: TaskManager):
    raw = input("Task ID: ")
    try:
        return m.get(raw)
    except TaskError as exc:
        print(f"  [!] {exc}")
        return None


def report_flow(m: TaskManager):
    if not m.tasks:
        print("  No tasks yet - add some first.")
        return
    print(format_report(summarize(load_dataframe(m.storage.path, m.today))))


def charts_flow(m: TaskManager):
    if not m.tasks:
        print("  No tasks yet - add some first.")
        return
    df = load_dataframe(m.storage.path, m.today)
    for p in create_all_charts(df, summarize(df), CHART_DIR):
        print(f"  saved {Path(p).relative_to(Path(p).parents[2])}")


def export_flow(m: TaskManager):
    path = m.storage.export_json(m.tasks, m.storage.path.with_suffix(".json"))
    print(f"  Exported {len(m.tasks)} tasks to {path.name}")


ACTIONS = {"1": add_flow, "2": view_flow, "3": search_flow, "4": update_flow, "5": complete_flow,
           "6": delete_flow, "7": report_flow, "8": charts_flow, "9": export_flow}


def run(manager: TaskManager):
    if manager.storage.skipped_rows:
        print(f"Warning: {manager.storage.skipped_rows} corrupted row(s) were skipped while loading.")
    print(f"Loaded {len(manager.tasks)} task(s) from {manager.storage.path.name}")
    while True:
        print(MENU)
        try:
            choice = input("Choose an option: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nInput closed - saving and exiting.")
            break
        if choice == "0":
            break
        action = ACTIONS.get(choice)
        if not action:
            print("  [!] Invalid menu choice. Enter a number from 0 to 9.")
            continue
        try:
            action(manager)
        except StorageError as exc:
            print(f"  [!] Storage problem: {exc}")
        except (EOFError, KeyboardInterrupt):
            print("\nInput closed - saving and exiting.")
            break
    manager.save()
    print("Data saved. Goodbye!")
