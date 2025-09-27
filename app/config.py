from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    database_url: str = "sqlite:///./song_library.db"
    music_api_token: Optional[str] = None
    music_api_base_url: str = "https://api.genius.com"
    
    class Config:
        env_file = ".env"


settings = Settings()