# StarSprout Mission Generator

A small REST API that generates unique space-expedition mission briefs for a fictional game company, StarSprout. A mission designer sends a **mission type** and a **difficulty (1-4)** and receives a generated mission description. The service validates every input, remembers the last 5 missions, and can optionally ask Google Gemini to add an atmospheric briefing line.

Built with **Python, FastAPI, and pytest**.

---

## Features

- `POST /generate-mission`: generate a mission from a type and a difficulty.
- `GET /last-missions`: return the last 5 generated mission descriptions.
- `GET /mission-types`: list the valid mission types and the difficulty range.
- `GET /health`: simple health check.
- Strict input validation with clear 400 error messages (including edge cases such as empty fields, booleans, floats, and invalid JSON).
- Optional Gemini-written `briefing` field that falls back safely when no key is set or the call fails.
- 50 automated tests.

---

## Project structure

```
starsprout-missions/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI routes (thin: parse, validate, generate, store)
│   ├── generator.py     # Template-based mission generation (no web code)
│   ├── validation.py    # Input validation (no web code)
│   ├── store.py         # In-memory store of the last 5 missions
│   └── llm.py           # Optional Gemini briefing with graceful fallback
├── tests/
│   ├── test_generator.py
│   ├── test_validation.py
│   └── test_api.py
├── notes.md             # Decision log (mistakes and trade-offs)
├── pytest.ini
├── requirements.txt
└── README.md
```

---

## Setup and run

These commands are for Windows PowerShell. On Mac/Linux, activate the environment with `source venv/bin/activate` instead.

**1. Clone and enter the project**

```powershell
git clone https://github.com/Yamini26284/starsprout-missions.git
cd starsprout-missions
```

**2. Create and activate a virtual environment**

```powershell
python -m venv venv
venv\Scripts\activate
```

**3. Install dependencies**

```powershell
pip install -r requirements.txt
```

**4. Start the server** (run from the project root)

```powershell
uvicorn app.main:app --reload
```

The API is now at `http://127.0.0.1:8000`. Interactive docs, where you can try every endpoint in the browser, are at `http://127.0.0.1:8000/docs`.

### Optional: enable the Gemini briefing

The app works fully without this. To enable the AI briefing:

1. Create a free API key in Google AI Studio.
2. Create a file named `.env` in the project root containing:
   ```
   GEMINI_API_KEY=your_key_here
   ```
3. Restart the server.

`.env` is listed in `.gitignore`, so the key is never committed. Without a key, `briefing` is simply `null`.

---

## API reference

### `POST /generate-mission`

Generate a mission.

**Request body (JSON)**

| Field          | Type    | Rules                                                                                                                          |
| -------------- | ------- | ------------------------------------------------------------------------------------------------------------------------------ |
| `mission_type` | string  | One of `exploration`, `rescue`, `salvage`, `defense`. Case and surrounding spaces are ignored (`" Rescue "` becomes `rescue`). |
| `difficulty`   | integer | 1 to 4. Booleans, floats, and strings are rejected.                                                                            |

**Example request**

```bash
curl -X POST http://127.0.0.1:8000/generate-mission \
  -H "Content-Type: application/json" \
  -d '{"mission_type": "rescue", "difficulty": 2}'
```

**Example response (200)**

```json
{
  "id": 1,
  "mission_type": "rescue",
  "difficulty": 2,
  "description": "Travel to the dormant relay at Titan Gate, recover the lost survey team, and survive level 2 challenges including a collapsing hull.",
  "briefing": "Navigate Saturn's volatile rings to Titan Gate; patch the fractured bulkhead and extract the survey team before the relay's pressure seals fail completely."
}
```

`briefing` is `null` when no Gemini key is configured or the Gemini call fails. The `description` always comes from the built-in templates.

**Example: exploration, difficulty 3**

```bash
curl -X POST http://127.0.0.1:8000/generate-mission \
  -H "Content-Type: application/json" \
  -d '{"mission_type": "exploration", "difficulty": 3}'
```

The description always contains `scan the anomaly` and `level 3 challenges`.

### Error responses (400)

All invalid input returns HTTP 400 with a `detail` message.

| Input                                                                  | Message                                                                        |
| ---------------------------------------------------------------------- | ------------------------------------------------------------------------------ |
| `{"mission_type": "", "difficulty": ""}` (or either field missing)     | `Both mission_type and difficulty are required.`                               |
| `{"mission_type": "unknown", "difficulty": 5}`                         | `Invalid mission_type. Must be one of: exploration, rescue, salvage, defense.` |
| `{"mission_type": "rescue", "difficulty": 5}`                          | `Invalid difficulty. Must be between 1 and 4.`                                 |
| `{"mission_type": "rescue", "difficulty": "3"}` (also `2.5` or `true`) | `difficulty must be an integer between 1 and 4.`                               |
| Body is not a JSON object (for example `[]`)                           | `Request body must be a JSON object.`                                          |
| Body is not valid JSON                                                 | `Request body must be valid JSON.`                                             |

