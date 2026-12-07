import pytest

from app import create_app
from app.store import TaskStore


@pytest.fixture
def app():
    return create_app({"TESTING": True})


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def store():
    return TaskStore()
