from functools import lru_cache
from os import getenv

from dotenv import load_dotenv
from pydantic import BaseModel


load_dotenv()


class Settings(BaseModel):
    store_api_url: str = getenv(
        "STORE_API_URL",
        "https://mongodb-fast-api-latest-2.onrender.com",
    )
    request_timeout: float = float(getenv("REQUEST_TIMEOUT", "20"))
    store_request_interval: float = float(getenv("STORE_REQUEST_INTERVAL", "0.4"))
    api_key: str | None = getenv("API_KEY")
    allowed_origins: str = getenv("ALLOWED_ORIGINS", "*")
    allowed_hosts: str = getenv("ALLOWED_HOSTS", "*")


@lru_cache
def get_settings() -> Settings:
    return Settings()
