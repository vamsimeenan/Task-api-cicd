"""Analytics computed from the current task list."""

from datetime import datetime

from .validators import VALID_PRIORITIES


def compute_analytics(tasks):
    total = len(tasks)
    completed = [t for t in tasks if t["done"]]
    pending = total - len(completed)

    by_priority = {p: {"total": 0, "completed": 0} for p in VALID_PRIORITIES}
    for t in tasks:
        by_priority[t["priority"]]["total"] += 1
        if t["done"]:
            by_priority[t["priority"]]["completed"] += 1

    durations = []
    for t in completed:
        if t.get("completed_at"):
            start = datetime.fromisoformat(t["created_at"])
            end = datetime.fromisoformat(t["completed_at"])
            durations.append((end - start).total_seconds())

    return {
        "total": total,
        "completed": len(completed),
        "pending": pending,
        "completion_rate": round(len(completed) / total * 100, 1) if total else 0.0,
        "by_priority": by_priority,
        "avg_completion_seconds": round(sum(durations) / len(durations), 2) if durations else None,
    }
