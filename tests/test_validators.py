import pytest

from app.validators import validate_task_payload


def test_valid_payload():
    assert validate_task_payload({"title": "Write tests", "priority": "high"}) == []


def test_missing_title():
    assert "title is required" in validate_task_payload({})


@pytest.mark.parametrize("title", ["", "   ", 123, None])
def test_invalid_title(title):
    assert validate_task_payload({"title": title})


def test_title_too_long():
    errors = validate_task_payload({"title": "x" * 101})
    assert any("at most" in e for e in errors)


def test_invalid_priority():
    assert validate_task_payload({"title": "a", "priority": "urgent"})


def test_invalid_description_and_done():
    errors = validate_task_payload({"title": "a", "description": 5, "done": "yes"})
    assert len(errors) == 2


def test_partial_allows_missing_title():
    assert validate_task_payload({"done": True}, partial=True) == []


def test_non_dict_body():
    assert validate_task_payload([1, 2]) == ["Request body must be a JSON object"]
