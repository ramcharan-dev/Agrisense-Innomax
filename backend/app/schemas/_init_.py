from .user import UserCreate, UserLogin, UserResponse, Token
from .field import FieldCreate, FieldUpdate, FieldResponse
from .soil_health import (
    SoilHealthCardCreate, SoilHealthCardResponse, SoilHealthCardUpdate,
    SoilFertilityMapResponse, SoilHealthAnalysis, BulkSoilDataUpload
)
from .leaf_scan import LeafScanCreate, LeafScanResponse
from .fertilizer_recommendation import (
    FertilizerRecommendationCreate, FertilizerRecommendationResponse,
    FertilizerRecommendationUpdate, FertilizerRecommendationRequest,
    DiseaseDetectionCreate, DiseaseDetectionResponse, DiseaseDetectionRequest,
    CropStageDetectionCreate, CropStageDetectionResponse, CropStageDetectionRequest,
    RecommendationAnalytics, BulkRecommendationRequest
)
from .zreac import (
    ZREACStandardCreate, ZREACStandardResponse, ZREACStandardUpdate,
    CropCalendarCreate, CropCalendarResponse, CropCalendarUpdate,
    AgroClimaticZoneCreate, AgroClimaticZoneResponse, AgroClimaticZoneUpdate,
    CropStageInfo, FertilizerTimingRecommendation, BulkZREACUpload,
    CropRecommendationQuery
)

__all__ = [
    # User schemas
    "UserCreate", "UserLogin", "UserResponse", "Token",
    
    # Field schemas
    "FieldCreate", "FieldUpdate", "FieldResponse",
    
    # Soil health schemas
    "SoilHealthCardCreate", "SoilHealthCardResponse", "SoilHealthCardUpdate",
    "SoilFertilityMapResponse", "SoilHealthAnalysis", "BulkSoilDataUpload",
    
    # Leaf scan schemas
    "LeafScanCreate", "LeafScanResponse",
    
    # Fertilizer recommendation schemas
    "FertilizerRecommendationCreate", "FertilizerRecommendationResponse",
    "FertilizerRecommendationUpdate", "FertilizerRecommendationRequest",
    "DiseaseDetectionCreate", "DiseaseDetectionResponse", "DiseaseDetectionRequest",
    "CropStageDetectionCreate", "CropStageDetectionResponse", "CropStageDetectionRequest",
    "RecommendationAnalytics", "BulkRecommendationRequest",
    
    # ZREAC schemas
    "ZREACStandardCreate", "ZREACStandardResponse", "ZREACStandardUpdate",
    "CropCalendarCreate", "CropCalendarResponse", "CropCalendarUpdate",
    "AgroClimaticZoneCreate", "AgroClimaticZoneResponse", "AgroClimaticZoneUpdate",
    "CropStageInfo", "FertilizerTimingRecommendation", "BulkZREACUpload",
    "CropRecommendationQuery"
]