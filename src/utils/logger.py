import logging
import sys
from typing import Optional

def setup_logger(name: str, level: Optional[str] = "INFO") -> logging.Logger:
    """Configura um logger estruturado para o sistema."""
    logger = logging.getLogger(name)
    
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        
        # Converter string level para logging level
        log_level = getattr(logging, level.upper()) if level else logging.INFO
        logger.setLevel(log_level)
        
    return logger
