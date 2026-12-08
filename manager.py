"""Core task operations: add, update, delete, search, display, save."""
from datetime import datetime

from . import validation as v
from .config import DATE_FMT, DEFAULT_PRIORITY, PRIORITY_RULES, PRIORITY_WEIGHT
from .exceptions import TaskNotFoundError, ValidationError
from .models import Task
from .storage import TaskStorage


def suggest_priority(due_date: str, today: str = None) -> str:
    """Priority rule: due <=1 day -> High, <=3 days -> Medium, else (or no date) Low."""
    if not due_date:
        return DEFAULT_PRIORITY
    today_d = datetime.strptime(today or v.today_str(), DATE_FMT).date()
    days = (datetime.strptime(due_date, DATE_FMT).date() - today_d).days
    for limit, priority in PRIORITY_RULES:
        if days <= limit:
            return priority
    return DEFAULT_PRIORITY


class TaskManager:
    def __init__(self, storage: TaskStorage, today: str = None):
        self.storage = storage
        self.today = today or v.today_str()  # injectable for reproducible demos/tests
        self.tasks = storage.load()

    # ---------- helpers ----------
    def _next_id(self) -> int:
        return max((t.id for t in self.tasks), default=0) + 1

    def get(self, task_id) -> Task:
        task_id = v.validate_task_id(task_id)
        for task in self.tasks:
            if task.id == task_id:
                return task
        raise TaskNotFoundError(f"No task with ID {task_id}.")

    def save(self) -> None:
        self.storage.save(self.tasks)

    # ---------- create ----------
    def add_task(self, title, category="Other", priority=None, due_date="",
                 description="", estimated_minutes="", created_date=None) -> Task:
        created = v.validate_date(created_date or self.today, allow_empty=False, label="created date")
        due = v.validate_date(due_date, label="due date")
        v.validate_date_order(created, due)
        priority = v.validate_priority(priority) if priority not in (None, "") \
            else suggest_priority(due, created)
        task = Task(
            id=self._next_id(),
            title=v.validate_title(title),
            description=v.validate_description(description),
            category=v.validate_category(category),
            priority=priority,
            status="Pending",
            created_date=created,
            due_date=due,
            estimated_minutes=v.validate_minutes(estimated_minutes, label="estimated minutes"),
        )
        self.tasks.append(task)
        self.save()
        return task

    # ---------- update ----------
    def update_task(self, task_id, **changes) -> Task:
        task = self.get(task_id)
        allowed = {"title", "description", "category", "priority", "status", "due_date",
                   "estimated_minutes", "actual_minutes", "completed_date"}
        unknown = set(changes) - allowed
        if unknown:
            raise ValidationError(f"Cannot update field(s): {sorted(unknown)}")
        # validate everything first, apply only if all pass (all-or-nothing)
        clean = {}
        rules = {
            "title": v.validate_title, "description": v.validate_description,
            "category": v.validate_category, "priority": v.validate_priority,
            "status": v.validate_status,
            "due_date": lambda x: v.validate_date(x, label="due date"),
            "completed_date": lambda x: v.validate_date(x, label="completed date"),
            "estimated_minutes": lambda x: v.validate_minutes(x, label="estimated minutes"),
            "actual_minutes": lambda x: v.validate_minutes(x, label="actual minutes"),
        }
        for key, value in changes.items():
            clean[key] = rules[key](value)
        v.validate_date_order(task.created_date, clean.get("due_date", task.due_date))
        new_status = clean.get("status", task.status)
        if new_status == "Completed":
            clean.setdefault("completed_date", task.completed_date or self.today)
            if clean["completed_date"] < task.created_date:
                raise ValidationError("Completed date cannot be before created date.")
        else:
            clean["completed_date"] = ""
        for key, value in clean.items():
            setattr(task, key, value)
        self.save()
        return task

    def complete_task(self, task_id, actual_minutes="", completed_date=None) -> Task:
        changes = {"status": "Completed", "actual_minutes": actual_minutes}
        if completed_date:
            changes["completed_date"] = completed_date
        return self.update_task(task_id, **changes)

    # ---------- delete ----------
    def delete_task(self, task_id) -> Task:
        task = self.get(task_id)
        self.tasks.remove(task)
        self.save()
        return task

    # ---------- search / display ----------
    def search(self, keyword="", category=None, priority=None, status=None) -> list:
        keyword = (keyword or "").strip().lower()
        cat = v.validate_category(category) if category else None
        pri = v.validate_priority(priority) if priority else None
        sta = v.validate_status(status) if status else None
        results = []
        for t in self.tasks:
            if keyword and keyword not in f"{t.title} {t.description}".lower():
                continue
            if cat and t.category != cat:
                continue
            if pri and t.priority != pri:
                continue
            if sta and t.status != sta:
                continue
            results.append(t)
        return results

    def sorted_tasks(self, tasks=None, by="id") -> list:
        tasks = self.tasks if tasks is None else tasks
        keys = {
            "id": lambda t: t.id,
            "priority": lambda t: (-PRIORITY_WEIGHT[t.priority], t.due_date or "9999"),
            "due": lambda t: (t.due_date or "9999", -PRIORITY_WEIGHT[t.priority]),
            "category": lambda t: (t.category, t.id),
        }
        if by not in keys:
            raise ValidationError(f"Cannot sort by '{by}'. Use: {', '.join(keys)}.")
        return sorted(tasks, key=keys[by])

    def is_overdue(self, task: Task) -> bool:
        return bool(task.due_date) and task.status != "Completed" and task.due_date < self.today

    def format_table(self, tasks) -> str:
        if not tasks:
            return "(no tasks to show)"
        head = f"{'ID':>4}  {'Title':<32} {'Category':<9} {'Priority':<8} {'Status':<11} {'Due':<10}  Flag"
        lines = [head, "-" * len(head)]
        for t in tasks:
            title = t.title if len(t.title) <= 32 else t.title[:29] + "..."
            flag = "OVERDUE" if self.is_overdue(t) else ""
            lines.append(f"{t.id:>4}  {title:<32} {t.category:<9} {t.priority:<8} "
                         f"{t.status:<11} {t.due_date or '-':<10}  {flag}")
        lines.append(f"({len(tasks)} task{'s' if len(tasks) != 1 else ''})")
        return "\n".join(lines)
