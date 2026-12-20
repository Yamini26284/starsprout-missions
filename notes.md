# Project Notes: StarSprout Mission Generator

My running log of decisions, trade-offs, and the major things that went wrong. Format: **what happened, what I decided, why.**

---

## Part 1: Decisions

### 1. How I approached the project
- **What happened:** I had no backend experience and needed to understand the project, not just finish it.
- **Decision:** Work in this order: understand the problem (inputs/outputs), plan how to stand out, pick the stack, then build in phases.
- **Why:** The goal is to explain the project in an interview, including why I rejected other options.

### 2. Language: Python
- **Decision:** Python.
- **Why:** It's my preferred language.

### 3. Framework: FastAPI (not Flask)
- **What happened:** Flask was the first suggestion, because FastAPI returns 422 for bad input and the spec demands 400.
- **Decision:** Use FastAPI and handle the 400 myself.
- **Why:** I already know FastAPI, and learning Flask too would be a bad trade with a follow-up interview coming. The 422 problem is solvable with a custom validator.
- **Rejected:** Flask (extra learning), Django (too heavy for 3 endpoints).

### 4. Mission text: templates, not an LLM
- **What happened:** Considered generating whole missions with an LLM.
- **Decision:** The core mission text comes from templates (random place + objective + twist in a fixed sentence).
- **Why:**
  - The spec checks for exact phrases like "scan the anomaly" and "level 3 challenges". An LLM might reword them.
  - Templates are free, fast, and give the same result for the same seed, so they're easy to test.
  - An LLM needs a key and can fail, which would break a Must requirement.

### 5. Layered structure
- **Decision:** One file per job: `validation.py`, `generator.py`, `store.py`, `llm.py`, and a thin `main.py` that connects them.
- **Why:** Logic doesn't depend on FastAPI, so it's testable without a server and easy to explain.

### 6. Generator design
- **Decision:** Keep data (places, objectives, twists) in one dictionary, separate from the function logic.
- **Why:** Adding a new mission type means adding data, not changing code. The same dictionary is the single source of truth for valid types (validation and `/mission-types` both use it).
- **Decision:** The generator takes `rng` (random generator) and `recent` (recent missions) as arguments instead of using global state.
- **Why:** Tests can pass a seeded `rng` to get repeatable results, and the generator always gives the same output for the same inputs.
- **Decision:** For "unique", re-roll up to 10 times if the sentence matches a recent one.
- **Why:** Simple, and the cap stops it looping forever. Honest limit: unique among recent missions, not globally.

### 7. Validation design
- **Decision:** A plain function that returns either `(mission_type, difficulty)` or an error string. No web code inside it.
- **Why:** Easy to test without HTTP.
- **Decision:** Check in order: is the body a JSON object, are fields present, are values valid.
- **Why:** This produces the two different 400 messages the spec wants ("both fields required" vs "invalid value").
- **Decision:** Clean the mission type (`" Rescue "` becomes `rescue`).
- **Why:** Friendlier to users, and downstream code never has to clean it again.
- **Decision:** Explicitly reject booleans, floats, and strings for difficulty.
- **Why:** In Python `True` counts as the integer 1, so `{"difficulty": true}` would silently pass as level 1.
- **Trade-off:** It stops at the first error found instead of listing all errors. Simpler, and acceptable for this size.

### 8. Storage: `deque(maxlen=5)` with a lock
- **Decision:** In-memory deque limited to 5 items, plus a lock.
- **Why:** The oldest item drops off automatically, so memory is bounded. The lock keeps it safe if two requests arrive together.
- **Rejected:** Plain list (needs manual slicing), SQLite (the spec says in-memory; kept as a next step).

### 9. API response shape
- **Decision:** `POST /generate-mission` returns an object (`id`, `mission_type`, `difficulty`, `description`, `briefing`). `GET /last-missions` returns plain description strings.
- **Why:** The richer POST response is more useful, and the spec says `/last-missions` should return descriptions.
- **Extra:** Added `GET /mission-types` so a UI can discover valid options.

### 10. Reading the raw request body
- **What happened:** If I declared a typed model on the route, FastAPI would reject bad input with its own 422 before my validator ran.
- **Decision:** Read the raw JSON myself, then run my validator. Invalid JSON is caught with try/except and also returns 400.
- **Why:** Every failure now goes through my validator and comes out as a 400 with my messages, and the app can't crash on a bad body.
- **Side effect:** `/docs` lost the request-body form. Fixed later with `openapi_extra`, which declares the schema by hand.

### 11. Gemini layer (optional)
- **Decision:** Gemini writes a separate `briefing` field. The template `description` is untouched.
- **Why:** Required phrases always come from templates, so a Gemini problem can't break a graded requirement. Also gives the project a real AI component for my AI engineer goal.
- **Decision:** Any failure (no key, network, quota) returns `None`, so `briefing` is `null` and the API still returns 200.
- **Why:** Graceful degradation: the user never sees a 500 because of the LLM.
- **Decision:** Use Gemini's free tier, key stored in `.env` (not in code).
- **Decision:** The Gemini import sits inside the try block.
- **Why:** The app still starts even if the package is missing.
- **Decision:** Tests replace the Gemini function with a fake (monkeypatch).
- **Why:** Tests need no key or internet and give the same result every time.
- **Known gap:** No timeout on the Gemini call, so a slow response slows the request. First thing I'd fix.

---

## Part 2: Major errors

### Error 1: `test_api.py` failed to import `main`
- **What happened:** `pytest` stopped with `ImportError: cannot import name 'main' from 'app'`.
- **First diagnosis (wrong):** I thought I was running pytest from the wrong folder (`tests/`). I moved to the project root, added `pytest.ini` with `pythonpath = .`, and the exact same error came back.
- **Real cause:** I had deleted `app/main.py` while reorganizing files, and `test_api.py` imports it.
- **Fix:** Recreated `main.py`. All 48 tests passed.
- **Lessons:**
  - Read the error literally. "cannot import name 'main'" meant `main` was missing, not that the path was wrong.
  - Check that the file exists (`dir app`) before guessing at path or config problems.
  - `pytest.ini` was still worth keeping, since it makes tests run from any folder.

### Error 2: Wrong status code by default (422 instead of 400)
- **What happened:** This was a design problem I caught before building. FastAPI's built-in validation returns 422 for bad input, but the spec requires 400 with clear messages.
- **Fix:** Read the raw body and use my own validator (see Decision 10).
- **Trade-off I accepted:** The `/docs` page lost its request form, then got it back with `openapi_extra`.
