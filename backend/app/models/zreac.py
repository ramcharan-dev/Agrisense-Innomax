"""
ZREAC Standards and Crop Calendar Models
"""
from sqlalchemy import Column, String, Numeric, Integer, JSON, Date, DateTime
from datetime import datetime
import uuid
from app.database import Base


class ZREACStandard(Base):
    __tablename__ = "zreac_standards"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    
    crop_name = Column(String(100), nullable=False, index=True)
    crop_variety = Column(String(100), nullable=True)
    agro_climatic_zone = Column(String(100), nullable=False)
    season = Column(String(20), nullable=False)  # Rabi, Kharif
    
    # Recommended dosage (kg/ha)
    nitrogen_kg_ha = Column(Numeric(8, 2), nullable=False)
    phosphorus_kg_ha = Column(Numeric(8, 2), nullable=False)
    potassium_kg_ha = Column(Numeric(8, 2), nullable=False)
    
    # Secondary nutrients
    calcium_kg_ha = Column(Numeric(8, 2), nullable=True)
    magnesium_kg_ha = Column(Numeric(8, 2), nullable=True)
    sulphur_kg_ha = Column(Numeric(8, 2), nullable=True)
    
    # Micro nutrients (g/ha)
    zinc_g_ha = Column(Numeric(8, 2), nullable=True)
    boron_g_ha = Column(Numeric(8, 2), nullable=True)
    iron_g_ha = Column(Numeric(8, 2), nullable=True)
    manganese_g_ha = Column(Numeric(8, 2), nullable=True)
    copper_g_ha = Column(Numeric(8, 2), nullable=True)
    
    # Application schedule
    application_schedule = Column(JSON, nullable=True)
    # Example: [{"days_after_sowing": 20, "nitrogen_percent": 30, "phosphorus_percent": 50}]
    
    # Source
    research_station = Column(String(200), nullable=True)
    year = Column(Integer, nullable=True)
    source_document = Column(String(500), nullable=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class CropCalendar(Base):
    __tablename__ = "crop_calendars"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    
    crop_name = Column(String(100), nullable=False)
    crop_variety = Column(String(100), nullable=True)
    agro_climatic_zone = Column(String(100), nullable=False)
    season = Column(String(20), nullable=False)
    
    # Growth stages (days after sowing)
    germination_start = Column(Integer, nullable=True)
    germination_end = Column(Integer, nullable=True)
    vegetative_start = Column(Integer, nullable=True)
    vegetative_end = Column(Integer, nullable=True)
    flowering_start = Column(Integer, nullable=True)
    flowering_end = Column(Integer, nullable=True)
    maturity_start = Column(Integer, nullable=True)
    maturity_end = Column(Integer, nullable=True)
    
    total_duration = Column(Integer, nullable=True)  # Total days to harvest
    
    # Optimal conditions
    optimal_temp_min = Column(Numeric(4, 1), nullable=True)
    optimal_temp_max = Column(Numeric(4, 1), nullable=True)
    water_requirement_mm = Column(Numeric(8, 2), nullable=True)
    optimal_ph_min = Column(Numeric(4, 2), nullable=True)
    optimal_ph_max = Column(Numeric(4, 2), nullable=True)
    
    # Fertilizer timing recommendations
    basal_dose_days = Column(Integer, nullable=True)  # Days after sowing for basal dose
    first_top_dose_days = Column(Integer, nullable=True)
    second_top_dose_days = Column(Integer, nullable=True)
    
    # Yield expectations
    expected_yield_qtl_per_acre = Column(Numeric(8, 2), nullable=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class AgroClimaticZone(Base):
    __tablename__ = "agro_climatic_zones"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    
    zone_name = Column(String(100), nullable=False, unique=True)
    zone_code = Column(String(20), nullable=False, unique=True)
    
    # Geographic coverage
    districts_covered = Column(JSON, nullable=True)  # List of districts
    mandals_covered = Column(JSON, nullable=True)  # List of mandals
    
    # Climate characteristics
    annual_rainfall_mm = Column(Numeric(8, 2), nullable=True)
    monsoon_start = Column(String(20), nullable=True)  # Month
    monsoon_end = Column(String(20), nullable=True)
    
    # Temperature ranges
    summer_temp_max = Column(Numeric(4, 1), nullable=True)
    winter_temp_min = Column(Numeric(4, 1), nullable=True)
    
    # Soil types predominant
    predominant_soil_types = Column(JSON, nullable=True)
    
    # Major crops
    major_kharif_crops = Column(JSON, nullable=True)
    major_rabi_crops = Column(JSON, nullable=True)
    
    # Special considerations
    special_considerations = Column(JSON, nullable=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
