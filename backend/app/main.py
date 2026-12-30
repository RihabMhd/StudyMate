from fastapi import FastAPI

from app.modules.auth.router import router as auth_router
from app.modules.matieres.router import router as matieres_router


app = FastAPI(title="StudyMate AI")
app.include_router(auth_router)
app.include_router(matieres_router)

@app.get("/health")
def health():
    return {"status": "ok"}