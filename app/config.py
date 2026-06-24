import json
from typing import Any

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/database_service"
    redis_url: str = "redis://localhost:6379"
    rabbitmq_url: str = "amqp://guest:guest@localhost:5672/"
    rabbitmq_mgmt_url: str = "http://localhost:15672"
    rabbitmq_mgmt_user: str = "guest"
    rabbitmq_mgmt_password: str = "guest"
    log_level: str = "INFO"
    service_secrets: dict[str, str] = {}

    @field_validator("service_secrets", mode="before")
    @classmethod
    def parse_service_secrets(cls, v: Any) -> dict[str, str]:
        if isinstance(v, str):
            try:
                parsed = json.loads(v)
                if not isinstance(parsed, dict):
                    raise ValueError("service_secrets must be a JSON object")
                return {str(k): str(val) for k, val in parsed.items()}
            except json.JSONDecodeError as e:
                raise ValueError(f"service_secrets is not valid JSON: {e}") from e
        if isinstance(v, dict):
            return {str(k): str(val) for k, val in v.items()}
        return {}


settings = Settings()
