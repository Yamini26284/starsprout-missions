from fastapi import FastAPI

app = FastAPI(title="StarSprout Mission Generator")


@app.get("/health")
def health():
    return {"status": "ok"}
