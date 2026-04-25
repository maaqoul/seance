from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession

from core.auth import get_current_user
from core.database import get_db
from models.match import Match, Message
from models.user import User

router = APIRouter()


class MessageCreate(BaseModel):
    body: str


class MessageOut(BaseModel):
    id: str
    match_id: str
    sender_id: str
    body: str

    model_config = {"from_attributes": True}


@router.get("")
async def list_matches(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Match).where(
            or_(Match.user_a_id == current_user.id, Match.user_b_id == current_user.id)
        ).order_by(Match.created_at.desc())
    )
    return result.scalars().all()


@router.get("/{match_id}/messages", response_model=list[MessageOut])
async def get_messages(
    match_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await _assert_participant(db, match_id, current_user.id)
    result = await db.execute(
        select(Message)
        .where(Message.match_id == match_id)
        .order_by(Message.created_at.asc())
    )
    return result.scalars().all()


@router.post("/{match_id}/messages", response_model=MessageOut, status_code=201)
async def send_message(
    match_id: str,
    body: MessageCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await _assert_participant(db, match_id, current_user.id)
    msg = Message(match_id=match_id, sender_id=current_user.id, body=body.body)
    db.add(msg)
    await db.commit()
    await db.refresh(msg)
    return msg


async def _assert_participant(db: AsyncSession, match_id: str, user_id: str):
    result = await db.execute(select(Match).where(Match.id == match_id))
    match = result.scalar_one_or_none()
    if not match:
        raise HTTPException(status_code=404, detail="Match not found")
    if match.user_a_id != user_id and match.user_b_id != user_id:
        raise HTTPException(status_code=403, detail="Not part of this match")
    return match
