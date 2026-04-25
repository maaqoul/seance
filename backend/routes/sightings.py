from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from geoalchemy2.functions import ST_DWithin, ST_MakePoint, ST_Distance
from geoalchemy2.shape import from_shape
from shapely.geometry import Point

from core.auth import get_current_user
from core.database import get_db
from models.sighting import Sighting
from models.match import Reaction, ReactionType
from models.user import User
from services.entity_service import resolve_entity

router = APIRouter()


class SightingCreate(BaseModel):
    title: str
    description: str
    photo_urls: list[str] = []
    address: str | None = None
    latitude: float
    longitude: float


class ReactionRequest(BaseModel):
    type: ReactionType


class SightingOut(BaseModel):
    id: str
    title: str
    description: str
    photo_urls: list[str]
    address: str | None
    latitude: float
    longitude: float
    credibility: int
    entity_id: str | None
    user_id: str

    model_config = {"from_attributes": True}


@router.get("", response_model=list[SightingOut])
async def list_sightings(
    lat: float = Query(...),
    lng: float = Query(...),
    radius_m: int = Query(5000),
    limit: int = Query(20),
    offset: int = Query(0),
    db: AsyncSession = Depends(get_db),
):
    point = f"SRID=4326;POINT({lng} {lat})"
    result = await db.execute(
        select(Sighting)
        .where(ST_DWithin(Sighting.location, point, radius_m))
        .order_by(ST_Distance(Sighting.location, point))
        .limit(limit)
        .offset(offset)
    )
    sightings = result.scalars().all()
    return [_serialize(s) for s in sightings]


@router.post("", response_model=SightingOut, status_code=status.HTTP_201_CREATED)
async def create_sighting(
    body: SightingCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    location = from_shape(Point(body.longitude, body.latitude), srid=4326)
    sighting = Sighting(
        user_id=current_user.id,
        title=body.title,
        description=body.description,
        photo_urls=body.photo_urls,
        address=body.address,
        location=location,
    )
    db.add(sighting)
    await db.flush()

    entity = await resolve_entity(db, sighting)
    sighting.entity_id = entity.id if entity else None

    await db.commit()
    await db.refresh(sighting)
    return _serialize(sighting)


@router.get("/{sighting_id}", response_model=SightingOut)
async def get_sighting(sighting_id: str, db: AsyncSession = Depends(get_db)):
    sighting = await _get_or_404(db, sighting_id)
    return _serialize(sighting)


@router.delete("/{sighting_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_sighting(
    sighting_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    sighting = await _get_or_404(db, sighting_id)
    if sighting.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not your sighting")
    await db.delete(sighting)
    await db.commit()


@router.post("/{sighting_id}/react", status_code=status.HTTP_201_CREATED)
async def react_to_sighting(
    sighting_id: str,
    body: ReactionRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await _get_or_404(db, sighting_id)

    existing = await db.execute(
        select(Reaction).where(
            Reaction.user_id == current_user.id,
            Reaction.sighting_id == sighting_id,
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Already reacted to this sighting")

    reaction = Reaction(user_id=current_user.id, sighting_id=sighting_id, type=body.type)
    db.add(reaction)
    await db.commit()
    return {"status": "ok"}


async def _get_or_404(db: AsyncSession, sighting_id: str) -> Sighting:
    result = await db.execute(select(Sighting).where(Sighting.id == sighting_id))
    sighting = result.scalar_one_or_none()
    if not sighting:
        raise HTTPException(status_code=404, detail="Sighting not found")
    return sighting


def _serialize(s: Sighting) -> dict:
    from geoalchemy2.shape import to_shape
    point = to_shape(s.location)
    return {
        "id": s.id,
        "title": s.title,
        "description": s.description,
        "photo_urls": s.photo_urls or [],
        "address": s.address,
        "latitude": point.y,
        "longitude": point.x,
        "credibility": s.credibility,
        "entity_id": s.entity_id,
        "user_id": s.user_id,
    }
