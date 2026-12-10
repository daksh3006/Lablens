from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import purge_expired_reports, router
from app.core.config import get_settings
from app.core.logging import logger
from app.db.database import AsyncSessionLocal, init_database

settings = get_settings()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    await init_database()
    async with AsyncSessionLocal() as session:
        purged = await purge_expired_reports(session, settings)
        if purged:
            logger.info("Startup purge removed %s expired report(s)", purged)
    yield


app = FastAPI(
    title="Lablens API",
    description="Calm, privacy-first lab report explainer with deterministic range flagging and guarded hybrid summaries.",
    version="0.1.0",
    lifespan=lifespan,
)

configured_origins = [
    origin.strip().rstrip("/")
    for origin in settings.frontend_origin.split(",")
    if origin.strip()
]

cors_kwargs: dict = {
    "allow_origins": list(
        dict.fromkeys(
            [
                *configured_origins,
                "http://localhost:3000",
                "http://127.0.0.1:3000",
            ]
        )
    ),
    "allow_credentials": False,
    "allow_methods": ["GET", "POST", "DELETE", "OPTIONS"],
    "allow_headers": ["Content-Type", "X-Session-Token"],
}
if settings.environment == "development":
    cors_kwargs["allow_origin_regex"] = (
        r"^https?://(localhost|127\.0\.0\.1|192\.168\.\d+\.\d+|10\.\d+\.\d+\.\d+)(:\d+)?$"
    )

app.add_middleware(CORSMiddleware, **cors_kwargs)


@app.middleware("http")
async def add_security_headers(request: Request, call_next) -> Response:
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Cache-Control"] = "no-store"
    return response


app.include_router(router)
