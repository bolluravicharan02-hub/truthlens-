from __future__ import annotations

import logging
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi.util import get_remote_address

from app.api.routes import router
from app.config import get_settings
from app.database.session import Base, engine
from app.models import analysis as _models  # noqa: F401  ensure models are registered

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("truthlens")

settings = get_settings()
limiter = Limiter(key_func=get_remote_address, default_limits=[settings.rate_limit])

app = FastAPI(
    title="TruthLens API",
    description="AI-powered verification that helps people understand claims before they share them.",
    version="1.0.0",
)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list + ["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)
    logger.info("TruthLens API ready. Gemini enabled=%s", settings.gemini_enabled)


@app.exception_handler(Exception)
async def unhandled(request: Request, exc: Exception):  # noqa: ARG001
    logger.exception("Unhandled error")
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Something went wrong on our side. Please try again in a moment."
        },
    )


app.include_router(router)

DIST = settings.frontend_dist
ASSETS = DIST / "assets"
SPA_MODE = settings.serve_frontend and DIST.is_dir() and (DIST / "index.html").is_file()

if SPA_MODE and ASSETS.is_dir():
    app.mount("/assets", StaticFiles(directory=ASSETS), name="assets")
    logger.info("Serving frontend from %s", DIST)


@app.get("/")
async def root():
    if SPA_MODE:
        return FileResponse(DIST / "index.html")
    return {
        "name": "TruthLens",
        "docs": "/docs",
        "health": "/api/health",
    }


@app.get("/{full_path:path}")
async def spa_or_file(full_path: str):
    if not SPA_MODE:
        return JSONResponse({"detail": "Not found."}, status_code=404)
    reserved = ("api", "docs", "redoc", "openapi.json")
    first = full_path.split("/", 1)[0]
    if first in reserved:
        return JSONResponse({"detail": "Not found."}, status_code=404)
    candidate = (DIST / full_path).resolve()
    if candidate.is_file() and str(candidate).startswith(str(DIST.resolve())):
        return FileResponse(candidate)
    return FileResponse(DIST / "index.html")


# Allow `uvicorn main:app` from the backend directory
if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host=settings.backend_host, port=settings.backend_port, reload=True)
