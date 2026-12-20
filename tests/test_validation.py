import pytest

from app.validation import validate_request


def test_valid_request_returns_cleaned_values():
    assert validate_request({"mission_type": " Rescue ", "difficulty": 2}) == ("rescue", 2)


@pytest.mark.parametrize("body", [
    {"mission_type": "", "difficulty": ""},
    {},
    {"mission_type": "rescue"},
    {"difficulty": 2},
    {"mission_type": None, "difficulty": None},
    {"mission_type": "   ", "difficulty": 2},
])
def test_missing_or_empty_fields_say_both_required(body):
    result = validate_request(body)
    assert isinstance(result, str)
    assert "required" in result


def test_unknown_type_is_rejected():
    result = validate_request({"mission_type": "unknown", "difficulty": 2})
    assert "Invalid mission_type" in result


@pytest.mark.parametrize("difficulty", [0, 5, -1, 100])
def test_out_of_range_difficulty_is_rejected(difficulty):
    result = validate_request({"mission_type": "rescue", "difficulty": difficulty})
    assert "between 1 and 4" in result


@pytest.mark.parametrize("difficulty", [True, False, "3", 2.5, [2]])
def test_wrong_type_difficulty_is_rejected(difficulty):
    result = validate_request({"mission_type": "rescue", "difficulty": difficulty})
    assert isinstance(result, str)


@pytest.mark.parametrize("body", [None, [], "text", 42])
def test_non_object_body_is_rejected(body):
    assert "JSON object" in validate_request(body)


def test_spec_example_unknown_type_and_difficulty_5():
    result = validate_request({"mission_type": "unknown", "difficulty": 5})
    assert isinstance(result, str)