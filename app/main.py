from fastapi import FastAPI, HTTPException, Request
from app.llm import generate_briefing

from app.generator import MISSION_TYPES, generate_mission
from app.store import MissionStore
from app.validation import validate_request

app = FastAPI(title="StarSprout Mission Generator")
store = MissionStore()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/mission-types")
def mission_types():
    return {"mission_types": list(MISSION_TYPES), "difficulty_range": [1, 4]}


@app.post(
    "/generate-mission",
    openapi_extra={
        "requestBody": {
            "required": True,
            "content": {
                "application/json": {
                    "schema": {
                        "type": "object",
                        "properties": {
                            "mission_type": {"type": "string", "example": "rescue"},
                            "difficulty": {"type": "integer", "example": 2},
                        },
                    }
                }
            },
        }
    },
)

async def create_mission(request: Request):
    try:
        body = await request.json()
    except ValueError:
        raise HTTPException(status_code=400, detail="Request body must be valid JSON.")

    result = validate_request(body)
    if isinstance(result, str):
        raise HTTPException(status_code=400, detail=result)

    mission_type, difficulty = result
    description = generate_mission(
        mission_type, difficulty, recent=store.descriptions()
    )
    mission = store.add(mission_type, difficulty, description)
    mission["briefing"] = generate_briefing(mission_type, difficulty, description)
    return mission


@app.get("/last-missions")
def last_missions():
    return store.descriptions()