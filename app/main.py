import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse

from app.core import database, security
from app.core.config import BANNER, settings
from app.core.errors import NotAuthenticated
from app.routers import admin, auth, leaderboard, questions, teams

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("pythonBE")


@asynccontextmanager
async def lifespan(app: FastAPI):
    print(BANNER, flush=True)
    if len(settings.admin_password) < 8:
        raise RuntimeError("ADMIN_PASSWORD must be set to at least 8 characters")
    await database.init_db()
    async with database.SessionLocal() as session:
        await security.init_auth(session, settings.admin_password)
    logger.info("listening on port %d (admin portal at /admin)", settings.port)
    yield


app = FastAPI(title="Coding Relay backend", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(NotAuthenticated)
async def not_authenticated(request: Request, exc: NotAuthenticated):
    return JSONResponse(
        status_code=401, content={"message": "Please log in", "status": "false"}
    )


@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError):
    detail = "; ".join(
        f"{'.'.join(str(p) for p in e['loc'])}: {e['msg']}" for e in exc.errors()
    )
    return JSONResponse(
        status_code=400,
        content={"message": "Incorrect input format", "data": detail, "status": "false"},
    )


@app.get("/ping")
async def ping():
    return {"message": "pong"}


@app.get("/", include_in_schema=False)
async def root():
    return RedirectResponse("/admin", status_code=302)


app.include_router(auth.router)
app.include_router(teams.router)
app.include_router(questions.router)
app.include_router(leaderboard.router)
app.include_router(admin.router)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=settings.port)
