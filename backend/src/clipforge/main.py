from contextlib import asynccontextmanager

from fastapi import FastAPI

from clipforge.core.logging import setup_logging, get_logger


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()

    logger = get_logger("application")
    logger.info("ClipForge AI starting")

    yield

    logger.info("ClipForge AI shutting down")


app = FastAPI(
    title="ClipForge AI",
    description="Autonomous AI video production system",
    version="0.1.0",
    lifespan=lifespan,
)