Example:

```json
{ "detail": "Both mission_type and difficulty are required." }
```

Validation reports the first problem it finds.

### `GET /last-missions`

Returns the descriptions of the last 5 generated missions, oldest first. Returns `[]` if none have been generated yet.

```bash
curl http://127.0.0.1:8000/last-missions
```

```json
[
  "Travel to the Veil Nebula, scan the anomaly, and survive level 3 challenges including a solar storm.",
  "Travel to the Lyra asteroid belt, rescue the stranded crew, and survive level 2 challenges including a collapsing hull."
]
```

### `GET /mission-types`

```bash
curl http://127.0.0.1:8000/mission-types
```

```json
{
  "mission_types": ["exploration", "rescue", "salvage", "defense"],
  "difficulty_range": [1, 4]
}
```

### `GET /health`

Returns `{"status": "ok"}`.

---

## Running the tests

From the project root, with the virtual environment active:

```powershell
pytest -v
```

The suite has 50 tests:

- **Generator:** required phrases appear for all 16 type/difficulty combinations, seeded randomness is reproducible, and the re-roll avoids recent duplicates.
- **Validation:** empty, missing, invalid, boolean, float, string, and non-object inputs.
- **API:** success responses, both kinds of 400, invalid JSON, the last-5 limit, and the mission-types endpoint.
- **Gemini layer:** the LLM is mocked, so tests need no API key, no network, and stay deterministic.

---

## Key decisions

| Decision                                                       | Reason                                                                                                                                                                                                        |
| -------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Layered design** (validation, generator, store, thin routes) | Each file has one job. The business logic has no FastAPI code, so it is testable without a server.                                                                                                            |
| **FastAPI with a custom 400 handler**                          | FastAPI's built-in validation returns 422, but the requirements call for 400. The route reads the raw JSON body and passes it through a hand-written validator, which gives full control over error messages. |
| **Raw request body, plus `openapi_extra`**                     | Reading the raw body removes the request schema from `/docs`. Declaring the schema through `openapi_extra` restores the "Try it out" form.                                                                    |
| **Templates for the core, not an LLM**                         | Required phrases (`scan the anomaly`, `level N challenges`) must always appear. Templates are deterministic, free, and fast.                                                                                  |
| **Gemini as an additive layer**                                | The LLM writes a separate `briefing` field. Any failure returns `null`, so it can never break a required behavior.                                                                                            |
| **`rng` and `recent` passed into the generator**               | No hidden global state: tests can seed the randomness, and uniqueness is checked against history supplied by the caller.                                                                                      |
| **`deque(maxlen=5)` with a lock**                              | The oldest mission drops automatically, so memory is bounded, and the lock keeps the store safe under concurrent requests.                                                                                    |
| **Booleans rejected for `difficulty`**                         | In Python `True` is an `int`, so `true` would otherwise pass as level 1.                                                                                                                                      |

A log of mistakes and trade-offs made along the way is in [`notes.md`](notes.md).

### Known limitations

- "Unique" means unique among the last 5 missions, not globally. The generator re-rolls up to 10 times against recent history.
- Missions are stored in memory only and are lost when the server restarts.
- The Gemini call has no explicit timeout, so a slow response delays the request.
- Validation returns only the first error found.

---

## AI usage

**Tools used**

- **Claude (Anthropic):** design guidance and code drafting, in a step-by-step conversation where I set the goals and made the final decisions.
- **Google Gemini (`gemini-2.5-flash`):** runtime only, to generate the optional `briefing` field. It is not used to generate the required mission descriptions.

**What AI touched**

- Proposed the layered architecture and drafted the generator, validation, store, routes, Gemini integration, and tests.

**My decisions**

- Chose FastAPI over the suggested Flask because I am familiar with it, and had the 400-vs-422 conflict resolved with a custom validator.
- Chose to add an LLM layer using Gemini's free tier, kept optional so it can't break the core.
- Directed the build phase by phase and chose to study each component before submitting.

**What I verified or changed**

- Ran the full test suite after each phase (final result: 50 passed).
- Manually tested success and error cases in the `/docs` page, including the unknown type, empty fields, and last-5 behavior.
- Ran the real Gemini call and confirmed the fallback behavior.
- Found and fixed my own mistakes (deleted `main.py`, mismatched `.gitignore`, duplicated function header).
- Studied each component so I can explain how and why it works.

---

## Possible next steps

- Persist missions in SQLite instead of memory.
- Add a timeout and rate limiting to the Gemini call.
- Accept an optional `seed` field so a designer can reproduce a mission.
- Return all validation errors at once instead of the first only.
- Add more mission types and template pieces.
