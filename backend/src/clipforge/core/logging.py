
import json
import logging
from datetime import datetime, timezone
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Any

from clipforge.core.config import get_settings


# Project-level logs directory
LOG_DIR = Path(__file__).resolve().parents[4] / "data" / "logs"


class JSONFormatter(logging.Formatter):
    """Format log records as structured JSON."""

    RESERVED_FIELDS = set(
        logging.makeLogRecord({}).__dict__.keys()
    ) | {"message", "asctime"}

    def format(self, record: logging.LogRecord) -> str:
        log_entry: dict[str, Any] = {
            "timestamp": datetime.fromtimestamp(
                record.created, tz=timezone.utc
            ).astimezone().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        # Include custom structured context fields.
        for key, value in record.__dict__.items():
            if key not in self.RESERVED_FIELDS and not key.startswith("_"):
                log_entry[key] = value

        # Include exception details when available.
        if record.exc_info:
            log_entry["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_entry, default=str, ensure_ascii=False)


def _create_file_handler(
    filename: str,
    level: int = logging.DEBUG,
) -> RotatingFileHandler:
    """Create a rotating JSONL file handler."""

    handler = RotatingFileHandler(
        LOG_DIR / filename,
        maxBytes=10 * 1024 * 1024,  # 10 MB
        backupCount=5,
        encoding="utf-8",
    )

    handler.setLevel(level)
    handler.setFormatter(JSONFormatter())

    return handler


def setup_logging() -> None:
    """Initialize centralized application logging."""

    settings = get_settings()

    LOG_DIR.mkdir(parents=True, exist_ok=True)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(
        logging.Formatter(
            "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
    )

    application_handler = _create_file_handler("application.jsonl")
    error_handler = _create_file_handler(
        "errors.jsonl",
        level=logging.ERROR,
    )

    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper(), logging.INFO),
        handlers=[
            console_handler,
            application_handler,
            error_handler,
        ],
        force=True,
    )

    logging.getLogger("clipforge").info(
        "Logging initialized",
        extra={
            "component": "logging",
            "event": "logging_initialized",
        },
    )


def get_logger(name: str) -> logging.Logger:
    """Return a named application logger."""

    if name.startswith("clipforge"):
        return logging.getLogger(name)

    return logging.getLogger(f"clipforge.{name}")


def log_event(
    logger: logging.Logger,
    level: int,
    event: str,
    message: str,
    *,
    job_id: str | None = None,
    workflow_id: str | None = None,
    task_id: str | None = None,
    agent: str | None = None,
    **context: Any,
) -> None:
    """Log a structured event with production context."""

    extra: dict[str, Any] = {
        "event": event,
        "component": logger.name,
    }

    identifiers = {
        "job_id": job_id,
        "workflow_id": workflow_id,
        "task_id": task_id,
        "agent": agent,
    }

    extra.update(
        {key: value for key, value in identifiers.items() if value is not None}
    )
    extra.update(context)

    logger.log(level, message, extra=extra)
