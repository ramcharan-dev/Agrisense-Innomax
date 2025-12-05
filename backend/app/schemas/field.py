from pydantic import BaseModel, Field
from typing import Optional
from datetime import date, datetime
from uuid import UUID
from decimal import Decimal

class FieldBase(BaseModel):
    field_name: str = Field(..., min_length=2, max_length=100, description="Field name")
    area_ha: float = Field(..., gt=0, description="Area in hectares")
    village: str = Field(..., min_length=1, description="Village name")
    mandal: str = Field(..., min_length=1, description="Mandal name")
    district: str = Field(..., min_length=1, description="District name")
    latitude: Optional[float] = Field(None, ge=-90, le=90, description="Latitude")
    longitude: Optional[float] = Field(None, ge=-180, le=180, description="Longitude")
    current_crop: Optional[str] = Field(None, max_length=50, description="Current crop")
    sowing_date: Optional[date] = Field(None, description="Sowing date")
    expected_harvest_date: Optional[date] = Field(None, description="Expected harvest date")
    surya_number: Optional[str] = Field(None, max_length=20, description="Surya/farmer identification number")

class FieldCreate(FieldBase):
    pass

class FieldUpdate(BaseModel):
    field_name: Optional[str] = Field(None, min_length=2, max_length=100)
    current_crop: Optional[str] = Field(None, max_length=50)
    sowing_date: Optional[date] = None
    expected_harvest_date: Optional[date] = None
    surya_number: Optional[str] = Field(None, max_length=20)

class FieldResponse(FieldBase):
    field_id: str
    user_id: str
    created_at: datetime
    updated_at: datetime
    # Include complete user information for identification
    user_name: Optional[str] = None
    user_phone: Optional[str] = None
    user_email: Optional[str] = None
    user_role: Optional[str] = None
    # Field ownership verification
    is_owner: bool = False

    class Config:
        from_attributes = True

class FieldDetailResponse(FieldResponse):
    """Detailed field information with ownership verification"""
    total_fields_for_user: int = 0
    field_number_for_user: int = 0  # Which field number this is for the user
    can_edit: bool = False
    can_delete: bool = False