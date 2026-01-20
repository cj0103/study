import os
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

class Settings:
    API_KEY: Optional[str] = None
    API_BASE: str = "https://api.deepseek.com/v1"
    MODEL_NAME: str = "deepseek-chat"
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    def __init__(self):
        self.API_KEY = os.getenv("API_KEY")
        self.API_BASE = os.getenv("API_BASE", "https://api.deepseek.com/v1")
        self.MODEL_NAME = os.getenv("MODEL_NAME", "deepseek-chat")
        self.HOST = os.getenv("HOST", "0.0.0.0")
        self.PORT = int(os.getenv("PORT", 8000))

settings = Settings()
