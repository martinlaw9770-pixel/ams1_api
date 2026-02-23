from pydantic_settings import BaseSettings
from pydantic import ConfigDict

class Settings(BaseSettings):
    DATABASE_URL: str
    model_config = ConfigDict(env_file=".env", extra="ignore")

settings = Settings()

#this file reads .env file and loads environment variables into the application. It uses pydantic's BaseSettings to define a Settings class that expects a DATABASE_URL variable. The load_dotenv() function from the python-dotenv package is called to load the .env file, and then an instance of Settings is created, which will automatically read the DATABASE_URL from the environment. This allows the application to access the database connection string via settings.DATABASE_URL.
#Settings class - holds all config values like DATABASE_URL
#BaseSettings - pydantic class that reads env vars and validates them
#load_dotenv() - loads .env file and sets env vars