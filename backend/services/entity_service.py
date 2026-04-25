"""
Ghost entity clustering service.

When a new sighting is posted, we check whether an existing GhostEntity exists
within ENTITY_CLUSTER_RADIUS_M meters. If so, the sighting is linked to it and
the entity's centroid and count are updated. Otherwise a new entity is created.
"""
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from geoalchemy2.functions import ST_DWithin, ST_Distance, ST_Centroid, ST_Collect
from geoalchemy2.shape import from_shape
from shapely.geometry import Point

from core.config import settings
from models.entity import GhostEntity
from models.sighting import Sighting


async def resolve_entity(db: AsyncSession, sighting: Sighting) -> GhostEntity | None:
    """Find or create a GhostEntity for the given sighting location."""
    result = await db.execute(
        select(GhostEntity)
        .where(ST_DWithin(GhostEntity.location, sighting.location, settings.ENTITY_CLUSTER_RADIUS_M))
        .order_by(ST_Distance(GhostEntity.location, sighting.location))
        .limit(1)
    )
    entity = result.scalar_one_or_none()

    if entity:
        entity.sighting_count += 1
        # Recompute centroid from all sightings linked to this entity
        centroid_result = await db.execute(
            select(func.ST_AsText(ST_Centroid(ST_Collect(Sighting.location))))
            .where(Sighting.entity_id == entity.id)
        )
        new_centroid_wkt = centroid_result.scalar_one_or_none()
        if new_centroid_wkt:
            entity.location = new_centroid_wkt
        return entity

    # No nearby entity — create a new one seeded from this sighting
    entity = GhostEntity(
        name=f"Unknown Entity at {sighting.address or 'Unknown Location'}",
        location=sighting.location,
        sighting_count=1,
        cover_photo_url=sighting.photo_urls[0] if sighting.photo_urls else None,
    )
    db.add(entity)
    await db.flush()
    return entity
