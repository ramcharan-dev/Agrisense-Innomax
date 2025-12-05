"""
Pydantic schemas for User Profile Management
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime, date

class FieldSummaryResponse(BaseModel):
    field_id: str
    field_name: str
    area_ha: float
    village: str
    mandal: str
    district: str
    current_crop: Optional[str] = None
    surya_number: Optional[str] = None
    soil_health_cards_count: int = 0
    recommendations_count: int = 0
    leaf_scans_count: int = 0
    created_at: datetime
    updated_at: datetime

class SoilHealthCardResponse(BaseModel):
    card_id: str
    field_id: str
    field_name: str
    ph: Optional[float] = None
    nitrogen: Optional[float] = None
    phosphorus: Optional[float] = None
    potassium: Optional[float] = None
    organic_carbon: Optional[float] = None
    soil_type: Optional[str] = None
    test_date: date
    created_at: datetime

class RecommendationResponse(BaseModel):
    recommendation_id: str
    field_id: str
    field_name: str
    crop_type: str
    n_recommendation: Optional[float] = None
    p_recommendation: Optional[float] = None
    k_recommendation: Optional[float] = None
    organic_recommendation: Optional[float] = None
    application_schedule: Optional[str] = None
    recommendation_date: date
    created_at: datetime

class LeafScanResponse(BaseModel):
    scan_id: str
    field_id: str
    field_name: str
    image_path: str
    disease_detected: str
    confidence_score: float
    recommendations: str
    scan_date: date
    created_at: datetime

class NotificationResponse(BaseModel):
    notification_id: str
    title: str
    message: str
    notification_type: str
    is_read: bool
    created_at: datetime

class UserProfileResponse(BaseModel):
    user_id: str
    name: str
    phone: str
    email: Optional[str] = None
    role: str
    language: str
    village: Optional[str] = None
    mandal: Optional[str] = None
    district: Optional[str] = None
    created_at: datetime
    
    # Field data
    fields: List[FieldSummaryResponse] = []
    soil_health_cards: List[SoilHealthCardResponse] = []
    recommendations: List[RecommendationResponse] = []
    leaf_scans: List[LeafScanResponse] = []
    notifications: List[NotificationResponse] = []
    
    # Weather data
    current_weather: Optional[Dict[str, Any]] = None
    weather_forecast: Optional[Dict[str, Any]] = None
    
    # Summary counts
    total_fields: int = 0
    total_soil_cards: int = 0
    total_recommendations: int = 0
    total_leaf_scans: int = 0
    unread_notifications: int = 0

class WeatherAlertRequest(BaseModel):
    field_ids: List[str] = Field(..., description="List of field IDs to monitor")
    alert_types: List[str] = Field(default=["rain", "temperature", "humidity"], description="Types of weather alerts")

class NotificationPreferences(BaseModel):
    weather_alerts: bool = True
    crop_recommendations: bool = True
    fertilizer_recommendations: bool = True
    disease_alerts: bool = True
    market_updates: bool = False
