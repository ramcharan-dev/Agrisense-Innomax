from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from datetime import date
from app.schemas.fertilizer_recommendation import FertilizerRecommendationCreate, FertilizerRecommendationResponse
from app.models.fertilizer_rec import FertilizerRecommendation
from app.models.field import Field
from app.models.soil_health import SoilHealthCard
from app.models.user import User
from app.api.deps import get_db, get_current_user
from app.services.fertilizer_engine import (
    calculate_npk_requirement,
    optimize_fertilizer_cost,
    calculate_application_schedule
)

router = APIRouter()


@router.post("/recommend", response_model=FertilizerRecommendationResponse, status_code=status.HTTP_201_CREATED)
def create_fertilizer_recommendation(
        rec_data: FertilizerRecommendationCreate,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """
    Generate fertilizer recommendation based on soil health and crop
    """

    # Verify field access
    field = db.query(Field).filter(
        Field.field_id == rec_data.field_id,
        Field.user_id == current_user.user_id
    ).first()

    if not field:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Field not found or access denied"
        )

    # Get latest soil health card
    latest_shc = db.query(SoilHealthCard).filter(
        SoilHealthCard.field_id == rec_data.field_id
    ).order_by(SoilHealthCard.test_date.desc()).first()

    if not latest_shc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No soil health card found for this field. Please add soil test data first."
        )

    # Calculate NPK requirements
    npk_req = calculate_npk_requirement(
        crop=rec_data.crop_name,
        soil_n=float(latest_shc.nitrogen_n) if latest_shc.nitrogen_n else None,
        soil_p=float(latest_shc.phosphorus_p) if latest_shc.phosphorus_p else None,
        soil_k=float(latest_shc.potassium_k) if latest_shc.potassium_k else None,
        area_ha=float(field.area_ha),
        crop_stage=rec_data.crop_stage or "full_season"
    )

    # Optimize fertilizer products
    fertilizer_products = optimize_fertilizer_cost(
        n_required=npk_req["N"],
        p_required=npk_req["P"],
        k_required=npk_req["K"]
    )

    # Calculate total cost
    total_cost = sum(p["cost"] for p in fertilizer_products)

    # Generate application schedule
    if field.sowing_date:
        split_schedule = calculate_application_schedule(
            sowing_date=field.sowing_date,
            crop=rec_data.crop_name
        )
    else:
        split_schedule = None

    # Generate advisory
    advisory_en = f"""
Fertilizer Recommendation for {rec_data.crop_name}

Required Nutrients:
- Nitrogen (N): {npk_req['N']} kg
- Phosphorus (P): {npk_req['P']} kg
- Potassium (K): {npk_req['K']} kg

Recommended Products:
""" + "\n".join([f"- {p['name']}: {p['quantity_kg']} kg (₹{p['cost']})" for p in fertilizer_products])

    advisory_en += f"\n\nTotal Cost: ₹{total_cost:.2f}"

    # Create recommendation record
    new_rec = FertilizerRecommendation(
        field_id=rec_data.field_id,
        crop_name=rec_data.crop_name,
        crop_stage=rec_data.crop_stage,
        nitrogen_required=npk_req["N"],
        phosphorus_required=npk_req["P"],
        potassium_required=npk_req["K"],
        fertilizer_products=fertilizer_products,
        total_cost=total_cost,
        split_applications=split_schedule,
        detailed_advisory=advisory_en,
        language=current_user.language
    )

    db.add(new_rec)
    db.commit()
    db.refresh(new_rec)

    return new_rec


@router.get("/field/{field_id}", response_model=List[FertilizerRecommendationResponse])
def get_field_recommendations(
        field_id: UUID,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Get all fertilizer recommendations for a field"""

    # Verify field access
    field = db.query(Field).filter(
        Field.field_id == field_id,
        Field.user_id == current_user.user_id
    ).first()

    if not field:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Field not found or access denied"
        )

    recommendations = db.query(FertilizerRecommendation).filter(
        FertilizerRecommendation.field_id == field_id
    ).order_by(FertilizerRecommendation.created_at.desc()).all()

    return recommendations


@router.get("/{rec_id}", response_model=FertilizerRecommendationResponse)
def get_recommendation_details(
        rec_id: UUID,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Get specific recommendation details"""

    rec = db.query(FertilizerRecommendation).filter(
        FertilizerRecommendation.rec_id == rec_id
    ).first()

    if not rec:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recommendation not found"
        )

    # Verify field access
    field = db.query(Field).filter(
        Field.field_id == rec.field_id,
        Field.user_id == current_user.user_id
    ).first()

    if not field:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    return rec