"""
Pydantic schemas for ZREAC Standards and Crop Calendar
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime, date
from uuid import UUID
from decimal import Decimal


class ZREACStandardBase(BaseModel):
    crop_name: str
    crop_variety: Optional[str] = None
    agro_climatic_zone: str
    season: str  # Rabi, Kharif
    
    # Recommended dosage (kg/ha)
    nitrogen_kg_ha: Decimal = Field(gt=0)
    phosphorus_kg_ha: Decimal = Field(gt=0)
    potassium_kg_ha: Decimal = Field(gt=0)
    
    # Secondary nutrients
    calcium_kg_ha: Optional[Decimal] = Field(None, ge=0)
    magnesium_kg_ha: Optional[Decimal] = Field(None, ge=0)
    sulphur_kg_ha: Optional[Decimal] = Field(None, ge=0)
    
    # Micro nutrients (g/ha)
    zinc_g_ha: Optional[Decimal] = Field(None, ge=0)
    boron_g_ha: Optional[Decimal] = Field(None, ge=0)
    iron_g_ha: Optional[Decimal] = Field(None, ge=0)
    manganese_g_ha: Optional[Decimal] = Field(None, ge=0)
    copper_g_ha: Optional[Decimal] = Field(None, ge=0)
    
    # Application schedule
    application_schedule: Optional[Dict[str, Any]] = None
    # Example: [{"days_after_sowing": 20, "nitrogen_percent": 30, "phosphorus_percent": 50}]
    
    # Source
    research_station: Optional[str] = None
    year: Optional[int] = None
    source_document: Optional[str] = None


class ZREACStandardCreate(ZREACStandardBase):
    pass


class ZREACStandardUpdate(BaseModel):
    crop_variety: Optional[str] = None
    nitrogen_kg_ha: Optional[Decimal] = Field(None, gt=0)
    phosphorus_kg_ha: Optional[Decimal] = Field(None, gt=0)
    potassium_kg_ha: Optional[Decimal] = Field(None, gt=0)
    calcium_kg_ha: Optional[Decimal] = Field(None, ge=0)
    magnesium_kg_ha: Optional[Decimal] = Field(None, ge=0)
    sulphur_kg_ha: Optional[Decimal] = Field(None, ge=0)
    zinc_g_ha: Optional[Decimal] = Field(None, ge=0)
    boron_g_ha: Optional[Decimal] = Field(None, ge=0)
    iron_g_ha: Optional[Decimal] = Field(None, ge=0)
    manganese_g_ha: Optional[Decimal] = Field(None, ge=0)
    copper_g_ha: Optional[Decimal] = Field(None, ge=0)
    application_schedule: Optional[Dict[str, Any]] = None
    research_station: Optional[str] = None
    year: Optional[int] = None
    source_document: Optional[str] = None


class ZREACStandardResponse(ZREACStandardBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CropCalendarBase(BaseModel):
    crop_name: str
    crop_variety: Optional[str] = None
    agro_climatic_zone: str
    season: str
    
    # Growth stages (days after sowing)
    germination_start: Optional[int] = Field(None, ge=0)
    germination_end: Optional[int] = Field(None, ge=0)
    vegetative_start: Optional[int] = Field(None, ge=0)
    vegetative_end: Optional[int] = Field(None, ge=0)
    flowering_start: Optional[int] = Field(None, ge=0)
    flowering_end: Optional[int] = Field(None, ge=0)
    maturity_start: Optional[int] = Field(None, ge=0)
    maturity_end: Optional[int] = Field(None, ge=0)
    
    total_duration: Optional[int] = Field(None, ge=0)  # Total days to harvest
    
    # Optimal conditions
    optimal_temp_min: Optional[Decimal] = Field(None, ge=-50)
    optimal_temp_max: Optional[Decimal] = Field(None, ge=-50)
    water_requirement_mm: Optional[Decimal] = Field(None, ge=0)
    optimal_ph_min: Optional[Decimal] = Field(None, ge=0, le=14)
    optimal_ph_max: Optional[Decimal] = Field(None, ge=0, le=14)
    
    # Fertilizer timing recommendations
    basal_dose_days: Optional[int] = Field(None, ge=0)
    first_top_dose_days: Optional[int] = Field(None, ge=0)
    second_top_dose_days: Optional[int] = Field(None, ge=0)
    
    # Yield expectations
    expected_yield_qtl_per_acre: Optional[Decimal] = Field(None, ge=0)


class CropCalendarCreate(CropCalendarBase):
    pass


class CropCalendarUpdate(BaseModel):
    crop_variety: Optional[str] = None
    germination_start: Optional[int] = Field(None, ge=0)
    germination_end: Optional[int] = Field(None, ge=0)
    vegetative_start: Optional[int] = Field(None, ge=0)
    vegetative_end: Optional[int] = Field(None, ge=0)
    flowering_start: Optional[int] = Field(None, ge=0)
    flowering_end: Optional[int] = Field(None, ge=0)
    maturity_start: Optional[int] = Field(None, ge=0)
    maturity_end: Optional[int] = Field(None, ge=0)
    total_duration: Optional[int] = Field(None, ge=0)
    optimal_temp_min: Optional[Decimal] = Field(None, ge=-50)
    optimal_temp_max: Optional[Decimal] = Field(None, ge=-50)
    water_requirement_mm: Optional[Decimal] = Field(None, ge=0)
    optimal_ph_min: Optional[Decimal] = Field(None, ge=0, le=14)
    optimal_ph_max: Optional[Decimal] = Field(None, ge=0, le=14)
    basal_dose_days: Optional[int] = Field(None, ge=0)
    first_top_dose_days: Optional[int] = Field(None, ge=0)
    second_top_dose_days: Optional[int] = Field(None, ge=0)
    expected_yield_qtl_per_acre: Optional[Decimal] = Field(None, ge=0)


class CropCalendarResponse(CropCalendarBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class AgroClimaticZoneBase(BaseModel):
    zone_name: str
    zone_code: str
    
    # Geographic coverage
    districts_covered: List[str]
    mandals_covered: List[str]
    
    # Climate characteristics
    annual_rainfall_mm: Optional[Decimal] = Field(None, ge=0)
    monsoon_start: Optional[str] = None  # Month
    monsoon_end: Optional[str] = None
    
    # Temperature ranges
    summer_temp_max: Optional[Decimal] = Field(None, ge=-50)
    winter_temp_min: Optional[Decimal] = Field(None, ge=-50)
    
    # Soil types predominant
    predominant_soil_types: List[str]
    
    # Major crops
    major_kharif_crops: List[str]
    major_rabi_crops: List[str]
    
    # Special considerations
    special_considerations: Optional[Dict[str, Any]] = None


class AgroClimaticZoneCreate(AgroClimaticZoneBase):
    pass


class AgroClimaticZoneUpdate(BaseModel):
    zone_name: Optional[str] = None
    annual_rainfall_mm: Optional[Decimal] = Field(None, ge=0)
    monsoon_start: Optional[str] = None
    monsoon_end: Optional[str] = None
    summer_temp_max: Optional[Decimal] = Field(None, ge=-50)
    winter_temp_min: Optional[Decimal] = Field(None, ge=-50)
    predominant_soil_types: Optional[List[str]] = None
    major_kharif_crops: Optional[List[str]] = None
    major_rabi_crops: Optional[List[str]] = None
    special_considerations: Optional[Dict[str, Any]] = None


class AgroClimaticZoneResponse(AgroClimaticZoneBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CropStageInfo(BaseModel):
    """Information about crop growth stages"""
    stage_name: str
    start_day: int
    end_day: int
    duration_days: int
    nutrient_requirements: Dict[str, Decimal]
    water_requirements_mm: Decimal
    temperature_optimal_min: Decimal
    temperature_optimal_max: Decimal
    special_considerations: List[str]


class FertilizerTimingRecommendation(BaseModel):
    """Fertilizer application timing recommendations"""
    days_after_sowing: int
    nitrogen_percentage: Decimal = Field(ge=0, le=100)
    phosphorus_percentage: Decimal = Field(ge=0, le=100)
    potassium_percentage: Decimal = Field(ge=0, le=100)
    secondary_nutrients: Optional[Dict[str, Decimal]] = None
    micronutrients: Optional[Dict[str, Decimal]] = None
    application_method: str
    weather_considerations: List[str]


class BulkZREACUpload(BaseModel):
    """Schema for bulk ZREAC standards upload"""
    standards: List[ZREACStandardCreate]
    source: str
    metadata: Optional[Dict[str, Any]] = None


class CropRecommendationQuery(BaseModel):
    """Schema for querying crop recommendations"""
    agro_climatic_zone: str
    season: str
    soil_ph: Optional[Decimal] = Field(None, ge=0, le=14)
    soil_organic_carbon: Optional[Decimal] = Field(None, ge=0)
    water_availability: str  # 'low', 'medium', 'high'
    farmer_preference: Optional[List[str]] = None  # Preferred crops
