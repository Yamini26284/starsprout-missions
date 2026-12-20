import os

from dotenv import load_dotenv

load_dotenv()

MODEL = "gemini-2.5-flash"


def generate_briefing(mission_type: str, difficulty: int, description: str) -> str | None:
    """Return a short atmospheric briefing from Gemini, or None on any failure."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return None
    try:
        from google import genai

        client = genai.Client(api_key=api_key)
        prompt = (
            "You are a mission-control officer in a space-exploration game. "
            f"Write ONE atmospheric sentence (max 30 words) briefing this {mission_type} "
            f"mission of difficulty {difficulty}/4. Do not repeat the mission text. "
            f"Mission: {description}"
        )
        response = client.models.generate_content(model=MODEL, contents=prompt)
        text = (response.text or "").strip()
        return text or None
    except Exception:
        return None