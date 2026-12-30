import math
from datetime import datetime, timedelta, timezone

from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import NotFound
from app.models import EventTimer

VISIBLE_TEST_CASES = 3


def _utc(dt: datetime) -> datetime:
    return dt if dt.tzinfo is not None else dt.replace(tzinfo=timezone.utc)


async def get_timer_row(session: AsyncSession) -> EventTimer | None:
    return await session.get(EventTimer, 1)


async def start_timer(session: AsyncSession, seconds: int) -> None:
    now = datetime.now(timezone.utc)
    row = await session.get(EventTimer, 1)
    if row is None:
        session.add(EventTimer(id=1, start_time=now, duration_seconds=seconds))
    else:
        row.start_time = now
        row.duration_seconds = seconds
    await session.commit()


async def adjust_timer(session: AsyncSession, delta_seconds: int) -> None:
    row = await session.get(EventTimer, 1)
    if row is None:
        raise NotFound("not found")
    now = datetime.now(timezone.utc)
    elapsed = max(0, math.floor((now - _utc(row.start_time)).total_seconds()))
    if delta_seconds > 0:
        new = max(0, delta_seconds + max(row.duration_seconds, elapsed))
    else:
        new = max(0, delta_seconds + row.duration_seconds)
    row.duration_seconds = new
    await session.commit()


async def reset_timer(session: AsyncSession) -> None:
    await session.execute(delete(EventTimer))
    await session.commit()


def timer_payload(row: EventTimer) -> dict:
    now = datetime.now(timezone.utc)
    start = _utc(row.start_time)
    end = start + timedelta(seconds=row.duration_seconds)
    left = max(0, math.ceil((end - now).total_seconds()))
    return {
        "time_left": str(int(left)),
        "start_time": start.astimezone(timezone.utc).isoformat().replace("+00:00", "Z"),
        "end_time": end.astimezone(timezone.utc).isoformat().replace("+00:00", "Z"),
        "status": "true",
    }


async def round_running(session: AsyncSession) -> bool:
    row = await session.get(EventTimer, 1)
    if row is None:
        return False
    end = _utc(row.start_time) + timedelta(seconds=row.duration_seconds)
    return datetime.now(timezone.utc) < end
