from app.generator import MISSION_TYPES

MIN_DIFFICULTY = 1
MAX_DIFFICULTY = 4


def validate_request(body) -> tuple[str, int] | str:
    """Return (mission_type, difficulty) if valid, otherwise an error message string."""
    if not isinstance(body, dict):
        return "Request body must be a JSON object."

    mission_type = body.get("mission_type")
    difficulty = body.get("difficulty")

    if _is_blank(mission_type) or _is_blank(difficulty):
        return "Both mission_type and difficulty are required."

    if not isinstance(mission_type, str):
        return "mission_type must be a string."
    mission_type = mission_type.strip().lower()
    if mission_type not in MISSION_TYPES:
        valid = ", ".join(MISSION_TYPES)
        return f"Invalid mission_type. Must be one of: {valid}."

    if isinstance(difficulty, bool) or not isinstance(difficulty, int):
        return "difficulty must be an integer between 1 and 4."
    if not MIN_DIFFICULTY <= difficulty <= MAX_DIFFICULTY:
        return "Invalid difficulty. Must be between 1 and 4."

    return mission_type, difficulty


def _is_blank(value) -> bool:
    return value is None or (isinstance(value, str) and value.strip() == "")