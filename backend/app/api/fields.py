from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import List, Optional
from uuid import UUID
from app.schemas.field import FieldCreate, FieldUpdate, FieldResponse, FieldDetailResponse
from app.models.field import Field
from app.models.user import User
from app.api.deps import get_db, get_current_user

router = APIRouter()


def _build_field_response(field: Field, current_user: User, include_ownership: bool = True) -> dict:
    """Build field response with user information and ownership verification"""
    response_data = {
        "field_id": field.field_id,
        "user_id": field.user_id,
        "field_name": field.field_name,
        "area_ha": float(field.area_ha),
        "village": field.village,
        "mandal": field.mandal,
        "district": field.district,
        "latitude": float(field.latitude) if field.latitude else None,
        "longitude": float(field.longitude) if field.longitude else None,
        "current_crop": field.current_crop,
        "sowing_date": field.sowing_date,
        "expected_harvest_date": field.expected_harvest_date,
        "surya_number": field.surya_number,
        "created_at": field.created_at,
        "updated_at": field.updated_at,
        "user_name": field.owner.name if field.owner else "Unknown",
        "user_phone": field.owner.phone if field.owner else "Unknown",
        "user_email": field.owner.email if field.owner else None,
        "user_role": field.owner.role if field.owner else None,
    }
    
    if include_ownership:
        response_data["is_owner"] = field.user_id == current_user.user_id
    
    return response_data


@router.post("/", response_model=FieldResponse, status_code=status.HTTP_201_CREATED)
def create_field(
        field_data: FieldCreate,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Create new field for farmer with Surya number support"""
    try:
        # Validate user can create fields
        if current_user.role not in ["farmer", "admin", "officer"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only farmers, officers, and admins can create fields"
            )
        
        # Create field with proper user ownership
        new_field = Field(
            user_id=current_user.user_id,
            **field_data.model_dump()
        )

        db.add(new_field)
        db.commit()
        db.refresh(new_field)

        # Build response with complete user information
        response_data = _build_field_response(new_field, current_user)
        
        return FieldResponse(**response_data)
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating field: {str(e)}"
        )


@router.get("/", response_model=List[FieldResponse])
def get_my_fields(
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Get all fields for current user with ownership verification"""
    try:
        fields = db.query(Field).filter(Field.user_id == current_user.user_id).all()
        
        field_responses = []
        for field in fields:
            response_data = _build_field_response(field, current_user)
            field_responses.append(FieldResponse(**response_data))
        
        return field_responses
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving fields: {str(e)}"
        )


@router.get("/my-fields", response_model=List[FieldDetailResponse])
def get_my_detailed_fields(
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Get detailed field information for current user"""
    try:
        # Get all fields for current user
        fields = db.query(Field).filter(Field.user_id == current_user.user_id).all()
        total_fields = len(fields)
        
        field_responses = []
        for index, field in enumerate(fields, 1):
            response_data = _build_field_response(field, current_user)
            response_data.update({
                "total_fields_for_user": total_fields,
                "field_number_for_user": index,
                "can_edit": True,  # User can always edit their own fields
                "can_delete": True,  # User can always delete their own fields
            })
            field_responses.append(FieldDetailResponse(**response_data))
        
        return field_responses
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving detailed fields: {str(e)}"
        )


@router.get("/by-surya/{surya_number}", response_model=List[FieldResponse])
def get_fields_by_surya_number(
        surya_number: str,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Get fields by Surya number (for officers/admins or owner)"""
    try:
        # Find fields with this Surya number
        fields = db.query(Field).filter(Field.surya_number == surya_number).all()
        
        # Check permissions
        if current_user.role not in ["officer", "admin"]:
            # Regular users can only see their own fields
            fields = [field for field in fields if field.user_id == current_user.user_id]
        
        field_responses = []
        for field in fields:
            response_data = _build_field_response(field, current_user)
            field_responses.append(FieldResponse(**response_data))
        
        return field_responses
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving fields by Surya number: {str(e)}"
        )


