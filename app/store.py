"""In-memory task storage (swap for a database in production)."""

from datetime import datetime, timezone
from itertools import count


class TaskStore:
    def __init__(self):
        self._tasks = {}
        self._ids = count(1)

    def create(self, title, description="", priority="medium"):
        task_id = next(self._ids)
        task = {
            "id": task_id,
            "title": title,
            "description": description,
            "priority": priority,
            "done": False,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "completed_at": None,
        }
        self._tasks[task_id] = task
        return task

    def get(self, task_id):
        return self._tasks.get(task_id)

    def list(self, done=None, priority=None):
        tasks = list(self._tasks.values())
        if done is not None:
            tasks = [t for t in tasks if t["done"] == done]
        if priority is not None:
            tasks = [t for t in tasks if t["priority"] == priority]
        return tasks

    def update(self, task_id, **fields):
        task = self._tasks.get(task_id)
        if task is None:
            return None
        if "done" in fields:
            if fields["done"] and not task["done"]:
                fields["completed_at"] = datetime.now(timezone.utc).isoformat()
            elif not fields["done"]:
                fields["completed_at"] = None
        task.update(fields)
        return task

    def delete(self, task_id):
        return self._tasks.pop(task_id, None) is not None
