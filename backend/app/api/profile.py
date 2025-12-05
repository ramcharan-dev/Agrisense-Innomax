"""
API routes for User Profile Management
"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import List, Optional
from datetime import datetime, date
import os
import uuid

from app.database import get_db
from app.models.user import User
from app.models.field import Field
from app.models.soil_health import SoilHealthCard
from app.models.fertilizer_rec import FertilizerRecommendation
from app.models.notification import Notification
from app.api.deps import get_current_user
from app.schemas.profile import (
    UserProfileResponse, FieldSummaryResponse,
    SoilHealthCardResponse, RecommendationResponse,
    NotificationResponse
)
from app.utils.image_utils import save_upload_file
from app.ml_models.fertilizer_recommender import FertilizerRecommender
from app.utils.weather_utils import get_current_weather, get_weather_forecast
from app.utils.notification_utils import send_weather_alert, send_crop_recommendation

router = APIRouter()


@router.get("/me")
def get_user_profile(
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Get complete user profile with all related data"""
    try:
        # Get user's fields with complete details
        fields = db.query(Field).filter(Field.user_id == current_user.user_id).all()
        
        # Build complete field summaries with all details
        field_summaries = []
        for field in fields:
            field_summary = {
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
                "sowing_date": str(field.sowing_date) if field.sowing_date else None,
                "expected_harvest_date": str(field.expected_harvest_date) if field.expected_harvest_date else None,
                "surya_number": field.surya_number,
                "created_at": str(field.created_at),
                "updated_at": str(field.updated_at)
            }
            field_summaries.append(field_summary)
        
        # Build complete user profile with all details
        profile_response = {
            "user_id": current_user.user_id,
            "name": current_user.name,
            "phone": current_user.phone,
            "email": current_user.email,
            "role": current_user.role,
            "language": current_user.language,
            "village": current_user.village,
            "mandal": current_user.mandal,
            "district": current_user.district,
            "is_active": current_user.is_active,
            "created_at": str(current_user.created_at),
            "updated_at": str(current_user.updated_at),
            "total_fields": len(fields),
            "fields": field_summaries
        }
        
        return profile_response
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving user profile: {str(e)}"
        )


