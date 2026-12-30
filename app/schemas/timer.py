from pydantic import BaseModel


class TimerStart(BaseModel):
    timer: float = 0


class TimerAdjust(BaseModel):
    minutes: int = 0


class PointsChange(BaseModel):
    points: int | None = None


class TimerOut(BaseModel):
    time_left: str
    start_time: str
    end_time: str
    status: str
