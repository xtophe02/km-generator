"""Application settings."""
from typing import Dict, Any
from dataclasses import dataclass
import os
from dotenv import load_dotenv

@dataclass
class AppSettings:
    """Application settings."""
    OPENAI_MODEL: str
    DATABASE_PATH: str
    BATCH_SIZE: int = 50
    RATE_LIMIT_DELAY: int = 1
    
    @classmethod
    def load(cls) -> 'AppSettings':
        """Load settings from environment."""
        load_dotenv()
        return cls(
            OPENAI_MODEL=os.getenv("OPENAI_MODEL", "gpt-3.5-turbo"),
            DATABASE_PATH=os.getenv("DATABASE_PATH", "app.db"),
            BATCH_SIZE=int(os.getenv("BATCH_SIZE", "50")),
            RATE_LIMIT_DELAY=int(os.getenv("RATE_LIMIT_DELAY", "1"))
        ) 