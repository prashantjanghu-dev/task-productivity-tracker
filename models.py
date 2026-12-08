"""Task data model."""
from dataclasses import asdict, dataclass

FIELDS = ["id", "title", "description", "category", "priority", "status",
          "created_date", "due_date", "completed_date",
          "estimated_minutes", "actual_minutes"]


@dataclass
class Task:
    id: int
    title: str
    description: str = ""
    category: str = "Other"
    priority: str = "Medium"
    status: str = "Pending"
    created_date: str = ""
    due_date: str = ""
    completed_date: str = ""
    estimated_minutes: str = ""
    actual_minutes: str = ""

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, row: dict) -> "Task":
        data = {k: ("" if row.get(k) is None else str(row.get(k))) for k in FIELDS}
        data["id"] = int(data["id"])
        return cls(**data)
