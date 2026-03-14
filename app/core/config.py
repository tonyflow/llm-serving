from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "llm-serving-lifecycle"
    app_env: str = "dev"

    database_url: str = "sqlite:///./llm_serving.db"
    ollama_base_url: str = "http://localhost:11434"

    default_system_prompt: str = "You are a helpful assistant."
    model_fast: str = "phi3:mini"
    model_general: str = "llama3.2:3b"
    model_reasoning: str = "qwen2.5:7b"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
