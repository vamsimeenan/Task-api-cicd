"""REST endpoints."""

from flask import Blueprint, Response, current_app, jsonify, render_template, request

from .analytics import compute_analytics
from .events import stream
from .validators import VALID_PRIORITIES, validate_task_payload

bp = Blueprint("tasks", __name__)


def _store():
    return current_app.extensions["task_store"]


def _bus():
    return current_app.extensions["event_bus"]


def _error(message, status):
    return jsonify({"error": message}), status


@bp.get("/")
def dashboard():
    return render_template("dashboard.html")


@bp.get("/analytics")
def analytics():
    return jsonify(compute_analytics(_store().list())), 200


@bp.get("/events")
def events():
    response = Response(stream(_bus()), mimetype="text/event-stream")
    response.headers["Cache-Control"] = "no-cache"
    response.headers["X-Accel-Buffering"] = "no"
    return response


@bp.get("/health")
def health():
    return jsonify({"status": "ok"}), 200


@bp.get("/tasks")
def list_tasks():
    done_arg = request.args.get("done")
    priority = request.args.get("priority")

    done = None
    if done_arg is not None:
        if done_arg.lower() not in ("true", "false"):
            return _error("done must be 'true' or 'false'", 400)
        done = done_arg.lower() == "true"

    if priority is not None and priority not in VALID_PRIORITIES:
        return _error("invalid priority filter", 400)

    return jsonify(_store().list(done=done, priority=priority)), 200


@bp.post("/tasks")
def create_task():
    data = request.get_json(silent=True)
    errors = validate_task_payload(data)
    if errors:
        return jsonify({"errors": errors}), 400
    task = _store().create(
        title=data["title"].strip(),
        description=data.get("description", ""),
        priority=data.get("priority", "medium"),
    )
    _bus().publish("task_created", task)
    return jsonify(task), 201


@bp.get("/tasks/<int:task_id>")
def get_task(task_id):
    task = _store().get(task_id)
    if task is None:
        return _error("task not found", 404)
    return jsonify(task), 200


@bp.put("/tasks/<int:task_id>")
def update_task(task_id):
    data = request.get_json(silent=True)
    errors = validate_task_payload(data, partial=True)
    if errors:
        return jsonify({"errors": errors}), 400
    allowed = {k: v for k, v in data.items() if k in ("title", "description", "priority", "done")}
    task = _store().update(task_id, **allowed)
    if task is None:
        return _error("task not found", 404)
    _bus().publish("task_updated", task)
    return jsonify(task), 200


@bp.delete("/tasks/<int:task_id>")
def delete_task(task_id):
    if not _store().delete(task_id):
        return _error("task not found", 404)
    _bus().publish("task_deleted", {"id": task_id})
    return "", 204
