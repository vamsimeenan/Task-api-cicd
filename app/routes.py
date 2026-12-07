"""REST endpoints."""

from flask import Blueprint, current_app, jsonify, request

from .validators import VALID_PRIORITIES, validate_task_payload

bp = Blueprint("tasks", __name__)


def _store():
    return current_app.extensions["task_store"]


def _error(message, status):
    return jsonify({"error": message}), status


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
    return jsonify(task), 200


@bp.delete("/tasks/<int:task_id>")
def delete_task(task_id):
    if not _store().delete(task_id):
        return _error("task not found", 404)
    return "", 204
