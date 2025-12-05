from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import date, datetime
from uuid import UUID
from decimal import Decimal


class SoilHealthCardBase(BaseModel):
    # Location Information (Optional for guest mode)
    land_parcel_id: Optional[str] = None
    farmer_id: Optional[str] = None
    district: Optional[str] = None
    mandal: Optional[str] = None
    village: Optional[str] = None
    survey_number: Optional[str] = None
    
    # Test Info
    test_date: Optional[date] = None
    lab_name: Optional[str] = None
    sample_id: Optional[str] = None

    # Macronutrients (kg/ha)
    nitrogen_n: Optional[Decimal] = Field(None, ge=0)
    phosphorus_p: Optional[Decimal] = Field(None, ge=0)
    potassium_k: Optional[Decimal] = Field(None, ge=0)

    # Secondary Nutrients
    sulphur_s: Optional[Decimal] = Field(None, ge=0)
    calcium_ca: Optional[Decimal] = Field(None, ge=0)
    magnesium_mg: Optional[Decimal] = Field(None, ge=0)

    # Micronutrients (ppm)
    zinc_zn: Optional[Decimal] = Field(None, ge=0)
    boron_b: Optional[Decimal] = Field(None, ge=0)
    iron_fe: Optional[Decimal] = Field(None, ge=0)
    manganese_mn: Optional[Decimal] = Field(None, ge=0)
    copper_cu: Optional[Decimal] = Field(None, ge=0)

    # Soil Properties
    ph: Optional[Decimal] = Field(None, ge=0, le=14)
    ec: Optional[Decimal] = Field(None, ge=0)
    organic_carbon: Optional[Decimal] = Field(None, ge=0)
    soil_texture: Optional[str] = None
    soil_type: Optional[str] = None
    
    # Agro-climatic zone
    agro_climatic_zone: Optional[str] = None
    
    # Satellite data
    ndvi: Optional[Decimal] = Field(None, ge=-1, le=1)
    satellite_date: Optional[date] = None
    
    lab_recommendations: Optional[str] = None


class SoilHealthCardCreate(SoilHealthCardBase):
    field_id: Optional[UUID] = None  # Optional for guest mode, will be generated if missing


class SoilHealthCardUpdate(BaseModel):
    test_date: Optional[date] = None
    lab_name: Optional[str] = None
    sample_id: Optional[str] = None
    nitrogen_n: Optional[Decimal] = Field(None, ge=0)
    phosphorus_p: Optional[Decimal] = Field(None, ge=0)
    potassium_k: Optional[Decimal] = Field(None, ge=0)
    sulphur_s: Optional[Decimal] = Field(None, ge=0)
    calcium_ca: Optional[Decimal] = Field(None, ge=0)
    magnesium_mg: Optional[Decimal] = Field(None, ge=0)
    zinc_zn: Optional[Decimal] = Field(None, ge=0)
    boron_b: Optional[Decimal] = Field(None, ge=0)
    iron_fe: Optional[Decimal] = Field(None, ge=0)
    manganese_mn: Optional[Decimal] = Field(None, ge=0)
    copper_cu: Optional[Decimal] = Field(None, ge=0)
    ph: Optional[Decimal] = Field(None, ge=0, le=14)
    ec: Optional[Decimal] = Field(None, ge=0)
    organic_carbon: Optional[Decimal] = Field(None, ge=0)
    soil_texture: Optional[str] = None
    soil_type: Optional[str] = None
    agro_climatic_zone: Optional[str] = None
    ndvi: Optional[Decimal] = Field(None, ge=-1, le=1)
    satellite_date: Optional[date] = None
    lab_recommendations: Optional[str] = None


class SoilHealthCardResponse(SoilHealthCardBase):
    shc_id: UUID
    field_id: UUID
    fertility_index: Optional[Decimal] = None
    fertility_category: Optional[str] = None
    extrapolated: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class SoilFertilityMapBase(BaseModel):
    district: str
    mandal: str
    village: str
    fertility_index: Decimal = Field(gt=0)
    fertility_category: str  # low, medium, high
    data_source: str  # 'soil_card', 'satellite', 'extrapolated'
    confidence_score: Optional[Decimal] = Field(None, ge=0, le=1)


class SoilFertilityMapResponse(SoilFertilityMapBase):
    id: UUID
    avg_nitrogen: Optional[Decimal] = None
    avg_phosphorus: Optional[Decimal] = None
    avg_potassium: Optional[Decimal] = None
    avg_ph: Optional[Decimal] = None
    avg_organic_carbon: Optional[Decimal] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class SoilHealthAnalysis(BaseModel):
    """Schema for AI-based soil health analysis"""
    fertility_index: Decimal
    fertility_category: str
    nutrient_deficiencies: Dict[str, str]
    recommendations: Dict[str, Any]
    confidence_score: Decimal
    analysis_summary: str


class BulkSoilDataUpload(BaseModel):
    """Schema for bulk soil health card data upload"""
    soil_cards: list[SoilHealthCardCreate]
    source: str  # 'soil_health_card', 'digitization', 'extrapolation'
    metadata: Optional[Dict[str, Any]] = None