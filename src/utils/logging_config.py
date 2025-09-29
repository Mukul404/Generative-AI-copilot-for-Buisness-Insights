# In dexteron_prime/utils/logging_config.py

import logging
import logging.config
import os

def setup_logging():
    """
    Initializes the logging configuration for the entire application.
    """
    LOG_DIR = "logs"
    if not os.path.exists(LOG_DIR):
        os.makedirs(LOG_DIR)
        
    LOGGING_CONFIG = {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "detailed": {"format": "%(asctime)s - %(name)s - %(levelname)s - %(module)s:%(lineno)d - %(message)s"},
            "simple": {"format": "%(levelname)-8s - %(message)s"},
        },
        "handlers": {
            "console": {
                "class": "logging.StreamHandler",
                "level": "INFO",
                "formatter": "simple",
                "stream": "ext://sys.stdout"
            },
            "file": {
                "class": "logging.handlers.RotatingFileHandler",
                "level": "DEBUG",
                "formatter": "detailed",
                "filename": os.path.join(LOG_DIR, "app.log"),
                "maxBytes": 10485760,  # 10 MB
                "backupCount": 5,
                "encoding": "utf8"
            },
        },
        "loggers": {
            "dexteron_prime": {
                "level": "DEBUG",
                "handlers": ["console", "file"],
                "propagate": False
            },
        },
        "root": {
            "level": "INFO",
            "handlers": ["console", "file"]
        }
    }
    logging.config.dictConfig(LOGGING_CONFIG)