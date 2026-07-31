""" File: config.py
    This file defines the configuration settings for the FastAPI application using Pydantic's 
    BaseSettings. The Settings class loads configuration values from environment variables, 
    with support for a .env file. It includes settings for the database connection, JWT
    authentication, and application metadata.
    The settings are accessed via the `settings` instance, which can be imported and used 
    throughout the application to access configuration values in a consistent way.
    This approach allows for easy configuration management and separation of configuration 
    from code, making it easier to manage different environments (development, testing,
    production) and keep sensitive information like database credentials out of the codebase.
    To set username and password, see the .env file in the project root.
    Requiments: pydantic-settings, python-dotenv    
"""


from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")
     # hardcoded user here for now. ToDo: fix and use model_config data.
    DATABASE_URL: str = "postgresql+asyncpg://ppp_user:w1234@localhost:5432/pppp_db"

    SECRET_KEY: str = "na"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    APP_NAME: str = "Users CRUD API"
    VERSION: str = "0.1"

print("*** Loading settings from .env file...")  # Debug statement that settings are being loaded - remove before flight!

settings = Settings()
