"""Integration tests exercising the full HTTP layer."""


def make_task(client, **overrides):
    payload = {"title": "Sample task", **overrides}
    return client.post("/tasks", json=payload)


def test_health(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.get_json() == {"status": "ok"}


def test_create_task(client):
    res = make_task(client, description="desc", priority="high")
    assert res.status_code == 201
    body = res.get_json()
    assert body["title"] == "Sample task"
    assert body["priority"] == "high"
    assert body["done"] is False


def test_create_task_defaults(client):
    body = make_task(client).get_json()
    assert body["priority"] == "medium"
    assert body["description"] == ""


def test_create_task_validation_error(client):
    res = client.post("/tasks", json={"priority": "nope"})
    assert res.status_code == 400
    assert "errors" in res.get_json()


def test_create_task_invalid_json(client):
    res = client.post("/tasks", data="not json", content_type="application/json")
    assert res.status_code == 400


def test_get_task(client):
    task_id = make_task(client).get_json()["id"]
    res = client.get(f"/tasks/{task_id}")
    assert res.status_code == 200
    assert res.get_json()["id"] == task_id


def test_get_missing_task(client):
    assert client.get("/tasks/42").status_code == 404


def test_list_and_filters(client):
    make_task(client, title="a", priority="low")
    tid = make_task(client, title="b", priority="high").get_json()["id"]
    client.put(f"/tasks/{tid}", json={"done": True})

    assert len(client.get("/tasks").get_json()) == 2
    assert len(client.get("/tasks?done=true").get_json()) == 1
    assert len(client.get("/tasks?done=false").get_json()) == 1
    assert len(client.get("/tasks?priority=low").get_json()) == 1


def test_list_invalid_filters(client):
    assert client.get("/tasks?done=maybe").status_code == 400
    assert client.get("/tasks?priority=urgent").status_code == 400


def test_update_task(client):
    tid = make_task(client).get_json()["id"]
    res = client.put(f"/tasks/{tid}", json={"title": "Updated", "done": True})
    assert res.status_code == 200
    assert res.get_json()["title"] == "Updated"
    assert res.get_json()["done"] is True


def test_update_validation_and_missing(client):
    tid = make_task(client).get_json()["id"]
    assert client.put(f"/tasks/{tid}", json={"priority": "bad"}).status_code == 400
    assert client.put("/tasks/999", json={"done": True}).status_code == 404


def test_delete_task(client):
    tid = make_task(client).get_json()["id"]
    assert client.delete(f"/tasks/{tid}").status_code == 204
    assert client.get(f"/tasks/{tid}").status_code == 404
    assert client.delete(f"/tasks/{tid}").status_code == 404


def test_full_lifecycle(client):
    tid = make_task(client, title="Ship it").get_json()["id"]
    client.put(f"/tasks/{tid}", json={"done": True})
    assert client.get(f"/tasks/{tid}").get_json()["done"] is True
    client.delete(f"/tasks/{tid}")
    assert client.get("/tasks").get_json() == []
