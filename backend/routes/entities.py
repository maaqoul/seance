from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from geoalchemy2.functions import ST_DWithin, ST_Distance

from core.database import get_db
from models.entity import GhostEntity
from models.sighting import Sighting
from routes.sightings import _serialize as serialize_sighting

router = APIRouter()


class EntityOut(BaseModel):
    id: str
    name: str
    description: str | None
    cover_photo_url: str | None
    sighting_count: int

    model_config = {"from_attributes": True}


@router.get("", response_model=list[EntityOut])
async def list_entities(
    lat: float = Query(...),
    lng: float = Query(...),
    radius_m: int = Query(10000),
    limit: int = Query(20),
    db: AsyncSession = Depends(get_db),
):
    point = f"SRID=4326;POINT({lng} {lat})"
    result = await db.execute(
        select(GhostEntity)
        .where(ST_DWithin(GhostEntity.location, point, radius_m))
        .order_by(ST_Distance(GhostEntity.location, point))
        .limit(limit)
    )
    return result.scalars().all()


@router.get("/{entity_id}", response_model=EntityOut)
async def get_entity(entity_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(GhostEntity).where(GhostEntity.id == entity_id))
    entity = result.scalar_one_or_none()
    if not entity:
        raise HTTPException(status_code=404, detail="Entity not found")
    return entity


@router.get("/{entity_id}/sightings")
async def entity_sightings(
    entity_id: str,
    limit: int = Query(20),
    offset: int = Query(0),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Sighting)
        .where(Sighting.entity_id == entity_id)
        .order_by(Sighting.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    return [serialize_sighting(s) for s in result.scalars().all()]
