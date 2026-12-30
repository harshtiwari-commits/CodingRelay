from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.core import security
from app.core.responses import fail
from app.schemas import LoginRequest

router = APIRouter()


@router.post("/auth/login")
async def login(body: LoginRequest):
    if not await security.login_limiter.allow():
        return JSONResponse(
            status_code=429, content={"message": "Too many requests", "status": "false"}
        )
    token = security.login(body.password)
    if token is None:
        return fail(401, "Incorrect password")
    return {"token": token, "status": "true"}
