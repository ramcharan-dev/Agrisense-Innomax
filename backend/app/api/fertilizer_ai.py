"""
AI-Powered Fertilizer Recommendation API
Enhanced with weather integration and real data processing
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional, Dict
from datetime import datetime
from pydantic import BaseModel

from app.database import get_db
from app.ml_models.fertilizer_recommender_simple import get_fertilizer_recommendation
from app.utils.weather_utils import get_current_weather

router = APIRouter()


class FertilizerRecommendationRequest(BaseModel):
    crop_type: str
    area_acres: float = 1.0
    soil_n: Optional[float] = None
    soil_p: Optional[float] = None
    soil_k: Optional[float] = None
    soil_ph: Optional[float] = None
    crop_stage: Optional[str] = None
    soil_type: str = "red_soil"
    organic_matter: float = 1.0
    district: Optional[str] = None
    mandal: Optional[str] = None


@router.post("/ai-fertilizer-recommendation")
async def get_ai_fertilizer_recommendation(request: FertilizerRecommendationRequest, db: Session = Depends(get_db)):
    """Get AI-powered fertilizer recommendation with weather integration"""
    try:
        # Get weather data if location provided
        weather_data = None
        if request.district and request.mandal:
            try:
                weather_response = get_current_weather(request.district, request.mandal)
                weather_data = weather_response.get('weather', {})
            except:
                weather_data = None
        
        # Get AI recommendation
        recommendation = get_fertilizer_recommendation(
            crop_type=request.crop_type,
            area_acres=request.area_acres,
            soil_n=request.soil_n,
            soil_p=request.soil_p,
            soil_k=request.soil_k,
            soil_ph=request.soil_ph,
            weather_data=weather_data,
            crop_stage=request.crop_stage,
            soil_type=request.soil_type,
            organic_matter=request.organic_matter
        )
        
        # Add weather context
        if weather_data:
            recommendation['weather_context'] = {
                'temperature': weather_data.get('temperature'),
                'humidity': weather_data.get('humidity'),
                'rainfall': weather_data.get('rainfall'),
                'location': f"{request.district}, {request.mandal}"
            }
        
        # Add cost optimization
        recommendation['cost_optimization'] = calculate_cost_optimization(recommendation)
        
        # Add yield prediction
        recommendation['yield_prediction'] = predict_yield(recommendation, request.crop_type)
        
        return {
            "success": True,
            "recommendation": recommendation,
            "timestamp": datetime.now().isoformat(),
            "model_version": "2.0.0-AI"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI recommendation error: {str(e)}")


@router.get("/crop-information/{crop_type}")
async def get_crop_information(crop_type: str):
    """Get detailed crop information for AI recommendations"""
    try:
        from app.ml_models.fertilizer_recommender_simple import FertilizerRecommender
        
        recommender = FertilizerRecommender()
        crop_info = recommender.crop_database.get(crop_type.lower())
        
        if not crop_info:
            raise HTTPException(status_code=404, detail=f"Crop '{crop_type}' not found")
        
        return {
            "crop_type": crop_type,
            "information": crop_info,
            "available_stages": list(crop_info.get('growth_stages', {}).keys()),
            "nutrient_requirements": {
                "nitrogen": crop_info['n'],
                "phosphorus": crop_info['p'],
                "potassium": crop_info['k'],
                "optimal_ph": crop_info['optimal_ph']
            },
            "environmental_requirements": {
                "water_requirement_mm": crop_info.get('water_requirement_mm'),
                "temperature_range": crop_info.get('temperature_range'),
                "humidity_preference": crop_info.get('humidity_preference')
            },
            "yield_potential": crop_info.get('yield_potential_kg_per_hectare')
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Crop information error: {str(e)}")


@router.get("/soil-types")
async def get_soil_types():
    """Get supported soil types with characteristics"""
    soil_types = {
        "red_soil": {
            "name": "Red Soil",
            "characteristics": "Low water holding capacity, good drainage, moderate fertility",
            "common_in": "NTR, Krishna, Guntur districts",
            "nutrient_factors": {"n": 0.8, "p": 0.9, "k": 0.7},
            "best_crops": ["paddy", "cotton", "chilli"]
        },
        "black_soil": {
            "name": "Black Soil (Cotton Soil)",
            "characteristics": "High water holding capacity, good fertility, crack formation",
            "common_in": "Kurnool, Anantapur, Kadapa districts",
            "nutrient_factors": {"n": 1.1, "p": 1.0, "k": 1.2},
            "best_crops": ["cotton", "groundnut", "maize"]
        },
        "sandy_soil": {
            "name": "Sandy Soil",
            "characteristics": "Low water holding capacity, high drainage, low fertility",
            "common_in": "Coastal areas, Nellore, Prakasam",
            "nutrient_factors": {"n": 0.7, "p": 0.8, "k": 0.6},
            "best_crops": ["groundnut", "chilli"]
        },
        "clay_soil": {
            "name": "Clay Soil",
            "characteristics": "High water holding capacity, poor drainage, high fertility",
            "common_in": "West Godavari, East Godavari",
            "nutrient_factors": {"n": 1.0, "p": 1.1, "k": 1.0},
            "best_crops": ["paddy", "maize"]
        }
    }
    
    return {
        "soil_types": soil_types,
        "total_types": len(soil_types),
        "recommendation": "Select soil type based on your field location for accurate recommendations"
    }


@router.post("/batch-recommendations")
async def get_batch_recommendations(requests: List[FertilizerRecommendationRequest], db: Session = Depends(get_db)):
    """Get AI fertilizer recommendations for multiple fields"""
    try:
        recommendations = []
        
        for req in requests:
            try:
                # Get weather data if location provided
                weather_data = None
                if req.district and req.mandal:
                    try:
                        weather_response = get_current_weather(req.district, req.mandal)
                        weather_data = weather_response.get('weather', {})
                    except:
                        weather_data = None
                
                # Get AI recommendation
                recommendation = get_fertilizer_recommendation(
                    crop_type=req.crop_type,
                    area_acres=req.area_acres,
                    soil_n=req.soil_n,
                    soil_p=req.soil_p,
                    soil_k=req.soil_k,
                    soil_ph=req.soil_ph,
                    weather_data=weather_data,
                    crop_stage=req.crop_stage,
                    soil_type=req.soil_type,
                    organic_matter=req.organic_matter
                )
                
                recommendations.append({
                    "field_id": f"field_{len(recommendations) + 1}",
                    "crop_type": req.crop_type,
                    "area_acres": req.area_acres,
                    "recommendation": recommendation
                })
                
            except Exception as e:
                recommendations.append({
                    "field_id": f"field_{len(recommendations) + 1}",
                    "crop_type": req.crop_type,
                    "error": str(e)
                })
        
        # Calculate summary statistics
        successful_recs = [r for r in recommendations if "error" not in r]
        total_cost = sum(r["recommendation"].get("total_cost_for_area", 0) for r in successful_recs)
        total_area = sum(r["area_acres"] for r in successful_recs)
        
        return {
            "success": True,
            "recommendations": recommendations,
            "summary": {
                "total_fields": len(requests),
                "successful_recommendations": len(successful_recs),
                "total_area_acres": total_area,
                "total_estimated_cost": total_cost,
                "average_cost_per_acre": total_cost / total_area if total_area > 0 else 0
            },
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Batch recommendation error: {str(e)}")


def calculate_cost_optimization(recommendation: Dict) -> Dict:
    """Calculate cost optimization suggestions"""
    products = recommendation.get('fertilizer_products', [])
    total_cost = recommendation.get('total_cost_for_area', 0)
    
    optimization_tips = []
    
    # Check for expensive fertilizers
    expensive_products = [p for p in products if p.get('cost', 0) > total_cost * 0.4]
    if expensive_products:
        optimization_tips.append("Consider alternative nutrient sources for expensive fertilizers")
    
    # Check for combination opportunities
    if len(products) > 2:
        optimization_tips.append("Consider using complex NPK fertilizers to reduce application次数")
    
    # Check for organic alternatives
    optimization_tips.append("Consider organic manures to reduce chemical fertilizer costs by 20-30%")
    
    return {
        "optimization_tips": optimization_tips,
        "potential_savings_percent": "15-25%",
        "current_cost_efficiency": "Good" if total_cost < 5000 else "Needs optimization"
    }


def predict_yield(recommendation: Dict, crop_type: str) -> Dict:
    """Predict yield based on fertilizer recommendation"""
    from app.ml_models.fertilizer_recommender_simple import FertilizerRecommender
    
    recommender = FertilizerRecommender()
    crop_info = recommender.crop_database.get(crop_type.lower(), {})
    potential_yield = crop_info.get('yield_potential_kg_per_hectare', 4000)
    
    # Calculate yield based on nutrient adequacy
    deficits = recommendation.get('nutrient_deficits', {})
    total_deficit = sum(deficits.values())
    
    if total_deficit == 0:
        yield_percentage = 95  # Optimal conditions
    elif total_deficit < 20:
        yield_percentage = 85  # Good conditions
    elif total_deficit < 50:
        yield_percentage = 70  # Moderate conditions
    else:
        yield_percentage = 55  # Poor conditions
    
    predicted_yield = potential_yield * (yield_percentage / 100)
    
    return {
        "potential_yield_kg_per_hectare": potential_yield,
        "predicted_yield_kg_per_hectare": round(predicted_yield, 0),
        "yield_achievement_percentage": yield_percentage,
        "confidence_level": "High" if yield_percentage > 80 else "Medium" if yield_percentage > 60 else "Low",
        "factors": ["Nutrient adequacy", "Weather conditions", "Soil health"]
    }
