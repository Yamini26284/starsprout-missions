Choosing FastAPI over Flask, the 422 vs 400 conflict will try to handle with a custom exception handler.
generator.py : it produces a mission sentence. A plain python function with no fastAPI  in it, so it can be tested on its own.
Templates over LLM for the core: required phrases must always appear, and tests must be deterministic
Generator takes rng and recent as arguments instead of using global state, for testability.
Phase 2: Validation

What we're building: a function that checks the incoming request body and returns either "valid" or a specific error message. It sits between the API and the generator and makes sure the generator only ever sees clean data.

Design decisions
It returns an error string or None: simple, and easy to test without a web server. Alternatives (raising exceptions, returning objects) add concepts for no benefit here.
Order of checks matters: first "is the body even a JSON object?", then "are the fields missing or empty?", then "are the values valid?". That gives the two distinct 400 messages the spec wants.
Normalize the mission type: " Rescue " becomes "rescue". Friendly to users, and the function returns the cleaned value so nothing downstream has to redo it.
Reject booleans and non-integers for difficulty: in Python, True == 1 and isinstance(True, int) is True, so {"difficulty": true} would sneak through as level 1 unless we block it explicitly. A string like "3" and a float like 2.5 are rejected too, with a clear message.
Validation is a pure function, separate from FastAPI, so it's testable without HTTP.
Explicitly reject bool for difficulty because True is an int in Python.
Validation runs before generation, so the generator never sees bad data. I check in order: body shape, required fields, then value validity, which produces distinct messages. I also handled Python-specific traps like booleans passing as integers."
