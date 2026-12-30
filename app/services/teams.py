import uuid

from sqlalchemy import delete, func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import DuplicateTeam, NotFound
from app.models import Team


def check_team(name, score, time_remaining) -> str:
    if name is not None:
        n = name.strip()
        if not 1 <= len(n) <= 50:
            return "team name must be 1 to 50 characters"
    if score is not None and score < 0:
        return "score cannot be negative"
    if time_remaining is not None and time_remaining < 0:
        return "time remaining cannot be negative"
    return ""


async def create_team(
    session: AsyncSession,
    name: str,
    members: list,
    score: int,
    time_remaining: int | None,
) -> None:
    dup = await session.execute(
        select(Team.team_id).where(func.lower(Team.team_name) == name.lower())
    )
    if dup.first() is not None:
        raise DuplicateTeam("team name already exists")
    session.add(
        Team(team_name=name, team_members=list(members), score=score, time_remaining=time_remaining)
    )
    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise DuplicateTeam("team name already exists") from None


async def all_teams(session: AsyncSession) -> list[Team]:
    res = await session.execute(
        select(Team).order_by(
            Team.score.desc(),
            Team.time_remaining.desc().nullslast(),
            func.lower(Team.team_name),
        )
    )
    return list(res.scalars().all())


async def update_team(session: AsyncSession, team_id: uuid.UUID, fields: dict) -> None:
    if "team_name" in fields:
        dup = await session.execute(
            select(Team.team_id).where(
                func.lower(Team.team_name) == fields["team_name"].lower(),
                Team.team_id != team_id,
            )
        )
        if dup.first() is not None:
            raise DuplicateTeam("team name already exists")
    try:
        res = await session.execute(
            update(Team).where(Team.team_id == team_id).values(**fields)
        )
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise DuplicateTeam("team name already exists") from None
    if res.rowcount == 0:
        raise NotFound("not found")


async def delete_team(session: AsyncSession, team_id: uuid.UUID) -> None:
    res = await session.execute(delete(Team).where(Team.team_id == team_id))
    await session.commit()
    if res.rowcount == 0:
        raise NotFound("not found")


async def add_points(session: AsyncSession, team_id: uuid.UUID, points: int) -> None:
    res = await session.execute(
        update(Team).where(Team.team_id == team_id).values(score=Team.score + points)
    )
    await session.commit()
    if res.rowcount == 0:
        raise NotFound("not found")


async def set_points(session: AsyncSession, team_id: uuid.UUID, points: int) -> None:
    res = await session.execute(
        update(Team).where(Team.team_id == team_id).values(score=points)
    )
    await session.commit()
    if res.rowcount == 0:
        raise NotFound("not found")
