import uuid

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from app.core.database import get_session
from app.core.errors import NoFields
from app.core.responses import bad_request, fail_err, ok
from app.core.security import require_admin
from app.schemas import TeamCreate, TeamOut, TeamUpdate
from app.services import teams as team_service

router = APIRouter(prefix="/teams", dependencies=[Depends(require_admin)])


@router.post("/createTeam")
async def create_team(body: TeamCreate, session=Depends(get_session)):
    problem = team_service.check_team(body.team_name, body.score, body.time_remaining)
    if problem:
        return bad_request("Failed to create team", problem)
    try:
        await team_service.create_team(
            session, body.team_name.strip(), body.team_members, body.score, body.time_remaining
        )
    except Exception as e:
        return fail_err("Failed to create team", e)
    return ok("Successfully created team", body.team_name.strip())


@router.get("/getAllTeams", response_model=list[TeamOut], response_model_exclude_none=True)
async def get_all_teams(session=Depends(get_session)):
    return await team_service.all_teams(session)


@router.put("/updateTeam")
async def update_team(body: TeamUpdate, session=Depends(get_session)):
    fields = {}
    if body.team_name is not None:
        fields["team_name"] = body.team_name.strip()
    if body.team_members is not None:
        fields["team_members"] = body.team_members
    if body.score is not None:
        fields["score"] = body.score
    if body.time_remaining is not None:
        fields["time_remaining"] = body.time_remaining
    problem = team_service.check_team(
        fields.get("team_name"), fields.get("score"), fields.get("time_remaining")
    )
    if problem:
        return bad_request("Failed to update team", problem)
    if not fields:
        return fail_err("Failed to update team", NoFields("no fields provided for update"))
    try:
        await team_service.update_team(session, body.team_id, fields)
    except Exception as e:
        return fail_err("Failed to update team", e)
    return ok("Successfully updated team", str(body.team_id))


@router.delete("/deleteTeam/{team_id}")
async def delete_team(team_id: uuid.UUID, session=Depends(get_session)):
    try:
        await team_service.delete_team(session, team_id)
    except Exception as e:
        return fail_err("Failed to delete team", e)
    return ok("Successfully deleted team", str(team_id))
