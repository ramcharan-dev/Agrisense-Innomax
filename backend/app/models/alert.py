from sqlalchemy import Column, String, Integer, DateTime, Text, Enum
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid
import enum
from app.database import Base


class AlertType(str, enum.Enum):
    DISEASE = "disease"
    WEATHER = "weather"
    NUTRIENT = "nutrient"
    PEST = "pest"
    GENERAL = "general"


class Alert(Base):
    __tablename__ = "alerts"

    alert_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Target Area
    district = Column(String(100), nullable=True)
    mandal = Column(String(100), nullable=True)
    village = Column(String(100), nullable=True)

    # Alert Info
    alert_type = Column(Enum(AlertType), nullable=False)
    title = Column(String(200), nullable=False)
    message = Column(Text, nullable=False)
    message_telugu = Column(Text, nullable=True)

    # Severity
    severity = Column(String(20), default="medium")  # low, medium, high, critical

    # Delivery
    recipients_count = Column(Integer, default=0)
    sent_via = Column(String(50), nullable=True)  # sms, whatsapp, push

    # Metadata
    sent_at = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)