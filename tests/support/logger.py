import logging
import os
from logging.handlers import RotatingFileHandler

# Global flag to track initialization
_LOGGER_INITIALIZED = False

def setup_logger(name="test_logger", log_file="test_execution.log", level=logging.DEBUG):
    """
    Setup a logger with:
    1. Console Handler (INFO+) - For CI/CD visibility.
    2. Rotating File Handler (DEBUG+) - For detailed debugging (max 1MB, 3 backups).
    """
    global _LOGGER_INITIALIZED
    
    # Create a custom logger
    logger = logging.getLogger(name)
    logger.setLevel(level)

    # Use explicit flag instead of hasHandlers() to avoid conflicts with pytest's capturing handlers
    if _LOGGER_INITIALIZED:
        return logger

    # Create formatters
    # Detailed for file: Time, Level, Module, Message
    file_formatter = logging.Formatter('%(asctime)s - %(levelname)s - [%(module)s] - %(message)s')
    # Clean for console: Level - Message
    console_formatter = logging.Formatter('%(levelname)s - %(message)s')

    # --- File Handler (Rotating) ---
    # Ensure log file is in the root or specific logs dir
    # Here we put it in the current working directory or a 'logs' folder
    log_path = os.path.join(os.getcwd(), log_file)
    
    file_handler = RotatingFileHandler(log_path, maxBytes=1*1024*1024, backupCount=3)
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(file_formatter)

    # --- Console Handler ---
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(console_formatter)

    # Add handlers
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    _LOGGER_INITIALIZED = True
    return logger

# Singleton instance to be imported by tests
log = setup_logger()
