from contextlib import asynccontextmanager

from fastapi import FastAPI

from clipforge.core.logging import setup_logging, get_logger
from clipforge.infrastructure.database.session import engine

from clipforge.api.v1.router import api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()

    logger = get_logger("application")
    logger.info("ClipForge AI starting")

    try:
        # Verify that the database is reachable during startup.
        async with engine.connect():
            logger.info("Database connection established")

        yield

    finally:
        # Release database connections when the application shuts down.
        await engine.dispose()
        logger.info("ClipForge AI shutting down")


app = FastAPI(
    title="ClipForge AI",
    description="Autonomous AI video production system",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(api_router)


@app.get("/")
async def root() -> dict[str, str]:
    logger = get_logger("application")
    logger.info("Root endpoint accessed")
    logger.debug("Returning application status")
    logger.debug(f"Application title: {app.title}, version: {app.version}")

    return {
        "application": app.title,
        "status": "running",
        "version": app.version,
    }


@app.get("/health")
async def health() -> dict[str, str]:
    logger = get_logger("application")
    logger.info("Health check endpoint accessed")
    logger.debug("Returning health status")

    return {
        "status": "healthy",
        "message": "ClipForge AI is operational",
    }
