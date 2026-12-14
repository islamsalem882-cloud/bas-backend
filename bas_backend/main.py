from fastapi import FastAPI

from bas_backend.api.v1.ops import router as ops_router
from bas_backend.errors import register_error_handlers
from bas_backend.logging import RequestContextMiddleware, configure_logging


def create_app() -> FastAPI:
    configure_logging()
    app = FastAPI(title="BAS Backend", version="0.1.0")
    app.add_middleware(RequestContextMiddleware)
    register_error_handlers(app)
    app.include_router(ops_router, prefix="/api/v1")
    return app


app = create_app()