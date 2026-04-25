from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from core.config import settings
from core.database import engine, Base
from routes import auth, sightings, feed, entities, matches, media

app = FastAPI(
    title="Séance API",
    description="Ghost sighting social app — backend API",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(sightings.router, prefix="/sightings", tags=["sightings"])
app.include_router(feed.router, prefix="/feed", tags=["feed"])
app.include_router(entities.router, prefix="/entities", tags=["entities"])
app.include_router(matches.router, prefix="/matches", tags=["matches"])
app.include_router(media.router, prefix="/media", tags=["media"])


@app.get("/health")
async def health():
    return {"status": "ok"}
