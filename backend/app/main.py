from fastapi import FastAPI

app = FastAPI(title="StudyMate AI")


@app.get("/health")
def health():
    return {"status": "ok"}