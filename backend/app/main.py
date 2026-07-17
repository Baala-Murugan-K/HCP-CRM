from dotenv import load_dotenv
load_dotenv()  # MUST run before importing anything that reads env vars (e.g. the agent/LLM)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db.database import Base, engine
from app.models import models  # noqa: F401 ensures models are registered
from app.routes import chat, interactions

Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI-First CRM - HCP Module API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat.router)
app.include_router(interactions.router)


@app.get("/")
def root():
    return {"status": "ok", "service": "HCP CRM API"}