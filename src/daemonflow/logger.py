import logging
import sys
from typing import Optional

DEFAULT_LOG_FORMAT = "[%(asctime)s] %(levelname)s [%(name)s:%(lineno)d] - %(message)s"
DEFAULT_LOG_FILE = "daemonflow.log"

def setup_logger(name: str = "DaemonFlow", log_file: Optional[str] = DEFAULT_LOG_FILE, level: int = logging.INFO) -> logging.Logger:
    """
    Configures a unified logger that splits output stream processing 
    simultaneously to the console (stdout) and a local log file.
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)

    # FIX: Check only local handlers instead of the entire pytest-polluted hierarchy
    if logger.handlers:
        return logger

    formatter = logging.Formatter(DEFAULT_LOG_FORMAT)

    # 1. Console Handler (stdout)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # 2. File Handler (Optional persistence layer)
    if log_file:
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger