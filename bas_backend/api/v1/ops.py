import socket
from urllib.parse import urlparse

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from bas_backend.settings import Settings

router = APIRouter()


@router.get("/health/")
def health():
    return {"status": "ok"}


@router.get("/ready/")
def ready():
    settings = Settings()
    parsed = urlparse(settings.database_url)
    host = parsed.hostname or "localhost"
    port = parsed.port or 5432
    try:
        with socket.create_connection((host, port), timeout=0.5):
            pass
    except OSError:
        return JSONResponse(
            status_code=503,
            media_type="application/problem+json",
            content={
                "type": "about:blank",
                "title": "Dependency unavailable",
                "status": 503,
                "code": "dependency_unavailable",
            },
        )
    return {"status": "ok"}


@router.get("/version/")
def version():
    return {"version": "0.1.0"}