import logging
import os
from logging.handlers import RotatingFileHandler


def setup_logging(level: str = "INFO") -> None:
    os.makedirs("storage/logs", exist_ok=True)
    log_level = getattr(logging, level.upper(), logging.INFO)
    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s")

    console = logging.StreamHandler()
    console.setFormatter(formatter)
    file_handler = RotatingFileHandler("storage/logs/bot.log", maxBytes=5_000_000, backupCount=5, encoding="utf-8")
    file_handler.setFormatter(formatter)

    logging.basicConfig(level=log_level, handlers=[console, file_handler])
