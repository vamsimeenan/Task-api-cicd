"""Tiny in-process pub/sub used to push live updates to browsers (Server-Sent Events)."""

import json
import queue
import threading


class EventBus:
    def __init__(self):
        self._subscribers = set()
        self._lock = threading.Lock()

    def subscribe(self):
        q = queue.Queue(maxsize=100)
        with self._lock:
            self._subscribers.add(q)
        return q

    def unsubscribe(self, q):
        with self._lock:
            self._subscribers.discard(q)

    def publish(self, event_type, data):
        message = {"type": event_type, "data": data}
        with self._lock:
            subscribers = list(self._subscribers)
        for q in subscribers:
            try:
                q.put_nowait(message)
            except queue.Full:
                pass  # slow client: drop the event rather than block the API

    @property
    def subscriber_count(self):
        with self._lock:
            return len(self._subscribers)


def format_sse(message):
    """Format a message dict as a Server-Sent Event frame."""
    return f"event: {message['type']}\ndata: {json.dumps(message['data'])}\n\n"


def stream(bus, keepalive_seconds=15):
    """Generator yielding SSE frames until the client disconnects."""
    q = bus.subscribe()
    try:
        yield ": connected\n\n"
        while True:
            try:
                yield format_sse(q.get(timeout=keepalive_seconds))
            except queue.Empty:
                yield ": keepalive\n\n"
    finally:
        bus.unsubscribe(q)
