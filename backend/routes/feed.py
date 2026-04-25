from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from geoalchemy2.functions import ST_DWithin, ST_Distance
from geoalchemy2.shape import from_shape
from shapely.geometry import Point

from core.auth import get_current_user
from core.config import settings
from core.database import get_db
from models.sighting import Sighting
from models.match import Reaction, ReactionType, Match
from models.user import User
from services.redis_service import get_redis

router = APIRouter()

SEEN_KEY = "seen:{user_id}"


@router.get("/swipe")
async def swipe_feed(
    lat: float = Query(...),
    lng: float = Query(...),
    radius_m: int = Query(10000),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    redis = await get_redis()
    seen_key = SEEN_KEY.format(user_id=current_user.id)
    seen_ids = await redis.smembers(seen_key)
    seen_ids = {s.decode() for s in seen_ids} if seen_ids else set()

    point = f"SRID=4326;POINT({lng} {lat})"
    result = await db.execute(
        select(Sighting)
        .where(
            ST_DWithin(Sighting.location, point, radius_m),
            Sighting.user_id != current_user.id,
            ~Sighting.id.in_(seen_ids) if seen_ids else True,
        )
        .order_by(ST_Distance(Sighting.location, point))
        .limit(settings.SWIPE_BATCH_SIZE)
    )
    sightings = result.scalars().all()

    from routes.sightings import _serialize
    return [_serialize(s) for s in sightings]


@router.post("/swipe/{sighting_id}/pass", status_code=200)
async def pass_sighting(
    sighting_id: str,
    current_user: User = Depends(get_current_user),
):
    redis = await get_redis()
    seen_key = SEEN_KEY.format(user_id=current_user.id)
    await redis.sadd(seen_key, sighting_id)
    return {"status": "passed"}


@router.post("/swipe/{sighting_id}/felt", status_code=200)
async def felt_sighting(
    sighting_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    redis = await get_redis()
    seen_key = SEEN_KEY.format(user_id=current_user.id)
    await redis.sadd(seen_key, sighting_id)

    reaction = Reaction(
        user_id=current_user.id,
        sighting_id=sighting_id,
        type=ReactionType.felt_this,
    )
    db.add(reaction)
    await db.flush()

    # Check if another user already "felt" this sighting → create a match
    other_reactions = await db.execute(
        select(Reaction).where(
            Reaction.sighting_id == sighting_id,
            Reaction.type == ReactionType.felt_this,
            Reaction.user_id != current_user.id,
        )
    )
    other = other_reactions.scalars().first()

    match_created = False
    if other:
        sighting_result = await db.execute(
            select(Sighting).where(Sighting.id == sighting_id)
        )
        sighting = sighting_result.scalar_one_or_none()
        match = Match(
            user_a_id=current_user.id,
            user_b_id=other.user_id,
            sighting_id=sighting_id,
            entity_id=sighting.entity_id if sighting else None,
        )
        db.add(match)
        match_created = True

    await db.commit()
    return {"status": "felt", "match_created": match_created}
