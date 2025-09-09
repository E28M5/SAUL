from typing import Optional
from pydantic import BaseSettings


class Settings(BaseSettings):
    """Application settings"""
    
    # Database
    database_url: str = "postgresql://username:password@localhost:5432/saul_db"
    
    # Neo4j
    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_user: str = "neo4j"
    neo4j_password: str = "password"
    
    # OpenAI
    openai_api_key: Optional[str] = None
    
    # Application
    debug: bool = True
    secret_key: str = "your_secret_key_here"
    
    class Config:
        env_file = ".env"


settings = Settings()