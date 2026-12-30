import logging

from fastapi.responses import JSONResponse

from app.core.errors import DuplicateTeam, NoFields, NotEmpty, NotFound

logger = logging.getLogger("pythonBE")


def ok(message: str, data: str = "") -> JSONResponse:
    return JSONResponse({"message": message, "data": data, "status": "true"})


def fail(code: int, message: str, detail: str = "") -> JSONResponse:
    return JSONResponse(
        status_code=code, content={"message": message, "data": detail, "status": "false"}
    )


def bad_request(message: str, detail: str = "") -> JSONResponse:
    return fail(400, message, detail)


def fail_err(message: str, err: Exception) -> JSONResponse:
    if isinstance(err, NotFound):
        return fail(404, message, str(err))
    if isinstance(err, (DuplicateTeam, NotEmpty)):
        return fail(409, message, str(err))
    if isinstance(err, NoFields):
        return bad_request(message, str(err))
    logger.exception("%s: %s", message, err)
    return fail(500, message, "internal error")
