from sqlalchemy import Column, String, Numeric, Date, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from app.database import Base


class Field(Base):
    __tablename__ = "fields"

    field_id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False)
    field_name = Column(String(100), nullable=False)

    # Location
    geometry = Column(Text, nullable=True)  # Store as JSON or WKT string
    latitude = Column(Numeric(10, 7), nullable=True)
    longitude = Column(Numeric(10, 7), nullable=True)
    area_ha = Column(Numeric(10, 2), nullable=False)  # Area in hectares

    # Administrative
    village = Column(String(100), nullable=False)
    mandal = Column(String(100), nullable=False)
    district = Column(String(100), nullable=False)

    # Crop Info
    current_crop = Column(String(50), nullable=True)
    sowing_date = Column(Date, nullable=True)
    expected_harvest_date = Column(Date, nullable=True)

    # Farmer Identification
    surya_number = Column(String(20), nullable=True, comment="Surya/farmer identification number")

    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    owner = relationship("User", back_populates="fields")
    soil_health_cards = relationship("SoilHealthCard", back_populates="field", cascade="all, delete-orphan")
    fertilizer_recommendations = relationship("FertilizerRecommendation", back_populates="field",
                                              cascade="all, delete-orphan")
    disease_detections = relationship("DiseaseDetection", back_populates="field", cascade="all, delete-orphan")
    crop_stage_detections = relationship("CropStageDetection", back_populates="field", cascade="all, delete-orphan")