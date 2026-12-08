"""Task Manager API application factory."""

from flask import Flask

from .events import EventBus
from .routes import bp
from .store import TaskStore


def create_app(config=None):
    app = Flask(__name__)
    app.config["TESTING"] = False
    if config:
        app.config.update(config)

    app.extensions["task_store"] = TaskStore()
    app.extensions["event_bus"] = EventBus()
    app.register_blueprint(bp)
    return app
