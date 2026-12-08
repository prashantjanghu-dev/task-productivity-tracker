"""CSV (primary) and JSON (export) persistence with safe, atomic writes."""
import csv
import json
import logging
import os
import tempfile
from pathlib import Path

from .exceptions import StorageError
from .models import FIELDS, Task

log = logging.getLogger(__name__)


class TaskStorage:
    def __init__(self, path):
        self.path = Path(path)
        self.skipped_rows = 0  # corrupted rows ignored on last load

    def load(self) -> list:
        """Load all tasks. A missing file yields an empty list; bad rows are skipped."""
        self.skipped_rows = 0
        if not self.path.exists():
            return []
        tasks, seen = [], set()
        try:
            with open(self.path, newline="", encoding="utf-8") as fh:
                reader = csv.DictReader(fh)
                if reader.fieldnames is None:
                    return []
                missing = set(FIELDS) - set(reader.fieldnames)
                if missing:
                    raise StorageError(f"Data file is missing columns: {sorted(missing)}")
                for line_no, row in enumerate(reader, start=2):
                    try:
                        task = Task.from_dict(row)
                        if task.id in seen:
                            raise ValueError("duplicate id")
                        seen.add(task.id)
                        tasks.append(task)
                    except (ValueError, TypeError) as exc:
                        self.skipped_rows += 1
                        log.warning("Skipped bad row at line %s: %s", line_no, exc)
        except (OSError, UnicodeDecodeError, csv.Error) as exc:
            raise StorageError(f"Could not read '{self.path}': {exc}") from exc
        return tasks

    def save(self, tasks) -> None:
        """Write atomically (temp file + replace) so a crash never corrupts data."""
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            fd, tmp = tempfile.mkstemp(dir=self.path.parent, suffix=".tmp")
            with os.fdopen(fd, "w", newline="", encoding="utf-8") as fh:
                writer = csv.DictWriter(fh, fieldnames=FIELDS)
                writer.writeheader()
                for task in tasks:
                    writer.writerow(task.to_dict())
            os.replace(tmp, self.path)
        except OSError as exc:
            raise StorageError(f"Could not write '{self.path}': {exc}") from exc

    def export_json(self, tasks, json_path) -> Path:
        json_path = Path(json_path)
        try:
            json_path.parent.mkdir(parents=True, exist_ok=True)
            with open(json_path, "w", encoding="utf-8") as fh:
                json.dump([t.to_dict() for t in tasks], fh, indent=2)
        except OSError as exc:
            raise StorageError(f"Could not export JSON: {exc}") from exc
        return json_path
