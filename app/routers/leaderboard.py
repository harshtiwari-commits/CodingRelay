import math
import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Path
from fastapi.responses import JSONResponse

from app.core.database import get_session
from app.core.responses import bad_request, fail_err, ok
from app.core.security import require_admin
from app.schemas import PointsChange, TimerAdjust, TimerOut, TimerStart
from app.services import teams as team_service
from app.services import timer as timer_service

router = APIRouter(prefix="/leaderboard")


def go_duration_string(total_seconds: int) -> str:
    h, rem = divmod(total_seconds, 3600)
    m, s = divmod(rem, 60)
    out = ""
    if h:
        out += f"{h}h"
    if m:
        out += f"{m}m"
    return out + f"{s}s"


@router.get("/getTimer", response_model=TimerOut)
async def get_timer(session=Depends(get_session)):
    row = await timer_service.get_timer_row(session)
    if row is None:
        return JSONResponse(
            status_code=400,
            content={"error": "Timer has not been started yet", "status": "false"},
        )
    return timer_service.timer_payload(row)


@router.post("/startTimer", dependencies=[Depends(require_admin)])
async def start_timer(body: TimerStart, session=Depends(get_session)):
    if not math.isfinite(body.timer):
        return bad_request("Invalid input", "timer must be a number of hours")
    duration = int(math.floor(body.timer * 3600 + 0.5))
    if body.timer > 24 or duration <= 0:
        return bad_request("Invalid input", "timer must be more than 0 and at most 24 hours")
    try:
        await timer_service.start_timer(session, duration)
    except Exception as e:
        return fail_err("Failed to start timer", e)
    return ok("Successfully started timer", go_duration_string(duration))


@router.put("/adjustTimer", dependencies=[Depends(require_admin)])
async def adjust_timer(body: TimerAdjust, session=Depends(get_session)):
    if body.minutes == 0 or body.minutes < -1440 or body.minutes > 1440:
        return bad_request(
            "Invalid input", "minutes must be between -1440 and 1440, and not 0"
        )
    try:
        await timer_service.adjust_timer(session, body.minutes * 60)
    except Exception as e:
        return fail_err("Failed to adjust timer", e)
    return ok("Successfully adjusted timer", str(body.minutes))


@router.delete("/resetTimer", dependencies=[Depends(require_admin)])
async def reset_timer(session=Depends(get_session)):
    try:
        await timer_service.reset_timer(session)
    except Exception as e:
        return fail_err("Failed to reset timer", e)
    return ok("Successfully reset timer")


@router.post("/addPoints/{team_id}", dependencies=[Depends(require_admin)])
async def add_points(
    team_id: uuid.UUID, body: PointsChange, session=Depends(get_session)
):
    if body.points is None:
        return bad_request("Incorrect input format", "points is required")
    if body.points < 0:
        return bad_request("Incorrect input format", "points must be a non-negative integer")
    try:
        await team_service.add_points(session, team_id, body.points)
    except Exception as e:
        return fail_err("Failed to add points", e)
    return ok("Successfully added points", "Successfully added points")


@router.put("/modifyPoints/{team_id}", dependencies=[Depends(require_admin)])
async def modify_points(
    team_id: uuid.UUID, body: PointsChange, session=Depends(get_session)
):
    if body.points is None:
        return bad_request("Incorrect input format", "points is required")
    if body.points < 0:
        return bad_request("Incorrect input format", "points must be a non-negative integer")
    try:
        await team_service.set_points(session, team_id, body.points)
    except Exception as e:
        return fail_err("Failed to modify points", e)
    return ok("Successfully modified points", "Successfully modified points")
