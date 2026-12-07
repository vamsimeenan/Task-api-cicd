def test_create_assigns_incrementing_ids(store):
    assert store.create("a")["id"] == 1
    assert store.create("b")["id"] == 2


def test_get_missing_returns_none(store):
    assert store.get(99) is None


def test_list_filters(store):
    store.create("a", priority="low")
    t2 = store.create("b", priority="high")
    store.update(t2["id"], done=True)
    assert len(store.list()) == 2
    assert [t["title"] for t in store.list(done=True)] == ["b"]
    assert [t["title"] for t in store.list(priority="low")] == ["a"]


def test_update_and_delete(store):
    task = store.create("a")
    assert store.update(task["id"], title="z")["title"] == "z"
    assert store.update(999, title="z") is None
    assert store.delete(task["id"]) is True
    assert store.delete(task["id"]) is False
