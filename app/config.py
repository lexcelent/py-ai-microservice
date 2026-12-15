from typing import Literal

from pydantic import AnyHttpUrl, Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    llm_api_key: SecretStr = Field(validation_alias="LLM_API_KEY")
    base_url: AnyHttpUrl = Field(validation_alias="BASE_URL")
    model: str = Field(validation_alias="MODEL", min_length=1)
    temperature: float = Field(validation_alias="TEMPERATURE", default=0.2, ge=0.0, le=1.0)
    max_output_tokens: int = Field(validation_alias="MAX_OUTPUT_TOKENS", default=80, gt=0)
    
    chat_input_token_budget: int = Field(validation_alias="CHAT_INPUT_TOKEN_BUDGET", default=6000, gt=0)

    request_timeout: float = Field(validation_alias="REQUEST_TIMEOUT", default=30.0, gt=0.0)
    
    stream_timeout: float = Field(validation_alias="STREAM_TIMEOUT", default=60.0, gt=0.0)

    max_retries: int = Field(validation_alias="MAX_RETRIES", default=2, ge=0, le=5)

    app_env: Literal["dev", "test", "prod"] = Field(validation_alias="APP_ENV", default="dev")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_ignore_empty=True,
        extra="ignore"
    )
