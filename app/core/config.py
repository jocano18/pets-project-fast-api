from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    app_name: str = "PETS-BACKEND-FASTAPI"
    app_version: str = "1.0.0"
    database_url: str
    secret_key: str
    API_V1_PREFIX: str = "/api/v1"
    

    model_config = {
        "env_file": ".env",
        "extra": "allow",    
        "case_sensitive": False, 
    }

settings = Settings()
