import random

MAX_REROLLS = 10

PLACES = [
    "the ice moon of Kepler-22",
    "the Veil Nebula",
    "the derelict station Orpheus",
    "the rim of the Sable Crater",
    "the Lyra asteroid belt",
    "the dormant relay at Titan Gate",
]

MISSION_TYPES = {
    "exploration": {
        "objectives": ["scan the anomaly"],
        "twists": [
            "a solar storm",
            "failing navigation systems",
            "a silent signal from deep space",
            "unstable gravity fields",
            "a rival survey crew",
        ],
    },
    "rescue": {
        "objectives": [
            "rescue the stranded crew",
            "extract the injured pilot",
            "recover the lost survey team",
        ],
        "twists": [
            "a collapsing hull",
            "dwindling oxygen reserves",
            "a communications blackout",
            "a hostile drone swarm",
            "a narrow evacuation window",
        ],
    },
    "salvage": {
        "objectives": [
            "recover the black-box recorder",
            "retrieve the cargo containers",
            "strip the working reactor core",
        ],
        "twists": [
            "radiation leaks",
            "a pirate ambush",
            "decaying orbit",
            "a rival salvage fleet",
            "sealed bulkheads",
        ],
    },
    "defense": {
        "objectives": [
            "defend the orbital outpost",
            "protect the supply convoy",
            "hold the jump gate",
        ],
        "twists": [
            "waves of raiders",
            "a surprise sabotage attempt",
            "limited ammunition",
            "an overheating shield array",
            "a double-agent on board",
        ],
    },
}


def _build_description(mission_type: str, difficulty: int, rng: random.Random) -> str:
    spec = MISSION_TYPES[mission_type]
    place = rng.choice(PLACES)
    objective = rng.choice(spec["objectives"])
    twist = rng.choice(spec["twists"])
    return (
        f"Travel to {place}, {objective}, "
        f"and survive level {difficulty} challenges including {twist}."
    )


def generate_mission(
    mission_type: str,
    difficulty: int,
    rng: random.Random | None = None,
    recent: tuple[str, ...] | list[str] = (),
) -> str:
    """Return a mission description. Assumes mission_type and difficulty are valid."""
    rng = rng or random.Random()
    description = _build_description(mission_type, difficulty, rng)
    for _ in range(MAX_REROLLS):
        if description not in recent:
            break
        description = _build_description(mission_type, difficulty, rng)
    return description