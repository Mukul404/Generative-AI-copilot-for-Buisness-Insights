# In config.py

import os
from pydantic_settings import BaseSettings

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

class Settings(BaseSettings):
    OPENAI_API_KEY: str
    DATABASE_URI: str
    USER_AGENT: str = "DefaultAgent/1.0"

    PROJECT_NAME: str = "Generative AI Copilot"
    
    class Config:
        
        env_file = ".env"
        env_file_encoding = 'utf-8'

settings = Settings()