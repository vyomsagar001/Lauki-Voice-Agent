
import os
from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # LiveKit Configuration
    livekit_url: str = Field(min_length=1)
    livekit_api_key: SecretStr
    livekit_api_secret: SecretStr

    # LLM Configuration
    openrouter_api_key: SecretStr
    openrouter_model: str = "deepseek/deepseek-chat"

    # Voice Configuration
    stt_model: str = "deepgram/nova-3"
    stt_language: str = "multi"
    tts_model: str = "inworld/inworld-tts-2"
    tts_voice: str = "Ashley"


settings = Settings()

# Set environment variables for LiveKit
os.environ.setdefault("LIVEKIT_URL", settings.livekit_url)
os.environ.setdefault(
    "LIVEKIT_API_KEY",
    settings.livekit_api_key.get_secret_value()
)
os.environ.setdefault(
    "LIVEKIT_API_SECRET",
    settings.livekit_api_secret.get_secret_value()
)
os.environ.setdefault(
    "OPENROUTER_API_KEY",
    settings.openrouter_api_key.get_secret_value()
)

print("Configuration loaded successfully.")
