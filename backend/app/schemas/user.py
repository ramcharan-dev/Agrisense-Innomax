from pydantic import BaseModel, Field, EmailStr
from typing import Optional
from datetime import datetime
from uuid import UUID

class UserBase(BaseModel):
    phone: str = Field(..., min_length=10, max_length=15, description="Phone number")
    name: str = Field(..., min_length=2, max_length=100, description="Full name")
    email: Optional[str] = Field(None, description="Email address")
    language: str = Field(default="te", pattern="^(te|en)$", description="Language code")
    village: Optional[str] = Field(None, max_length=100, description="Village name")
    mandal: Optional[str] = Field(None, max_length=100, description="Mandal name")
    district: Optional[str] = Field(None, max_length=100, description="District name")

class UserCreate(UserBase):
    password: str = Field(..., min_length=6, description="Password (min 6 characters)")
    role: str = Field(default="farmer", pattern="^(farmer|officer|admin)$", description="User role")

class UserLogin(BaseModel):
    phone: str = Field(..., min_length=10, description="Phone number")
    password: str = Field(..., min_length=1, description="Password")

class UserResponse(UserBase):
    user_id: str
    role: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse