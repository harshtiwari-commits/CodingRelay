import uuid

from pydantic import BaseModel, ConfigDict


class TeamCreate(BaseModel):
    team_name: str
    team_members: list[str] = []
    score: int = 0
    time_remaining: int | None = None


class TeamUpdate(BaseModel):
    team_id: uuid.UUID
    team_name: str | None = None
    team_members: list[str] | None = None
    score: int | None = None
    time_remaining: int | None = None


class TeamOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    team_id: uuid.UUID
    team_name: str
    team_members: list[str]
    score: int
    time_remaining: int | None = None
