from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID, uuid4
from datetime import date
from decimal import Decimal
from app.schemas.soil_health import SoilHealthCardCreate, SoilHealthCardResponse
from app.models.soil_health import SoilHealthCard
from app.models.field import Field
from app.models.user import User
from app.api.deps import get_db, get_current_user, get_optional_user

router = APIRouter()


# Handle both /api/soil-health and /api/soil-health/ by using the same function
def _create_soil_health_card_impl(
        shc_data: SoilHealthCardCreate,
        db: Session,
        current_user: Optional[User]
):
    """Add soil health card data for a field (supports guest mode)"""
    
    # Handle guest mode: if no user, use guest defaults
    is_guest = current_user is None
    
    # Prepare data with defaults for guest mode (do this first)
    shc_dict = shc_data.model_dump(exclude={'field_id'})
    
    # Set defaults for guest mode
    if is_guest:
        shc_dict['land_parcel_id'] = shc_dict.get('land_parcel_id') or 'guest-parcel-001'
        shc_dict['district'] = shc_dict.get('district') or 'Guest District'
        shc_dict['mandal'] = shc_dict.get('mandal') or 'Guest Mandal'
        shc_dict['village'] = shc_dict.get('village') or 'Guest Village'
        shc_dict['test_date'] = shc_dict.get('test_date') or date.today()
    
    # Ensure required fields are present
    if not shc_dict.get('land_parcel_id'):
        shc_dict['land_parcel_id'] = 'guest-parcel-001'
    if not shc_dict.get('district'):
        shc_dict['district'] = 'Guest District'
    if not shc_dict.get('mandal'):
        shc_dict['mandal'] = 'Guest Mandal'
    if not shc_dict.get('village'):
        shc_dict['village'] = 'Guest Village'
    if not shc_dict.get('test_date'):
        shc_dict['test_date'] = date.today()
    
    # Generate field_id if not provided (for guest mode)
    # Convert to UUID if it's a string
    field_id = shc_data.field_id
    if not field_id:
        field_id = uuid4()
    elif isinstance(field_id, str):
        try:
            field_id = UUID(field_id)
        except ValueError:
            # If invalid UUID format, generate a new one
            field_id = uuid4()
    
    # For authenticated users, verify field belongs to user
    if not is_guest:
        field = db.query(Field).filter(
            Field.field_id == str(field_id),
            Field.user_id == current_user.user_id
        ).first()

        if not field:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Field not found or access denied"
            )
    else:
        # For guest mode, create a temporary field if it doesn't exist
        # This is needed because field_id has a foreign key constraint
        field = db.query(Field).filter(Field.field_id == str(field_id)).first()
        if not field:
            # Get or create a guest user
            guest_user = db.query(User).filter(User.phone == 'guest@system').first()
            if not guest_user:
                from app.core.security import get_password_hash
                from app.models.user import UserRole
                guest_user = User(
                    user_id=str(uuid4()),
                    phone='guest@system',
                    name='Guest User',
                    hashed_password=get_password_hash('guest'),
                    role=UserRole.FARMER,  # Use FARMER role as guest
                    district=shc_dict.get('district', 'Guest District'),
                    mandal=shc_dict.get('mandal', 'Guest Mandal'),
                    village=shc_dict.get('village', 'Guest Village'),
                    is_active=True
                )
                db.add(guest_user)
                db.commit()
                db.refresh(guest_user)
            
            # Create a guest field record
            guest_field = Field(
                field_id=str(field_id),
                user_id=guest_user.user_id,
                field_name=f"Guest Field - {shc_dict.get('land_parcel_id', 'guest-parcel-001')}",
                district=shc_dict.get('district', 'Guest District'),
                mandal=shc_dict.get('mandal', 'Guest Mandal'),
                village=shc_dict.get('village', 'Guest Village'),
                current_crop='Rice',  # Default crop
                area_ha=1.0  # Default area in hectares
            )
            db.add(guest_field)
            db.commit()
    
    # Convert string numbers to Decimal if needed (for lenient input)
    numeric_fields = ['nitrogen_n', 'phosphorus_p', 'potassium_k', 'zinc_zn', 'iron_fe', 
                      'ph', 'organic_carbon', 'sulphur_s', 'calcium_ca', 'magnesium_mg',
                      'boron_b', 'manganese_mn', 'copper_cu', 'ec', 'ndvi']
    for field in numeric_fields:
        if field in shc_dict and shc_dict[field] is not None:
            if isinstance(shc_dict[field], str):
                try:
                    shc_dict[field] = Decimal(shc_dict[field])
                except (ValueError, TypeError):
                    shc_dict[field] = None
    
    # Create the soil health card
    new_shc = SoilHealthCard(
        field_id=field_id,
        **shc_dict
    )

    db.add(new_shc)
    db.commit()
    db.refresh(new_shc)

    return new_shc


# Register route with trailing slash - FastAPI with prefix="/api/soil-health" and route="/" creates /api/soil-health/
# IMPORTANT: This route must be defined BEFORE the /{shc_id} route to avoid route conflicts
@router.post("/", response_model=SoilHealthCardResponse, status_code=status.HTTP_201_CREATED)
def create_soil_health_card(
        shc_data: SoilHealthCardCreate,
        db: Session = Depends(get_db),
        current_user: Optional[User] = Depends(get_optional_user)
):
    """Add soil health card data for a field (supports guest mode)"""
    return _create_soil_health_card_impl(shc_data, db, current_user)


@router.get("/field/{field_id}", response_model=List[SoilHealthCardResponse])
def get_field_soil_health_cards(
        field_id: UUID,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Get all soil health cards for a field"""

    # Verify field belongs to user
    field = db.query(Field).filter(
        Field.field_id == field_id,
        Field.user_id == current_user.user_id
    ).first()

    if not field:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Field not found or access denied"
        )

    shc_records = db.query(SoilHealthCard).filter(
        SoilHealthCard.field_id == field_id
    ).order_by(SoilHealthCard.test_date.desc()).all()

    return shc_records


@router.get("/{shc_id}", response_model=SoilHealthCardResponse)
def get_soil_health_card(
        shc_id: UUID,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Get specific soil health card"""

    shc = db.query(SoilHealthCard).filter(SoilHealthCard.shc_id == shc_id).first()

    if not shc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Soil health card not found"
        )

    # Verify field belongs to user
    field = db.query(Field).filter(
        Field.field_id == shc.field_id,
        Field.user_id == current_user.user_id
    ).first()

    if not field:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    return shc
