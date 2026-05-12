# app/main.py
from dotenv import load_dotenv
load_dotenv()
from fastapi import FastAPI
from app.database import engine, Base
from app.routers import auth,profile, users, events 
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup - create all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    # Shutdown (optional cleanup here)

app = FastAPI(
    title="Event App API",
    version="1.0.0",
    lifespan=lifespan
)

# Include all routers
app.include_router(auth.router)
app.include_router(profile.router)
app.include_router(users.router)
app.include_router(events.router)

@app.get("/")
async def root():
    return {"message": "Event App API Running 🎉"}