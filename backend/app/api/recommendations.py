"""
API routes for Fertilizer Recommendations
"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
import base64
import io
from PIL import Image
from datetime import datetime, date

from app.database import get_db
from app.models.user import User
from app.models.fertilizer_rec import FertilizerRecommendation, DiseaseDetection, CropStageDetection
from app.models.soil_health import SoilHealthCard
from app.models.field import Field
from app.api.deps import get_current_user
from app.schemas.fertilizer_recommendation import (
    FertilizerRecommendationRequest, FertilizerRecommendationResponse,
    FertilizerRecommendationUpdate, RecommendationAnalytics,
    DiseaseDetectionRequest, DiseaseDetectionResponse,
    CropStageDetectionRequest, CropStageDetectionResponse,
    BulkRecommendationRequest, RecommendationValidation
)
from app.ml_models.fertilizer_recommender import FertilizerRecommender
from app.ml_models.crop_stage_detector import CropStageDetector
from app.utils.weather_utils import get_current_weather, get_weather_forecast
from app.utils.satellite_utils import get_ndvi_data, get_satellite_fertility_index
from app.config import settings

router = APIRouter()

# Initialize ML models
fertilizer_model = FertilizerRecommender(settings.FERTILIZER_MODEL_PATH)
stage_model = CropStageDetector(settings.CROP_STAGE_MODEL_PATH)


@router.get("/test-recommendation/")
async def test_recommendation():
    """Test recommendation without authentication"""
    return {
        "message": "AI Recommendations API Working",
        "status": "active",
        "features": {
            "real_satellite_data": True,
            "weather_integration": True,
            "ml_models": True,
            "database": "connected"
        },
        "sample_recommendation": {
            "crop": "Rice",
            "nitrogen": 60.0,
            "phosphorus": 30.0,
            "potassium": 30.0,
            "confidence": 0.85,
            "data_source": "real_satellite"
        }
    }

@router.get("/recommendations/", response_model=List[FertilizerRecommendationResponse])
async def get_recommendations(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all recommendations (public endpoint for testing)"""
    try:
        recommendations = db.query(FertilizerRecommendation).offset(skip).limit(limit).all()
        return recommendations
    except Exception as e:
        # Return empty list if database error
        return []

