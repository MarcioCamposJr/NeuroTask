from typing import Literal

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    PORT: int = 8000
    IP: str = "0.0.0.0"
    DEV: bool = False

    TMS_DRIVER: Literal["magventure"] = "magventure"
    TMS_PORT: str | None = Field(None, min_length=1)
    TRIGGER_DRIVER: Literal["arduino"] = "arduino"
    TRIGGER_PORT: str | None = Field(None, pattern=r"^COM[0-9]+$")
    TRIGGER_BAUDRATE: int = Field(115200, gt=0)
    NAVIGATION_DRIVER: Literal["invesalius"] = "invesalius"
    NAVIGATION_HOST: str | None = Field(None, pattern=r"^[a-zA-Z0-9][a-zA-Z0-9.-]*$")
    NAVIGATION_PORT: int | None = Field(None, ge=1, le=65535)

    @model_validator(mode="after")
    def validate_navigation(self):
        if (self.NAVIGATION_HOST is None) != (self.NAVIGATION_PORT is None):
            raise ValueError("Set NAVIGATION_HOST and NAVIGATION_PORT together")
        return self


settings = Settings()
