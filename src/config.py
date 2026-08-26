import sys
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    MODE: Literal["TEST", "LOCAL", "DEV", "PROD"] = "DEV"

    DB_HOST: str
    DB_PORT: int
    DB_USER: str
    DB_PASS: str
    DB_NAME: str

    ADVANTAGE_TOKEN: str = "your_secret_token_here"
    ADVANTAGE_API_URL: str = "https://my.advantage.com/api/v3/click/"
    ADVANTAGE_DEFAULT_CURRENCY: Literal["RUB", "USD", "EUR"] = "RUB"


    @property
    def DB_URL(self) -> str:
        return f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASS}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    model_config = SettingsConfigDict(
        env_file=[".env.test" if "pytest" in sys.modules else ".env"],
        env_file_encoding="utf-8"
    )


settings = Settings()
