from app.analytics import compute_analytics


def test_empty():
    result = compute_analytics([])
    assert result["total"] == 0
    assert result["completion_rate"] == 0.0
    assert result["avg_completion_seconds"] is None


def test_counts_and_rate(store):
    store.create("a", priority="low")
    store.create("b", priority="high")
    t3 = store.create("c", priority="high")
    store.update(t3["id"], done=True)
    result = compute_analytics(store.list())
    assert result["total"] == 3
    assert result["completed"] == 1
    assert result["pending"] == 2
    assert result["completion_rate"] == 33.3
    assert result["by_priority"]["high"] == {"total": 2, "completed": 1}
    assert result["by_priority"]["low"] == {"total": 1, "completed": 0}
    assert result["avg_completion_seconds"] >= 0


def test_reopening_clears_completed_at(store):
    t = store.create("a")
    assert store.update(t["id"], done=True)["completed_at"] is not None
    assert store.update(t["id"], done=False)["completed_at"] is None
