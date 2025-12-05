from sqlalchemy import Column, String, Numeric, Date, DateTime, ForeignKey, Text, Boolean, Integer, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from app.database import Base


class FertilizerRecommendation(Base):
    __tablename__ = "fertilizer_recommendations"

    rec_id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    field_id = Column(String(36), ForeignKey("fields.field_id", ondelete="CASCADE"), nullable=False)
    
    # Farmer and Land Info
    farmer_id = Column(String(100), nullable=False, index=True)
    land_parcel_id = Column(String(100), nullable=False, index=True)

    # Crop Info
    crop_name = Column(String(100), nullable=False)
    crop_variety = Column(String(100), nullable=True)
    sowing_date = Column(Date, nullable=False)
    expected_harvest_date = Column(Date, nullable=True)
    area_acres = Column(Numeric(8, 2), nullable=False)
    crop_stage = Column(String(50), nullable=True)  # germination, vegetative, flowering, maturity
    crop_stage_confidence = Column(Numeric(3, 2), nullable=True)
    
    # Season
    season = Column(String(20), nullable=False)  # Rabi, Kharif

    # NPK Requirements (kg/acre)
    nitrogen_kg = Column(Numeric(8, 2), nullable=False)
    phosphorus_kg = Column(Numeric(8, 2), nullable=False)
    potassium_kg = Column(Numeric(8, 2), nullable=False)

    # Secondary Nutrients (kg/acre)
    calcium_kg = Column(Numeric(8, 2), nullable=True)
    magnesium_kg = Column(Numeric(8, 2), nullable=True)
    sulphur_kg = Column(Numeric(8, 2), nullable=True)

    # Micronutrient Requirements (grams/acre)
    iron_g = Column(Numeric(8, 2), nullable=True)
    manganese_g = Column(Numeric(8, 2), nullable=True)
    zinc_g = Column(Numeric(8, 2), nullable=True)
    boron_g = Column(Numeric(8, 2), nullable=True)
    copper_g = Column(Numeric(8, 2), nullable=True)

    # Fertilizer Products (optimized)
    fertilizer_products = Column(JSON, nullable=False)
    # Example: [{"name": "Urea", "quantity_kg": 100, "cost": 600, "npk": "46-0-0"}]

    total_cost = Column(Numeric(10, 2), nullable=True)

    # Application Schedule
    application_method = Column(String(100), nullable=True)  # Broadcasting, Drip, Foliar
    application_timing = Column(JSON, nullable=True)  # Split doses
    estimated_cost = Column(Numeric(10, 2), nullable=True)

    # AI Model Info
    model_version = Column(String(50), nullable=True)
    confidence_score = Column(Numeric(3, 2), nullable=True)
    
    # ZREAC Baseline comparison
    zreac_baseline = Column(JSON, nullable=True)
    ai_vs_zreac_improvement = Column(Numeric(5, 2), nullable=True)  # percentage improvement

    # Weather Context
    weather_conditions = Column(JSON, nullable=True)
    weather_adjustments = Column(JSON, nullable=True)
    
    # Satellite Context
    ndvi = Column(Numeric(5, 4), nullable=True)
    satellite_fertility_index = Column(Numeric(5, 2), nullable=True)

    # Advisory
    detailed_advisory = Column(Text, nullable=True)
    language = Column(String(10), default="en")
    
    # Economic Impact
    cost_benefit_analysis = Column(JSON, nullable=True)
    yield_prediction = Column(Numeric(8, 2), nullable=True)  # quintals per acre
    roi_percentage = Column(Numeric(5, 2), nullable=True)

    # Status
    status = Column(String(20), default="pending")  # pending, accepted, applied, completed
    is_applied = Column(Boolean, default=False)
    applied_date = Column(Date, nullable=True)
    farmer_feedback = Column(Text, nullable=True)
    actual_yield = Column(Numeric(8, 2), nullable=True)  # for validation

    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    field = relationship("Field", back_populates="fertilizer_recommendations")


class DiseaseDetection(Base):
    __tablename__ = "disease_detections"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    farmer_id = Column(String(100), nullable=False, index=True)
    land_parcel_id = Column(String(100), nullable=False)
    field_id = Column(String(36), ForeignKey("fields.field_id", ondelete="CASCADE"), nullable=False)

    # Image Details
    image_path = Column(String(500), nullable=False)
    image_date = Column(DateTime, nullable=False)
    
    # Detection Results
    disease_detected = Column(String(100), nullable=True)
    confidence_score = Column(Numeric(3, 2), nullable=True)
    is_nutrient_deficiency = Column(Integer, default=0)
    
    # Alternative predictions
    top_predictions = Column(JSON, nullable=True)  # [{"disease": "leaf_blast", "confidence": 0.85}]

    # Recommendations
    treatment_recommendation = Column(JSON, nullable=True)
    fertilizer_correction = Column(JSON, nullable=True)
    
    # Follow-up
    follow_up_required = Column(Boolean, default=False)
    follow_up_date = Column(Date, nullable=True)
    resolved = Column(Boolean, default=False)

    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    field = relationship("Field", back_populates="disease_detections")


class CropStageDetection(Base):
    __tablename__ = "crop_stage_detections"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    farmer_id = Column(String(100), nullable=False, index=True)
    land_parcel_id = Column(String(100), nullable=False)
    field_id = Column(String(36), ForeignKey("fields.field_id", ondelete="CASCADE"), nullable=False)

    # Image Details
    image_path = Column(String(500), nullable=False)
    image_date = Column(DateTime, nullable=False)
    
    # Detection Results
    detected_stage = Column(String(50), nullable=False)  # germination, vegetative, flowering, maturity
    confidence_score = Column(Numeric(3, 2), nullable=False)
    
    # Days after sowing calculation
    days_after_sowing = Column(Integer, nullable=True)
    
    # Expected vs Actual
    expected_stage = Column(String(50), nullable=True)
    stage_deviation_days = Column(Integer, nullable=True)
    
    # All predictions
    all_predictions = Column(JSON, nullable=True)  # {"germination": 0.1, "vegetative": 0.8, ...}

    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    field = relationship("Field", back_populates="crop_stage_detections")