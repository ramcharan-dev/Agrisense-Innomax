"""
Models initialization file to resolve all relationships
This file imports all models in the correct order to resolve relationships
"""

# Import Base first
from app.database import Base

# Import all models to ensure they are registered with SQLAlchemy
from app.models.user import User, UserRole
from app.models.field import Field
from app.models.soil_health import SoilHealthCard, SoilFertilityMap
from app.models.fertilizer_rec import FertilizerRecommendation, DiseaseDetection, CropStageDetection
from app.models.notification import Notification

# Make sure all models are available for import
__all__ = [
    'Base',
    'User', 'UserRole',
    'Field',
    'SoilHealthCard', 'SoilFertilityMap',
    'FertilizerRecommendation', 'DiseaseDetection', 'CropStageDetection',
    'Notification'
]
