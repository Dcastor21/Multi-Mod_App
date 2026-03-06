from functools import lru_cache
from pydantic_settings import BaseSettings
 
class Settings(BaseSettings):
    supabase_url: str
    supabase_anon_key: str
    supabase_service_key: str
    jwt_secret: str
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 1440
    redis_url: str = "redis://localhost:6379/0"
    openai_api_key: str
    app_name: str = "MediaStreamHub"
    environment: str = "development"
    cors_origins: str = "http://localhost:3000"
    max_upload_mb: int = 50
 
    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",")]
 
    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024
 
    class Config:
        env_file = ".env"
        case_sensitive = False
 
@lru_cache()
def get_settings() -> Settings:
    return Settings()
