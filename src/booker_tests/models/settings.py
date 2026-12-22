from dotenv import find_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=find_dotenv(), env_file_encoding="utf-8", extra="ignore", env_prefix="BOOKER_"
    )
    base_url: str = "https://restful-booker.herokuapp.com"
    username: str = "xxx"
    password: str = "xxx"


class UISettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=find_dotenv(), env_file_encoding="utf-8", extra="ignore", env_prefix="BOOKER_UI_"
    )
    base_url: str = "https://automationintesting.online/"
    username: str = "xxx"
    password: str = "xxx"


settings = Settings()
ui_settings = UISettings()
