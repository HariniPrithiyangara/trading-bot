"""
logging_config.py
-----------------
Configures a production-grade logger for the Binance Trading Bot.

Features:
- RotatingFileHandler: max 5 MB per file, 3 backups kept automatically
- Logs written to logs/bot_activity.log
- Clean, consistent format: YYYY-MM-DD HH:MM:SS LEVEL message
- Singleton guard: no duplicate handlers on re-import
"""

import logging
import os
from logging.handlers import RotatingFileHandler

_LOG_DIR = "logs"
_LOG_FILE = os.path.join(_LOG_DIR, "bot_activity.log")
_LOG_FORMAT = "%(asctime)s %(levelname)-8s %(message)s"
_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
_MAX_BYTES = 5 * 1024 * 1024   # 5 MB
_BACKUP_COUNT = 3
_LOGGER_NAME = "TradingBot"


def _build_logger() -> logging.Logger:
    """Create and configure the logger exactly once."""
    logger = logging.getLogger(_LOGGER_NAME)

    # Prevent duplicate handlers if this module is imported multiple times
    if logger.handlers:
        return logger

    logger.setLevel(logging.DEBUG)

    os.makedirs(_LOG_DIR, exist_ok=True)

    handler = RotatingFileHandler(
        _LOG_FILE,
        maxBytes=_MAX_BYTES,
        backupCount=_BACKUP_COUNT,
        encoding="utf-8",
    )
    handler.setLevel(logging.DEBUG)
    handler.setFormatter(logging.Formatter(_LOG_FORMAT, datefmt=_DATE_FORMAT))

    logger.addHandler(handler)
    return logger


# Single shared instance — import this directly in other modules
logger = _build_logger()
