from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    gemini_api_key: str = ""
    
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_user: str = "agent_user"
    postgres_password: str = "agent_password"
    postgres_db: str = "agent_db"
    
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0
    
    grpc_host: str = "0.0.0.0"
    grpc_port: int = 50051
    
    log_level: str = "INFO"
    log_file_path: str = "logs/agent.log"
    
    max_retries: int = 3
    timeout_seconds: int = 30
    
    enable_cache: bool = True
    cache_ttl_seconds: int = 3600
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    return Settings()