import json

from app.events import EventBus, format_sse, stream


def test_publish_reaches_all_subscribers():
    bus = EventBus()
    a, b = bus.subscribe(), bus.subscribe()
    bus.publish("task_created", {"id": 1})
    assert a.get_nowait() == {"type": "task_created", "data": {"id": 1}}
    assert b.get_nowait()["data"] == {"id": 1}


def test_unsubscribe_stops_delivery():
    bus = EventBus()
    q = bus.subscribe()
    assert bus.subscriber_count == 1
    bus.unsubscribe(q)
    assert bus.subscriber_count == 0
    bus.publish("x", {})
    assert q.empty()


def test_full_queue_drops_events_without_blocking():
    bus = EventBus()
    q = bus.subscribe()
    for i in range(150):
        bus.publish("tick", {"i": i})
    assert q.qsize() == 100


def test_format_sse():
    frame = format_sse({"type": "task_created", "data": {"id": 7}})
    assert frame.startswith("event: task_created\n")
    assert json.loads(frame.split("data: ")[1]) == {"id": 7}
    assert frame.endswith("\n\n")


def test_stream_yields_connect_event_and_keepalive_then_cleans_up():
    bus = EventBus()
    gen = stream(bus, keepalive_seconds=0.01)
    assert next(gen) == ": connected\n\n"
    assert bus.subscriber_count == 1
    bus.publish("task_deleted", {"id": 3})
    assert "task_deleted" in next(gen)
    assert next(gen) == ": keepalive\n\n"
    gen.close()
    assert bus.subscriber_count == 0
