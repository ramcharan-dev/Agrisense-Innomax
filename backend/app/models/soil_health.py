from sqlalchemy import Column, String, Numeric, Date, DateTime, ForeignKey, Text, Integer, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from app.database import Base


class SoilHealthCard(Base):
    __tablename__ = "soil_health_cards"

    shc_id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    field_id = Column(String(36), ForeignKey("fields.field_id", ondelete="CASCADE"), nullable=False)
    
    # Location Information
    land_parcel_id = Column(String(100), nullable=False, index=True)
    farmer_id = Column(String(100), nullable=True, index=True)
    district = Column(String(100), nullable=False)
    mandal = Column(String(100), nullable=False)
    village = Column(String(100), nullable=False)
    survey_number = Column(String(100), nullable=True)
    location = Column(Text, nullable=True)  # Store as JSON or WKT string

    # Test Info
    test_date = Column(Date, nullable=False)
    lab_name = Column(String(200), nullable=True)
    sample_id = Column(String(100), nullable=True)

    # Macronutrients (kg/ha)
    nitrogen_n = Column(Numeric(8, 2), nullable=True)  # N in kg/ha
    phosphorus_p = Column(Numeric(8, 2), nullable=True)  # P in kg/ha
    potassium_k = Column(Numeric(8, 2), nullable=True)  # K in kg/ha

    # Secondary Nutrients
    sulphur_s = Column(Numeric(8, 2), nullable=True)
    calcium_ca = Column(Numeric(8, 2), nullable=True)
    magnesium_mg = Column(Numeric(8, 2), nullable=True)

    # Micronutrients (ppm)
    zinc_zn = Column(Numeric(8, 2), nullable=True)
    boron_b = Column(Numeric(8, 2), nullable=True)
    iron_fe = Column(Numeric(8, 2), nullable=True)
    manganese_mn = Column(Numeric(8, 2), nullable=True)
    copper_cu = Column(Numeric(8, 2), nullable=True)

    # Soil Properties
    ph = Column(Numeric(4, 2), nullable=True)
    ec = Column(Numeric(6, 2), nullable=True)  # Electrical Conductivity
    organic_carbon = Column(Numeric(5, 2), nullable=True)  # %

    # Soil Texture
    soil_texture = Column(String(50), nullable=True)  # Sandy, Loamy, Clay
    soil_type = Column(String(100), nullable=True)

    # Recommendations from lab
    lab_recommendations = Column(Text, nullable=True)
    
    # Agro-climatic zone
    agro_climatic_zone = Column(String(100), nullable=True)
    
    # AI Generated fields
    fertility_index = Column(Numeric(5, 2), nullable=True)
    fertility_category = Column(String(20), nullable=True)  # low, medium, high
    extrapolated = Column(Integer, default=0)  # 0 = actual, 1 = extrapolated
    
    # Satellite data integration
    ndvi = Column(Numeric(5, 4), nullable=True)
    satellite_date = Column(Date, nullable=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    field = relationship("Field", back_populates="soil_health_cards")


class SoilFertilityMap(Base):
    __tablename__ = "soil_fertility_maps"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    district = Column(String(100), nullable=False)
    mandal = Column(String(100), nullable=False)
    village = Column(String(100), nullable=False)
    
    # Spatial data
    geometry = Column(Text, nullable=False)  # Store as JSON or WKT string
    
    # Fertility metrics
    fertility_index = Column(Numeric(5, 2), nullable=False)
    fertility_category = Column(String(20), nullable=False)
    
    # Nutrient averages for the area
    avg_nitrogen = Column(Numeric(8, 2), nullable=True)
    avg_phosphorus = Column(Numeric(8, 2), nullable=True)
    avg_potassium = Column(Numeric(8, 2), nullable=True)
    avg_ph = Column(Numeric(4, 2), nullable=True)
    avg_organic_carbon = Column(Numeric(5, 2), nullable=True)
    
    # Data source
    data_source = Column(String(50), nullable=False)  # 'soil_card', 'satellite', 'extrapolated'
    confidence_score = Column(Numeric(3, 2), nullable=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)