"""Generate a reproducible, realistic sample dataset (12 weeks of tasks)."""
import random
from datetime import datetime, timedelta

from .config import DATE_FMT
from .manager import TaskManager
from .storage import TaskStorage

REFERENCE_TODAY = "2026-12-07"

TITLES = {
    "Work": ["Prepare weekly report", "Reply to client emails", "Update project plan", "Code review",
             "Team stand-up notes", "Fix reported bug", "Draft proposal", "Plan sprint backlog"],
    "Study": ["Read Python chapter", "Practice Pandas exercises", "Revise statistics notes",
              "Finish assignment", "Watch lecture", "Solve practice quiz", "Write lab report"],
    "Personal": ["Clean the desk", "Call family", "Grocery shopping", "Book train tickets",
                 "Organise photos", "Repair bicycle"],
    "Health": ["Morning run", "Gym session", "Doctor appointment", "Meal prep", "Yoga session"],
    "Finance": ["Pay electricity bill", "Update expense sheet", "Review budget", "File receipts"],
    "Other": ["Renew library card", "Update resume", "Backup laptop", "Plan weekend trip"],
}
# (weight of being picked, probability of completion) - Study is strongest, Health weakest
CATEGORY_PROFILE = {"Work": (0.28, 0.85), "Study": (0.28, 0.92), "Personal": (0.14, 0.78),
                    "Health": (0.12, 0.60), "Finance": (0.10, 0.88), "Other": (0.08, 0.70)}


def generate(csv_path, n_tasks=90, seed=42) -> TaskManager:
    rng = random.Random(seed)
    path = __import__("pathlib").Path(csv_path)
    if path.exists():
        path.unlink()
    manager = TaskManager(TaskStorage(path), today=REFERENCE_TODAY)
    today = datetime.strptime(REFERENCE_TODAY, DATE_FMT)
    start = today - timedelta(days=84)
    cats = list(CATEGORY_PROFILE)
    weights = [CATEGORY_PROFILE[c][0] for c in cats]

    for _ in range(n_tasks):
        cat = rng.choices(cats, weights)[0]
        created = start + timedelta(days=rng.randint(0, 82))
        due = created + timedelta(days=rng.randint(1, 10))
        est = rng.choice([15, 20, 30, 45, 60, 90, 120, 180])
        pri = rng.choices(["High", "Medium", "Low"], [0.3, 0.45, 0.25])[0]
        task = manager.add_task(
            title=rng.choice(TITLES[cat]), category=cat, priority=pri,
            due_date=due.strftime(DATE_FMT), estimated_minutes=est,
            created_date=created.strftime(DATE_FMT),
            description=f"Sample {cat.lower()} task")
        # older tasks are more likely to be finished
        age_days = (today - created).days
        p_done = CATEGORY_PROFILE[cat][1] * (1.0 if age_days > 14 else 0.55)
        if rng.random() < p_done:
            lag = min(int(rng.gammavariate(2.0, 1.8)), 12)
            done = created + timedelta(days=lag)
            if done.weekday() >= 5 and rng.random() < 0.8:  # few weekend completions
                back = done - timedelta(days=done.weekday() - 4)  # previous Friday
                fwd = done + timedelta(days=7 - done.weekday())   # next Monday
                done = back if (rng.random() < 0.5 and back >= created) else fwd
            if done > today:
                done = today
            actual = max(5, min(480, int(est * rng.uniform(0.7, 1.6))))
            manager.complete_task(task.id, actual_minutes=actual,
                                  completed_date=done.strftime(DATE_FMT))
        elif rng.random() < 0.25:
            manager.update_task(task.id, status="In Progress")
    return manager
