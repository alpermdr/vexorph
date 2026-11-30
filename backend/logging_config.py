import logging
import sys
import os
from datetime import datetime
from pathlib import Path

def setup_logger(name: str = "dpe", level: str = "INFO") -> logging.Logger:
    """Configure structured logging for the application"""

    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))

    if logger.handlers:
        return logger

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.DEBUG)

    console_format = logging.Formatter(
        '%(asctime)s | %(levelname)-8s | %(name)s | %(message)s',
        datefmt='%H:%M:%S'
    )
    console_handler.setFormatter(console_format)
    logger.addHandler(console_handler)

    try:
        base_dir = Path(os.path.dirname(os.path.abspath(__file__)))
        log_dir = base_dir / "logs"
        log_dir.mkdir(parents=True, exist_ok=True)

        error_handler = logging.FileHandler(
            log_dir / f"errors_{datetime.now().strftime('%Y%m%d')}.log"
        )
        error_handler.setLevel(logging.ERROR)

        file_format = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(name)s | %(filename)s:%(lineno)d | %(message)s'
        )
        error_handler.setFormatter(file_format)
        logger.addHandler(error_handler)
    except Exception as e:
        logger.warning(f"⚠️ File logger could not be set up: {e}")

    return logger


logger = setup_logger("dpe")
