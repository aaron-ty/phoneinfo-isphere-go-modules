import os
from typing import Optional
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """Application settings"""
    MODE: str = "dev"
    SERVICE_NAME: str = "phoneinfo-isopher-go-services"
    VERSION: str = "v1.0.0"
    VERSION_NO_VALUE: str = "v1"
    
    # Server settings
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: Optional[bool] = None
    KEEP: bool = False
    
    # External services
    VALIDATOR_URL: str = "http://validator/api/v1/validate"
    HASURA_ENDPOINT: str = "http://hasura.hasura/v1/graphql"
    HASURA_ADMIN_SECRET: Optional[str] = None
    
    class Config:
        case_sensitive = True
import os      
def get_settings() -> Settings:
    # Load MODE from the environment first (if available)
    mode = os.getenv("MODE", "dev") # check mode in .env
    env_file = f".env.{mode}"
    return Settings(_env_file=env_file)



settings = get_settings()