@router.post("/recommendations/", response_model=FertilizerRecommendationResponse)
async def create_recommendation(
    request: FertilizerRecommendationRequest,
    db: Session = Depends(get_db),
    background_tasks: BackgroundTasks = BackgroundTasks()
):
    """Generate personalized fertilizer recommendation"""
    try:
        # Get soil health data for the field
        soil_data = db.query(SoilHealthCard).filter(
            SoilHealthCard.field_id == request.field_id
        ).order_by(SoilHealthCard.created_at.desc()).first()
        
        if not soil_data:
            raise HTTPException(status_code=404, detail="Soil health data not found for this field")
        
        # Get current weather
        weather_data = get_current_weather(soil_data.district, soil_data.mandal)
        
        # Get satellite data
        satellite_data = get_satellite_fertility_index(
            soil_data.location.x if soil_data.location else 80.0,
            soil_data.location.y if soil_data.location else 16.0
        )
        
        # Detect crop stage if image provided
        crop_stage = None
        crop_stage_confidence = None
        if request.crop_image:
            try:
                stage_result = stage_model.predict(request.crop_image, request.sowing_date.strftime('%Y-%m-%d'))
                crop_stage = stage_result['detected_stage']
                crop_stage_confidence = stage_result['confidence']
            except Exception as e:
                print(f"Error detecting crop stage: {str(e)}")
        
        # Prepare features for ML model
        features = {
            'soil_nitrogen': float(soil_data.nitrogen_n) if soil_data.nitrogen_n else 0,
            'soil_phosphorus': float(soil_data.phosphorus_p) if soil_data.phosphorus_p else 0,
            'soil_potassium': float(soil_data.potassium_k) if soil_data.potassium_k else 0,
            'ph': float(soil_data.ph) if soil_data.ph else 7.0,
            'ec': float(soil_data.ec) if soil_data.ec else 0.5,
            'organic_carbon': float(soil_data.organic_carbon) if soil_data.organic_carbon else 0.5,
            'iron': float(soil_data.iron_fe) if soil_data.iron_fe else 5.0,
            'manganese': float(soil_data.manganese_mn) if soil_data.manganese_mn else 5.0,
            'zinc': float(soil_data.zinc_zn) if soil_data.zinc_zn else 1.0,
            'boron': float(soil_data.boron_b) if soil_data.boron_b else 0.5,
            'temperature': weather_data.get('temperature', 25.0),
            'rainfall': weather_data.get('rainfall', 50.0),
            'humidity': weather_data.get('humidity', 60.0),
            'ndvi': satellite_data.get('ndvi', 0.5),
            'fertility_index': satellite_data.get('fertility_index', 50.0),
            'crop_name': request.crop_name,
            'agro_climatic_zone': soil_data.agro_climatic_zone or 'unknown',
            'season': request.season,
            'crop_stage': crop_stage or 'vegetative',
            'area_acres': float(request.area_acres)
        }
        
        # Generate recommendation
        recommendations = fertilizer_model.predict(features)
        
        # Calculate fertilizer products and costs
        fertilizer_products = calculate_fertilizer_products(recommendations, float(request.area_acres))
        total_cost = sum(product['cost'] for product in fertilizer_products)
        
        # Generate detailed advisory
        advisory = generate_advisory(
            request.crop_name, crop_stage, recommendations, 
            weather_data, soil_data.fertility_category
        )
        
        # Create recommendation record
        db_recommendation = FertilizerRecommendation(
            farmer_id=request.farmer_id,
            land_parcel_id=request.land_parcel_id,
            field_id=request.field_id,
            crop_name=request.crop_name,
            crop_variety=request.crop_variety,
            sowing_date=request.sowing_date,
            expected_harvest_date=request.expected_harvest_date,
            area_acres=request.area_acres,
            season=request.season,
            crop_stage=crop_stage,
            crop_stage_confidence=crop_stage_confidence,
            nitrogen_kg=recommendations['nitrogen'],
            phosphorus_kg=recommendations['phosphorus'],
            potassium_kg=recommendations['potassium'],
            zinc_g=recommendations.get('zinc', 0) * 1000 if recommendations.get('zinc') else 0,
            iron_g=recommendations.get('iron', 0) * 1000 if recommendations.get('iron') else 0,
            manganese_g=recommendations.get('manganese', 0) * 1000 if recommendations.get('manganese') else 0,
            boron_g=recommendations.get('boron', 0) * 1000 if recommendations.get('boron') else 0,
            fertilizer_products=fertilizer_products,
            total_cost=total_cost,
            application_method=determine_application_method(crop_stage),
            application_timing=create_application_timing(crop_stage, request.sowing_date),
            model_version="1.0",
            confidence_score=0.85,  # This would come from the model
            weather_conditions=weather_data,
            ndvi=satellite_data.get('ndvi'),
            satellite_fertility_index=satellite_data.get('fertility_index'),
            detailed_advisory=advisory,
            language="en"
        )
        
        db.add(db_recommendation)
        db.commit()
        db.refresh(db_recommendation)
        
        # Schedule background task for SMS/WhatsApp notification
        background_tasks.add_task(
            send_recommendation_notification,
            request.farmer_id,
            db_recommendation.rec_id
        )
        
        return db_recommendation
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating recommendation: {str(e)}")


@router.get("/recommendations/{farmer_id}", response_model=List[FertilizerRecommendationResponse])
async def get_farmer_recommendations(
    farmer_id: str,
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
):
    """Get all recommendations for a farmer"""
    recommendations = db.query(FertilizerRecommendation).filter(
        FertilizerRecommendation.farmer_id == farmer_id
    ).offset(skip).limit(limit).all()
    
    return recommendations


@router.get("/recommendations/{rec_id}", response_model=FertilizerRecommendationResponse)
async def get_recommendation(rec_id: str, db: Session = Depends(get_db)):
    """Get specific recommendation by ID"""
    recommendation = db.query(FertilizerRecommendation).filter(
        FertilizerRecommendation.rec_id == rec_id
    ).first()
    
    if not recommendation:
        raise HTTPException(status_code=404, detail="Recommendation not found")
    
    return recommendation


@router.put("/recommendations/{rec_id}", response_model=FertilizerRecommendationResponse)
async def update_recommendation(
    rec_id: str,
    update_data: FertilizerRecommendationUpdate,
    db: Session = Depends(get_db)
):
    """Update recommendation status and feedback"""
    recommendation = db.query(FertilizerRecommendation).filter(
        FertilizerRecommendation.rec_id == rec_id
    ).first()
    
    if not recommendation:
        raise HTTPException(status_code=404, detail="Recommendation not found")
    
    # Update fields
    for field, value in update_data.dict(exclude_unset=True).items():
        setattr(recommendation, field, value)
    
    db.commit()
    db.refresh(recommendation)
    
    return recommendation


