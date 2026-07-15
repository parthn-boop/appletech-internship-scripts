import logging
import os
from logging.handlers import RotatingFileHandler
from config import LOG_LEVEL

# Create logs directory if it doesn't exist
os.makedirs("logs", exist_ok=True)

# Create logger
logger = logging.getLogger("weather_api")
logger.setLevel(getattr(logging, LOG_LEVEL.upper(), logging.INFO))

# Prevent duplicate logs
logger.propagate = False

# Log format
formatter = logging.Formatter(
    "%(asctime)s | %(levelname)s | %(message)s"
)

# Console Handler
console_handler = logging.StreamHandler()
console_handler.setFormatter(formatter)
console_handler.setLevel(getattr(logging, LOG_LEVEL.upper(), logging.INFO))

# File Handler
file_handler = RotatingFileHandler(
    "logs/app.log",
    maxBytes=5 * 1024 * 1024,   # 5 MB
    backupCount=2
)
file_handler.setFormatter(formatter)
file_handler.setLevel(getattr(logging, LOG_LEVEL.upper(), logging.INFO))

# Add handlers only once
if not logger.handlers:
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)