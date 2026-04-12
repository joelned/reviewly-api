from fastapi import FastAPI
from app.routers import auth, submissions

app = FastAPI(title="Reviewly API", version="0.1.0")

app.include_router(auth.router)
app.include_router(submissions.router)


@app.get("/")
def root():
    return {"message": "Reviewly is running"}


@app.get("/health")
def health():
    return {"status": "ok"}
