import posixpath
from pathlib import Path

from fastapi import APIRouter, Request
from fastapi.responses import FileResponse, JSONResponse

router = APIRouter()

STATIC_DIR = (Path(__file__).resolve().parent.parent / "static").resolve()


async def serve(request: Request, path: str):
    name = "index.txt" if request.url.path == "/admin.txt" else _clean(path)
    for candidate in (name, name + ".html"):
        f = (STATIC_DIR / candidate).resolve()
        try:
            f.relative_to(STATIC_DIR)
        except ValueError:
            continue
        if f.is_file():
            cache = (
                "public, max-age=31536000, immutable"
                if candidate.startswith("_next/static/")
                else "no-cache"
            )
            return FileResponse(f, headers={"Cache-Control": cache})
    not_found = STATIC_DIR / "404.html"
    if not_found.is_file():
        return FileResponse(not_found, status_code=404, headers={"Cache-Control": "no-cache"})
    return JSONResponse(status_code=404, content={"message": "not found", "status": "false"})


def _clean(path: str) -> str:
    name = posixpath.normpath("/" + path).lstrip("/")
    if name in ("", "."):
        name = "index.html"
    return name


@router.api_route("/admin", methods=["GET", "HEAD"], include_in_schema=False)
@router.api_route("/admin.txt", methods=["GET", "HEAD"], include_in_schema=False)
@router.api_route("/admin/{path:path}", methods=["GET", "HEAD"], include_in_schema=False)
async def admin(request: Request, path: str = ""):
    return await serve(request, path)
