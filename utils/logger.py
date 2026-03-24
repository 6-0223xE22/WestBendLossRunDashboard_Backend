import logging

def setup_logger(name: str, level=logging.INFO):
    """
    Sets up and returns a console-only logger with the specified name.

    - Logs to console (stdout) only.
    - Prevents adding duplicate handlers.
    
    :param name: Name of the logger
    :param level: Logging level (default: logging.INFO)
    :return: Configured logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)
    logger.propagate = False  # Prevent duplicate log entries

    if not logger.handlers:
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

    return logger