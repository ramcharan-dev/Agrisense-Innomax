"""
Configuration Settings
"""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "mysql+pymysql://root:root@localhost:3306/smart_soil"
    
    # Security
    SECRET_KEY: str = "fertilizer-secret-key-2024"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # AWS/Storage
    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""
    S3_BUCKET_NAME: str = ""

    # Weather APIs
    IMD_API_KEY: str = ""
    NASA_POWER_API_KEY: str = ""
    OPENWEATHER_API_KEY: str = ""
    
    # Satellite APIs
    SENTINEL_HUB_CLIENT_ID: str = ""
    SENTINEL_HUB_CLIENT_SECRET: str = ""
    GOOGLE_EARTH_ENGINE_KEY: str = ""

    # Notifications
    TWILIO_ACCOUNT_SID: str = ""
    TWILIO_AUTH_TOKEN: str = ""
    TWILIO_PHONE_NUMBER: str = ""

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # ML Models
    MODELS_PATH: str = "./models_data/"
    FERTILIZER_MODEL_PATH: str = "./models_data/fertilizer_model.pkl"
    DISEASE_MODEL_PATH: str = "./models_data/disease_model.h5"
    CROP_STAGE_MODEL_PATH: str = "./models_data/crop_stage_model.h5"
    SOIL_MODEL_PATH: str = "./models_data/soil_model.pkl"
    
    # App Settings
    APP_NAME: str = "AI Fertilizer Advisory System"
    VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # ZREAC Standards
    ZREAC_DATA_PATH: str = "./data/zreac_standards.csv"
    
    # PlantVillage Dataset
    PLANT_VILLAGE_PATH: str = "./data/plantvillage/"

    class Config:
        env_file = ".env"


@lru_cache()
def get_settings():
    return Settings()


settings = get_settings()