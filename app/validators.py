"""Input validation helpers."""

VALID_PRIORITIES = ("low", "medium", "high")
MAX_TITLE_LENGTH = 100


def validate_task_payload(data, partial=False):
    """Return a list of error strings; empty list means valid."""
    errors = []
    if not isinstance(data, dict):
        return ["Request body must be a JSON object"]

    if not partial and "title" not in data:
        errors.append("title is required")

    if "title" in data:
        title = data["title"]
        if not isinstance(title, str) or not title.strip():
            errors.append("title must be a non-empty string")
        elif len(title) > MAX_TITLE_LENGTH:
            errors.append(f"title must be at most {MAX_TITLE_LENGTH} characters")

    if "description" in data and not isinstance(data["description"], str):
        errors.append("description must be a string")

    if "priority" in data and data["priority"] not in VALID_PRIORITIES:
        errors.append(f"priority must be one of {', '.join(VALID_PRIORITIES)}")

    if "done" in data and not isinstance(data["done"], bool):
        errors.append("done must be a boolean")

    return errors