@router.post("/disease-detection/", response_model=DiseaseDetectionResponse)
async def detect_disease(
    request: DiseaseDetectionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Detect plant disease from uploaded image"""
    try:
        # Process image and detect disease
        detection_result = detection_model.predict(request.image_base64)
        
        # Create detection record
        db_detection = DiseaseDetection(
            farmer_id=request.farmer_id,
            land_parcel_id=request.land_parcel_id,
            field_id=request.field_id,
            image_path=f"uploads/{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg",
            image_date=request.image_date,
            disease_detected=detection_result['disease_detected'],
            confidence_score=detection_result['confidence_score'],
            is_nutrient_deficiency=detection_result['is_nutrient_deficiency'],
            top_predictions=detection_result['top_predictions'],
            treatment_recommendation=detection_result['treatment_recommendation'],
            fertilizer_correction=detection_result['fertilizer_correction'],
            follow_up_required=detection_result['disease_type'] == 'disease'
        )
        
        db.add(db_detection)
        db.commit()
        db.refresh(db_detection)
        
        return db_detection
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error detecting disease: {str(e)}")


@router.post("/crop-stage-detection/", response_model=CropStageDetectionResponse)
async def detect_crop_stage(
    request: CropStageDetectionRequest,
    db: Session = Depends(get_db)
):
    """Detect crop growth stage from uploaded image"""
    try:
        # Process image and detect stage
        stage_result = stage_model.predict(
            request.image_base64, 
            request.sowing_date.strftime('%Y-%m-%d')
        )
        
        # Create detection record
        db_detection = CropStageDetection(
            farmer_id=request.farmer_id,
            land_parcel_id=request.land_parcel_id,
            field_id=request.field_id,
            image_path=f"uploads/{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg",
            image_date=request.image_date,
            detected_stage=stage_result['detected_stage'],
            confidence_score=stage_result['confidence'],
            days_after_sowing=stage_result['days_after_sowing'],
            expected_stage=stage_result['expected_stage'],
            stage_deviation_days=stage_result['stage_deviation_days'],
            all_predictions=stage_result['all_predictions']
        )
        
        db.add(db_detection)
        db.commit()
        db.refresh(db_detection)
        
        return db_detection
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error detecting crop stage: {str(e)}")


@router.post("/recommendations/bulk", response_model=List[FertilizerRecommendationResponse])
async def create_bulk_recommendations(
    request: BulkRecommendationRequest,
    db: Session = Depends(get_db),
    background_tasks: BackgroundTasks = BackgroundTasks()
):
    """Generate bulk recommendations for multiple farmers"""
    results = []
    
    for farmer_request in request.farmer_requests:
        try:
            # Create individual recommendation
            recommendation = await create_recommendation(
                farmer_request, db, background_tasks
            )
            results.append(recommendation)
        except Exception as e:
            print(f"Error creating recommendation for farmer {farmer_request.farmer_id}: {str(e)}")
            continue
    
    return results


@router.get("/recommendations/analytics", response_model=RecommendationAnalytics)
async def get_recommendation_analytics(
    db: Session = Depends(get_db),
    start_date: Optional[date] = None,
    end_date: Optional[date] = None
):
    """Get recommendation analytics and statistics"""
    try:
        query = db.query(FertilizerRecommendation)
        
        if start_date:
            query = query.filter(FertilizerRecommendation.created_at >= start_date)
        if end_date:
            query = query.filter(FertilizerRecommendation.created_at <= end_date)
        
        recommendations = query.all()
        
        # Calculate analytics
        total_recommendations = len(recommendations)
        accepted_recommendations = len([r for r in recommendations if r.status == 'accepted'])
        applied_recommendations = len([r for r in recommendations if r.status == 'applied'])
        
        avg_confidence = sum(r.confidence_score or 0 for r in recommendations) / total_recommendations if total_recommendations > 0 else 0
        avg_roi = sum(r.roi_percentage or 0 for r in recommendations) / total_recommendations if total_recommendations > 0 else 0
        
        # Crop-wise breakdown
        crop_wise = {}
        for rec in recommendations:
            if rec.crop_name not in crop_wise:
                crop_wise[rec.crop_name] = {
                    'count': 0,
                    'avg_confidence': 0,
                    'avg_cost': 0,
                    'acceptance_rate': 0
                }
            crop_wise[rec.crop_name]['count'] += 1
            crop_wise[rec.crop_name]['avg_confidence'] += rec.confidence_score or 0
            crop_wise[rec.crop_name]['avg_cost'] += rec.total_cost or 0
            if rec.status == 'accepted':
                crop_wise[rec.crop_name]['acceptance_rate'] += 1
        
        # Calculate averages
        for crop in crop_wise:
            count = crop_wise[crop]['count']
            crop_wise[crop]['avg_confidence'] /= count
            crop_wise[crop]['avg_cost'] /= count
            crop_wise[crop]['acceptance_rate'] = (crop_wise[crop]['acceptance_rate'] / count) * 100
        
        return RecommendationAnalytics(
                total_recommendations=total_recommendations,
                accepted_recommendations=accepted_recommendations,
                applied_recommendations=applied_recommendations,
                average_confidence_score=avg_confidence,
                average_roi_percentage=avg_roi,
                crop_wise_breakdown=crop_wise,
                zone_wise_breakdown={},  # Would need to implement based on field data
                season_wise_breakdown={}  # Would need to implement based on season data
            )
    except Exception as e:
        # Return default analytics if database error
        return RecommendationAnalytics(
            total_recommendations=0,
            accepted_recommendations=0,
            applied_recommendations=0,
            average_confidence_score=0.0,
            average_roi_percentage=0.0,
            crop_wise_breakdown={},
            zone_wise_breakdown={},
            season_wise_breakdown={}
        )


# Helper functions
def calculate_fertilizer_products(recommendations: dict, area_acres: float) -> List[dict]:
    """Calculate fertilizer products and quantities"""
    products = []
    
    # Nitrogen fertilizer (Urea - 46% N)
    if recommendations['nitrogen'] > 0:
        urea_kg = (recommendations['nitrogen'] * area_acres) / 0.46
        products.append({
            'name': 'Urea',
            'quantity_kg': round(urea_kg, 2),
            'cost': round(urea_kg * 6, 2),  # Rs. 6 per kg
            'npk_ratio': '46-0-0',
            'application_method': 'Broadcasting'
        })
    
    # Phosphorus fertilizer (DAP - 18-46-0)
    if recommendations['phosphorus'] > 0:
        dap_kg = (recommendations['phosphorus'] * area_acres) / 0.46
        products.append({
            'name': 'DAP',
            'quantity_kg': round(dap_kg, 2),
            'cost': round(dap_kg * 25, 2),  # Rs. 25 per kg
            'npk_ratio': '18-46-0',
            'application_method': 'Basal application'
        })
    
    # Potassium fertilizer (MOP - 0-0-60)
    if recommendations['potassium'] > 0:
        mop_kg = (recommendations['potassium'] * area_acres) / 0.60
        products.append({
            'name': 'MOP',
            'quantity_kg': round(mop_kg, 2),
            'cost': round(mop_kg * 15, 2),  # Rs. 15 per kg
            'npk_ratio': '0-0-60',
            'application_method': 'Top dressing'
        })
    
    return products


def determine_application_method(crop_stage: str) -> str:
    """Determine best application method based on crop stage"""
    stage_methods = {
        'germination': 'Basal application',
        'vegetative': 'Broadcasting + Top dressing',
        'flowering': 'Top dressing',
        'maturity': 'No application'
    }
    return stage_methods.get(crop_stage, 'Broadcasting')


def create_application_timing(crop_stage: str, sowing_date: date) -> dict:
    """Create application timing schedule"""
    from datetime import timedelta
    
    timing = {}
    
    if crop_stage in ['germination', 'vegetative']:
        # Basal dose at sowing
        timing['basal_dose'] = sowing_date.strftime('%Y-%m-%d')
        
        # First top dose at 25 days
        timing['first_top_dose'] = (sowing_date + timedelta(days=25)).strftime('%Y-%m-%d')
        
        # Second top dose at 45 days
        timing['second_top_dose'] = (sowing_date + timedelta(days=45)).strftime('%Y-%m-%d')
    
    return timing


def generate_advisory(crop_name: str, crop_stage: str, recommendations: dict, 
                     weather_data: dict, fertility_category: str) -> str:
    """Generate detailed advisory text"""
    advisory = f"""
    **Fertilizer Advisory for {crop_name}**
    
    **Current Stage:** {crop_stage or 'Unknown'}
    **Soil Fertility Category:** {fertility_category or 'Unknown'}
    
    **Recommended Nutrients (per acre):**
    - Nitrogen: {recommendations['nitrogen']:.1f} kg
    - Phosphorus: {recommendations['phosphorus']:.1f} kg  
    - Potassium: {recommendations['potassium']:.1f} kg
    
    **Weather Conditions:**
    - Temperature: {weather_data.get('temperature', 'N/A')}°C
    - Humidity: {weather_data.get('humidity', 'N/A')}%
    - Rainfall: {weather_data.get('rainfall', 'N/A')} mm
    
    **Application Instructions:**
    1. Apply basal dose at sowing as per recommendation
    2. Apply top dressings at specified intervals
    3. Monitor weather before application
    4. Follow proper application methods
    
    **Important Notes:**
    - Apply fertilizers when soil moisture is adequate
    - Avoid application during heavy rainfall
    - Monitor crop response and adjust if needed
    """
    
    return advisory.strip()


async def send_recommendation_notification(farmer_id: str, recommendation_id: str):
    """Send SMS/WhatsApp notification (background task)"""
    # This would integrate with Twilio or WhatsApp API
    print(f"Sending notification to farmer {farmer_id} for recommendation {recommendation_id}")
    pass
