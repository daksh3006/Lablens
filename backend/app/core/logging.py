import logging
import re

_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_PHONE_RE = re.compile(r"(?:\+?\d[\d\s\-()]{7,}\d)")


class PIIRedactingFilter(logging.Filter):
    """Strip common PII patterns from log records before emission."""

    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.msg, str):
            msg = _EMAIL_RE.sub("[REDACTED_EMAIL]", record.msg)
            msg = _PHONE_RE.sub("[REDACTED_PHONE]", msg)
            record.msg = msg
        return True


def configure_logging() -> logging.Logger:
    """Configure structured, PII-safe logging for the backend."""
    logger = logging.getLogger("lablens")
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
        )
        handler.setFormatter(formatter)
        handler.addFilter(PIIRedactingFilter())
        logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    logger.propagate = False
    return logger


logger = configure_logging()
