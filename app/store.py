from collections import deque
from itertools import count
from threading import Lock


class MissionStore:
    def __init__(self, max_items: int = 5):
        self._missions = deque(maxlen=max_items)
        self._ids = count(1)
        self._lock = Lock()

    def add(self, mission_type: str, difficulty: int, description: str) -> dict:
        with self._lock:
            mission = {
                "id": next(self._ids),
                "mission_type": mission_type,
                "difficulty": difficulty,
                "description": description,
            }
            self._missions.append(mission)
            return mission

    def last(self) -> list[dict]:
        with self._lock:
            return list(self._missions)

    def descriptions(self) -> list[str]:
        return [m["description"] for m in self.last()]