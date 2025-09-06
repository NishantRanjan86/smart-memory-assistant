from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Database - Using SQLite for easy start (no PostgreSQL needed)
    DATABASE_URL: str = "sqlite:///memory_assistant.db"
    
    # AI Services (optional for now)
    OPENAI_API_KEY: Optional[str] = None
    ANTHROPIC_API_KEY: Optional[str] = None
    
    # GitHub Integration (optional for now)
    GITHUB_TOKEN: Optional[str] = None
    
    # Vector Database
    CHROMA_PERSIST_DIR: str = "./chroma_db"
    
    # MCP Settings
    MCP_SERVER_PORT: int = 8000
    
    # Streamlit
    STREAMLIT_PORT: int = 8501
    
    class Config:
        env_file = ".env"

settings = Settings()