@router.post("/upload-soil-card", response_model=SoilHealthCardResponse)
def upload_soil_health_card(
        field_id: str,
        ph: Optional[float] = None,
        nitrogen: Optional[float] = None,
        phosphorus: Optional[float] = None,
        potassium: Optional[float] = None,
        organic_carbon: Optional[float] = None,
        soil_type: Optional[str] = None,
        test_date: Optional[date] = None,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Upload soil health card data for a field"""
    try:
        # Verify field ownership
        field = db.query(Field).filter(
            Field.field_id == field_id,
            Field.user_id == current_user.user_id
        ).first()
        
        if not field:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Field not found or access denied"
            )
        
        # Create soil health card
        soil_card = SoilHealthCard(
            field_id=field_id,
            ph=ph,
            nitrogen=nitrogen,
            phosphorus=phosphorus,
            potassium=potassium,
            organic_carbon=organic_carbon,
            soil_type=soil_type,
            test_date=test_date or date.today()
        )
        
        db.add(soil_card)
        db.commit()
        db.refresh(soil_card)
        
        # Generate fertilizer recommendation based on soil data
        try:
            recommender = FertilizerRecommender()
            recommendation = recommender.generate_recommendation(
                soil_data={
                    "ph": ph,
                    "nitrogen": nitrogen,
                    "phosphorus": phosphorus,
                    "potassium": potassium,
                    "organic_carbon": organic_carbon,
                    "soil_type": soil_type
                },
                crop_type=field.current_crop or "General",
                area_ha=float(field.area_ha)
            )
            
            # Create fertilizer recommendation
            fert_rec = FertilizerRecommendation(
                field_id=field_id,
                crop_type=field.current_crop or "General",
                n_recommendation=recommendation.get("n"),
                p_recommendation=recommendation.get("p"),
                k_recommendation=recommendation.get("k"),
                organic_recommendation=recommendation.get("organic"),
                application_schedule=recommendation.get("schedule", "Apply before sowing"),
                recommendation_date=date.today()
            )
            
            db.add(fert_rec)
            db.commit()
            
            # Create notification for new recommendation
            notification = Notification(
                user_id=current_user.user_id,
                title="New Fertilizer Recommendation",
                message=f"Based on your soil health card for {field.field_name}, we recommend: {recommendation.get('summary', 'Custom fertilizer plan')}",
                notification_type="recommendation"
            )
            db.add(notification)
            db.commit()
            
        except Exception as e:
            # Log error but don't fail the upload
            print(f"Error generating recommendation: {str(e)}")
        
        # Build response
        response_data = {
            "card_id": soil_card.card_id,
            "field_id": soil_card.field_id,
            "field_name": field.field_name,
            "ph": float(soil_card.ph) if soil_card.ph else None,
            "nitrogen": float(soil_card.nitrogen) if soil_card.nitrogen else None,
            "phosphorus": float(soil_card.phosphorus) if soil_card.phosphorus else None,
            "potassium": float(soil_card.potassium) if soil_card.potassium else None,
            "organic_carbon": float(soil_card.organic_carbon) if soil_card.organic_carbon else None,
            "soil_type": soil_card.soil_type,
            "test_date": soil_card.test_date,
            "created_at": soil_card.created_at
        }
        
        return SoilHealthCardResponse(**response_data)
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error uploading soil health card: {str(e)}"
        )




@router.get("/recommendations", response_model=List[RecommendationResponse])
def get_my_recommendations(
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Get all fertilizer recommendations for user's fields"""
    try:
        recommendations = db.query(FertilizerRecommendation).join(Field).filter(
            Field.user_id == current_user.user_id
        ).order_by(FertilizerRecommendation.created_at.desc()).all()
        
        recommendation_responses = []
        for rec in recommendations:
            rec_response = {
                "recommendation_id": rec.recommendation_id,
                "field_id": rec.field_id,
                "field_name": rec.field.field_name if rec.field else "Unknown",
                "crop_type": rec.crop_type,
                "n_recommendation": float(rec.n_recommendation) if rec.n_recommendation else None,
                "p_recommendation": float(rec.p_recommendation) if rec.p_recommendation else None,
                "k_recommendation": float(rec.k_recommendation) if rec.k_recommendation else None,
                "organic_recommendation": float(rec.organic_recommendation) if rec.organic_recommendation else None,
                "application_schedule": rec.application_schedule,
                "recommendation_date": rec.recommendation_date,
                "created_at": rec.created_at
            }
            recommendation_responses.append(rec_response)
        
        return recommendation_responses
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving recommendations: {str(e)}"
        )


@router.post("/notifications/{notification_id}/read")
def mark_notification_read(
        notification_id: str,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Mark notification as read"""
    try:
        notification = db.query(Notification).filter(
            Notification.notification_id == notification_id,
            Notification.user_id == current_user.user_id
        ).first()
        
        if not notification:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Notification not found"
            )
        
        notification.is_read = True
        db.commit()
        
        return {"message": "Notification marked as read"}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error updating notification: {str(e)}"
        )


@router.post("/weather-alerts/subscribe")
def subscribe_weather_alerts(
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Subscribe to weather alerts for user's fields"""
    try:
        # Get user's fields with location data
        fields = db.query(Field).filter(
            Field.user_id == current_user.user_id,
            Field.latitude.isnot(None),
            Field.longitude.isnot(None)
        ).all()
        
        if not fields:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No fields with location data found"
            )
        
        # Create subscription notification
        notification = Notification(
            user_id=current_user.user_id,
            title="Weather Alerts Enabled",
            message=f"Weather alerts enabled for {len(fields)} field(s). You'll receive notifications about weather conditions and recommendations.",
            notification_type="weather"
        )
        db.add(notification)
        db.commit()
        
        return {"message": f"Weather alerts enabled for {len(fields)} field(s)"}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error subscribing to weather alerts: {str(e)}"
        )
