from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DATABASE_PATH = BASE_DIR / "fraudcall.db"


class Settings(BaseSettings):
    database_url: str = Field(default=f"sqlite:///{DEFAULT_DATABASE_PATH}", env="DATABASE_URL")
    watch_threshold: int = Field(default=40, env="WATCH_THRESHOLD")
    review_threshold: int = Field(default=60, env="REVIEW_THRESHOLD")
    flagged_threshold: int = Field(default=80, env="FLAGGED_THRESHOLD")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")

    model_config = {
        "case_sensitive": True,
        "env_file": ".env",
    }


settings = Settings()
