from fastapi import FastAPI

app = FastAPI(
    title="ClipForge AI",
    description="Autonomous AI video production system",
    version="0.1.0",
)


@app.get("/")
async def root() -> dict[str, str]:
    return {
        "application": "ClipForge AI",
        "status": "running",
        "version": "0.1.0",
    }


@app.get("/health")
async def health_check() -> dict[str, str]:
    return {"status": "healthy"}