@router.get("/all", response_model=List[FieldResponse])
def get_all_fields(
        skip: int = 0,
        limit: int = 100,
        search: Optional[str] = None,
        surya_filter: Optional[str] = None,
        crop_filter: Optional[str] = None,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Get all fields with user information (for officers/admins)"""
    try:
        # Only allow officers and admins to see all fields
        if current_user.role not in ["officer", "admin"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only officers and admins can view all fields"
            )
        
        query = db.query(Field).join(User)
        
        # Add search functionality
        if search:
            search_filter = or_(
                Field.field_name.ilike(f"%{search}%"),
                Field.village.ilike(f"%{search}%"),
                Field.mandal.ilike(f"%{search}%"),
                Field.district.ilike(f"%{search}%"),
                Field.surya_number.ilike(f"%{search}%"),
                Field.current_crop.ilike(f"%{search}%"),
                User.name.ilike(f"%{search}%"),
                User.phone.ilike(f"%{search}%")
            )
            query = query.filter(search_filter)
        
        # Add Surya number filter
        if surya_filter:
            query = query.filter(Field.surya_number.ilike(f"%{surya_filter}%"))
        
        # Add crop filter
        if crop_filter:
            query = query.filter(Field.current_crop.ilike(f"%{crop_filter}%"))
        
        fields = query.offset(skip).limit(limit).all()
        
        field_responses = []
        for field in fields:
            response_data = _build_field_response(field, current_user)
            field_responses.append(FieldResponse(**response_data))
        
        return field_responses
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving fields: {str(e)}"
        )


@router.get("/{field_id}", response_model=FieldDetailResponse)
def get_field(
        field_id: str,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Get specific field with detailed information"""
    try:
        field = db.query(Field).filter(Field.field_id == field_id).first()
        
        if not field:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Field not found"
            )
        
        # Check if user owns the field or is officer/admin
        is_owner = field.user_id == current_user.user_id
        can_view = is_owner or current_user.role in ["officer", "admin"]
        
        if not can_view:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
        
        # Get user's total fields for context
        total_fields = db.query(Field).filter(Field.user_id == field.user_id).count()
        
        # Build response
        response_data = _build_field_response(field, current_user)
        response_data.update({
            "total_fields_for_user": total_fields,
            "field_number_for_user": 1,  # Could be calculated if needed
            "can_edit": is_owner or current_user.role in ["admin"],
            "can_delete": is_owner or current_user.role == "admin",
        })
        
        return FieldDetailResponse(**response_data)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving field: {str(e)}"
        )


@router.put("/{field_id}", response_model=FieldResponse)
def update_field(
        field_id: str,
        field_update: FieldUpdate,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Update field information with ownership verification"""
    try:
        field = db.query(Field).filter(Field.field_id == field_id).first()
        
        if not field:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Field not found"
            )
        
        # Check if user owns the field or is admin
        is_owner = field.user_id == current_user.user_id
        can_edit = is_owner or current_user.role == "admin"
        
        if not can_edit:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied: Only field owners and admins can edit fields"
            )
        
        # Update field
        update_data = field_update.model_dump(exclude_unset=True)
        for field_name, value in update_data.items():
            setattr(field, field_name, value)
        
        db.commit()
        db.refresh(field)
        
        response_data = _build_field_response(field, current_user)
        
        return FieldResponse(**response_data)
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error updating field: {str(e)}"
        )


@router.delete("/{field_id}")
def delete_field(
        field_id: str,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Delete field with ownership verification"""
    try:
        field = db.query(Field).filter(Field.field_id == field_id).first()
        
        if not field:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Field not found"
            )
        
        # Check if user owns the field or is admin
        is_owner = field.user_id == current_user.user_id
        can_delete = is_owner or current_user.role == "admin"
        
        if not can_delete:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied: Only field owners and admins can delete fields"
            )
        
        db.delete(field)
        db.commit()
        
        return {"message": "Field deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting field: {str(e)}"
        )


@router.get("/owner/{user_id}", response_model=List[FieldResponse])
def get_fields_by_owner(
        user_id: str,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Get fields by owner ID (for officers/admins or owner)"""
    try:
        # Check permissions
        can_view = (current_user.user_id == user_id) or (current_user.role in ["officer", "admin"])
        
        if not can_view:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied: You can only view your own fields or need officer/admin role"
            )
        
        fields = db.query(Field).filter(Field.user_id == user_id).all()
        
        field_responses = []
        for field in fields:
            response_data = _build_field_response(field, current_user)
            field_responses.append(FieldResponse(**response_data))
        
        return field_responses
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving fields by owner: {str(e)}"
        )
