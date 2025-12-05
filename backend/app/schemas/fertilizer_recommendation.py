"""
Pydantic schemas for Fertilizer Recommendations
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import date, datetime
from uuid import UUID
from decimal import Decimal


class FertilizerRecommendationRequest(BaseModel):
    farmer_id: str
    land_parcel_id: str
    crop_name: str
    crop_variety: Optional[str] = None
    sowing_date: date
    expected_harvest_date: Optional[date] = None
    area_acres: Decimal = Field(gt=0)
    season: str  # Rabi, Kharif
    crop_image: Optional[str] = None  # Base64 or URL for crop stage detection
    field_id: UUID


class FertilizerRecommendationBase(BaseModel):
    # Crop Info
    crop_name: str
    crop_variety: Optional[str] = None
    sowing_date: date
    expected_harvest_date: Optional[date] = None
    area_acres: Decimal = Field(gt=0)
    crop_stage: Optional[str] = None  # germination, vegetative, flowering, maturity
    crop_stage_confidence: Optional[Decimal] = Field(None, ge=0, le=1)
    
    # Season
    season: str  # Rabi, Kharif

    # NPK Requirements (kg/acre)
    nitrogen_kg: Decimal = Field(ge=0)
    phosphorus_kg: Decimal = Field(ge=0)
    potassium_kg: Decimal = Field(ge=0)

    # Secondary Nutrients (kg/acre)
    calcium_kg: Optional[Decimal] = Field(None, ge=0)
    magnesium_kg: Optional[Decimal] = Field(None, ge=0)
    sulphur_kg: Optional[Decimal] = Field(None, ge=0)

    # Micronutrients (grams/acre)
    iron_g: Optional[Decimal] = Field(None, ge=0)
    manganese_g: Optional[Decimal] = Field(None, ge=0)
    zinc_g: Optional[Decimal] = Field(None, ge=0)
    boron_g: Optional[Decimal] = Field(None, ge=0)
    copper_g: Optional[Decimal] = Field(None, ge=0)

    # Application Details
    application_method: Optional[str] = None  # Broadcasting, Drip, Foliar
    application_timing: Optional[Dict[str, Any]] = None  # Split doses
    estimated_cost: Optional[Decimal] = Field(None, ge=0)

    # AI Model Info
    model_version: Optional[str] = None
    confidence_score: Optional[Decimal] = Field(None, ge=0, le=1)
    
    # ZREAC Baseline
    zreac_baseline: Optional[Dict[str, Any]] = None
    ai_vs_zreac_improvement: Optional[Decimal] = Field(None, ge=0)

    # Weather Context
    weather_conditions: Optional[Dict[str, Any]] = None
    weather_adjustments: Optional[Dict[str, Any]] = None
    
    # Satellite Context
    ndvi: Optional[Decimal] = Field(None, ge=-1, le=1)
    satellite_fertility_index: Optional[Decimal] = None

    # Advisory
    detailed_advisory: Optional[str] = None
    language: str = "en"
    
    # Economic Impact
    cost_benefit_analysis: Optional[Dict[str, Any]] = None
    yield_prediction: Optional[Decimal] = Field(None, ge=0)  # quintals per acre
    roi_percentage: Optional[Decimal] = Field(None, ge=0)

    # Status
    status: str = "pending"  # pending, accepted, applied, completed


class FertilizerRecommendationCreate(FertilizerRecommendationBase):
    farmer_id: str
    land_parcel_id: str
    field_id: UUID


class FertilizerRecommendationUpdate(BaseModel):
    crop_stage: Optional[str] = None
    crop_stage_confidence: Optional[Decimal] = Field(None, ge=0, le=1)
    nitrogen_kg: Optional[Decimal] = Field(None, ge=0)
    phosphorus_kg: Optional[Decimal] = Field(None, ge=0)
    potassium_kg: Optional[Decimal] = Field(None, ge=0)
    calcium_kg: Optional[Decimal] = Field(None, ge=0)
    magnesium_kg: Optional[Decimal] = Field(None, ge=0)
    sulphur_kg: Optional[Decimal] = Field(None, ge=0)
    iron_g: Optional[Decimal] = Field(None, ge=0)
    manganese_g: Optional[Decimal] = Field(None, ge=0)
    zinc_g: Optional[Decimal] = Field(None, ge=0)
    boron_g: Optional[Decimal] = Field(None, ge=0)
    copper_g: Optional[Decimal] = Field(None, ge=0)
    application_method: Optional[str] = None
    application_timing: Optional[Dict[str, Any]] = None
    estimated_cost: Optional[Decimal] = Field(None, ge=0)
    detailed_advisory: Optional[str] = None
    status: Optional[str] = None
    farmer_feedback: Optional[str] = None
    actual_yield: Optional[Decimal] = Field(None, ge=0)


class FertilizerRecommendationResponse(FertilizerRecommendationBase):
    rec_id: UUID
    farmer_id: str
    land_parcel_id: str
    field_id: UUID
    is_applied: bool
    applied_date: Optional[date] = None
    farmer_feedback: Optional[str] = None
    actual_yield: Optional[Decimal] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class FertilizerProduct(BaseModel):
    """Schema for individual fertilizer product recommendation"""
    name: str
    quantity_kg: Decimal = Field(gt=0)
    cost: Decimal = Field(ge=0)
    npk_ratio: str  # e.g., "46-0-0"
    application_method: str
    application_timing: Optional[str] = None


class DiseaseDetectionRequest(BaseModel):
    farmer_id: str
    land_parcel_id: str
    field_id: UUID
    image_base64: str  # Base64 encoded image
    image_date: datetime


class DiseaseDetectionBase(BaseModel):
    disease_detected: Optional[str] = None
    confidence_score: Optional[Decimal] = Field(None, ge=0, le=1)
    is_nutrient_deficiency: int
    top_predictions: Optional[List[Dict[str, Any]]] = None
    treatment_recommendation: Optional[Dict[str, Any]] = None
    fertilizer_correction: Optional[Dict[str, Any]] = None
    follow_up_required: bool = False
    follow_up_date: Optional[date] = None
    resolved: bool = False


class DiseaseDetectionCreate(DiseaseDetectionBase):
    image_path: str


class DiseaseDetectionResponse(DiseaseDetectionBase):
    id: UUID
    farmer_id: str
    land_parcel_id: str
    field_id: UUID
    image_path: str
    image_date: datetime
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CropStageDetectionRequest(BaseModel):
    farmer_id: str
    land_parcel_id: str
    field_id: UUID
    image_base64: str  # Base64 encoded image
    image_date: datetime
    sowing_date: date  # To calculate days after sowing


class CropStageDetectionBase(BaseModel):
    detected_stage: str  # germination, vegetative, flowering, maturity
    confidence_score: Decimal = Field(ge=0, le=1)
    days_after_sowing: Optional[int] = None
    expected_stage: Optional[str] = None
    stage_deviation_days: Optional[int] = None
    all_predictions: Optional[Dict[str, Decimal]] = None


class CropStageDetectionCreate(CropStageDetectionBase):
    image_path: str


class CropStageDetectionResponse(CropStageDetectionBase):
    id: UUID
    farmer_id: str
    land_parcel_id: str
    field_id: UUID
    image_path: str
    image_date: datetime
    created_at: datetime

    class Config:
        from_attributes = True


class RecommendationValidation(BaseModel):
    """Schema for validating recommendation accuracy"""
    rec_id: UUID
    actual_yield: Decimal = Field(gt=0)
    farmer_feedback: str
    validation_date: date
    validator_id: Optional[str] = None  # Extension officer ID


class BulkRecommendationRequest(BaseModel):
    """Schema for bulk recommendation generation"""
    farmer_requests: List[FertilizerRecommendationRequest]
    priority: str = "normal"  # low, normal, high
    notification_required: bool = True


class RecommendationAnalytics(BaseModel):
    """Schema for recommendation analytics"""
    total_recommendations: int
    accepted_recommendations: int
    applied_recommendations: int
    average_confidence_score: Decimal
    average_roi_percentage: Decimal
    crop_wise_breakdown: Dict[str, Dict[str, Any]]
    zone_wise_breakdown: Dict[str, Dict[str, Any]]
    season_wise_breakdown: Dict[str, Dict[str, Any]]
