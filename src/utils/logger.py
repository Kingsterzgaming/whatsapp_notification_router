"""Logging utilities for standard application logging."""

import logging
import sys
from pathlib import Path
from typing import Optional

from src.common.constants import AppConstant


def setup_logger(
    name: str = "WhatsAppRouter",
    log_level: str = "INFO",
    log_dir: Optional[Path] = None,
    log_to_console: bool = True,
    log_to_file: bool = True,
) -> logging.Logger:
    """Set up and configure a standard logger."""
    logger = logging.getLogger(name)
    level = getattr(logging, log_level.upper(), logging.INFO)
    logger.setLevel(level)

    # Avoid adding duplicate handlers if logger is already configured
    if logger.handlers:
        return logger

    formatter = logging.Formatter(AppConstant.LOG_FORMAT, AppConstant.DATE_FORMAT)

    if log_to_console:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        console_handler.setLevel(level)
        logger.addHandler(console_handler)

    if log_to_file and log_dir:
        try:
            log_dir.mkdir(parents=True, exist_ok=True)
            log_file = log_dir / "app.log"
            file_handler = logging.FileHandler(log_file, encoding="utf-8")
            file_handler.setFormatter(formatter)
            file_handler.setLevel(level)
            logger.addHandler(file_handler)
        except Exception as e:
            sys.stderr.write(f"Warning: Could not set up file log handler: {str(e)}\n")

    return logger


def get_logger(name: str = "WhatsAppRouter") -> logging.Logger:
    """Retrieve an existing logger or return a default configured logger."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        return setup_logger(name)
    return logger
