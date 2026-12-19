import random

import pytest

from app.generator import MISSION_TYPES, generate_mission


def test_exploration_level_3_has_required_phrases():
    result = generate_mission("exploration", 3)
    assert "scan the anomaly" in result
    assert "level 3 challenges" in result


@pytest.mark.parametrize("mission_type", list(MISSION_TYPES))
@pytest.mark.parametrize("difficulty", [1, 2, 3, 4])
def test_every_type_and_level_mentions_its_level(mission_type, difficulty):
    result = generate_mission(mission_type, difficulty)
    assert f"level {difficulty} challenges" in result


def test_same_seed_gives_same_mission():
    a = generate_mission("rescue", 2, rng=random.Random(42))
    b = generate_mission("rescue", 2, rng=random.Random(42))
    assert a == b


def test_rerolls_when_description_was_recent():
    first = generate_mission("rescue", 2, rng=random.Random(7))
    second = generate_mission("rescue", 2, rng=random.Random(7), recent=[first])
    assert second != first