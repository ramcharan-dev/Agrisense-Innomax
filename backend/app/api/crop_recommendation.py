"""
Crop and Fertilizer Recommendation API
ML-based system trained on crop recommendation dataset
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional, Dict
from datetime import datetime, timedelta
from pydantic import BaseModel

from app.database import get_db
from app.ml_models.crop_fertilizer_recommender import get_crop_fertilizer_recommendation
from app.utils.weather_utils import get_current_weather

router = APIRouter()


class SoilData(BaseModel):
    nitrogen: float
    phosphorus: float
    potassium: float
    ph: float
    organic_matter: Optional[float] = 1.0


class WeatherData(BaseModel):
    temperature: float
    humidity: float
    rainfall: float
    wind_speed: Optional[float] = 5.0


class CropRecommendationRequest(BaseModel):
    soil_data: SoilData
    area_acres: float = 1.0
    district: Optional[str] = None
    mandal: Optional[str] = None
    use_current_weather: bool = True
    custom_weather: Optional[WeatherData] = None


class CropRecommendationResponse(BaseModel):
    success: bool
    recommendations: List[Dict]
    model_info: Dict
    timestamp: str
    location: Optional[Dict] = None


@router.post("/recommend-crops", response_model=CropRecommendationResponse)
async def recommend_crops(request: CropRecommendationRequest, db: Session = Depends(get_db)):
    """Get comprehensive crop and fertilizer recommendations"""
    try:
        # Get weather data
        weather_data = {}
        weather_forecast = []
        
        if request.use_current_weather and request.district and request.mandal:
            try:
                current_weather = get_current_weather(request.district, request.mandal)
                weather_data = current_weather.get('weather', {})
                
                # Create simple forecast (next 14 days)
                base_temp = weather_data.get('temperature', 25)
                base_humidity = weather_data.get('humidity', 70)
                base_rainfall = weather_data.get('rainfall', 0)
                
                for i in range(14):
                    date = datetime.now() + timedelta(days=i)
                    # Simple weather variation
                    temp_variation = np.random.normal(0, 2)
                    rain_variation = np.random.exponential(5) if i < 7 else 0
                    
                    weather_forecast.append({
                        'date': date.strftime('%Y-%m-%d'),
                        'temperature': round(base_temp + temp_variation, 1),
                        'humidity': round(base_humidity + np.random.normal(0, 5), 1),
                        'rainfall': round(max(0, base_rainfall + rain_variation), 1)
                    })
                    
            except Exception as e:
                print(f"Weather data error: {e}")
                # Use default weather if current weather fails
                weather_data = {'temperature': 25, 'humidity': 70, 'rainfall': 150}
                
                # Default forecast
                for i in range(14):
                    date = datetime.now() + timedelta(days=i)
                    weather_forecast.append({
                        'date': date.strftime('%Y-%m-%d'),
                        'temperature': 25 + np.random.normal(0, 2),
                        'humidity': 70 + np.random.normal(0, 5),
                        'rainfall': max(0, 150 + np.random.exponential(5))
                    })
        
        elif request.custom_weather:
            weather_data = {
                'temperature': request.custom_weather.temperature,
                'humidity': request.custom_weather.humidity,
                'rainfall': request.custom_weather.rainfall
            }
            
            # Create forecast from custom weather
            for i in range(14):
                date = datetime.now() + timedelta(days=i)
                weather_forecast.append({
                    'date': date.strftime('%Y-%m-%d'),
                    'temperature': request.custom_weather.temperature + np.random.normal(0, 2),
                    'humidity': request.custom_weather.humidity + np.random.normal(0, 5),
                    'rainfall': max(0, request.custom_weather.rainfall + np.random.exponential(5))
                })
        
        else:
            # Default weather
            weather_data = {'temperature': 25, 'humidity': 70, 'rainfall': 150}
            
            for i in range(14):
                date = datetime.now() + timedelta(days=i)
                weather_forecast.append({
                    'date': date.strftime('%Y-%m-%d'),
                    'temperature': 25 + np.random.normal(0, 2),
                    'humidity': 70 + np.random.normal(0, 5),
                    'rainfall': max(0, 150 + np.random.exponential(5))
                })
        
        # Prepare soil data
        soil_dict = {
            'n': request.soil_data.nitrogen,
            'p': request.soil_data.phosphorus,
            'k': request.soil_data.potassium,
            'ph': request.soil_data.ph,
            'organic_matter': request.soil_data.organic_matter
        }
        
        # Get comprehensive recommendation
        recommendation = get_crop_fertilizer_recommendation(
            soil_dict, weather_data, weather_forecast, request.area_acres
        )
        
        # Add location info if provided
        if request.district and request.mandal:
            recommendation['location'] = {
                'district': request.district,
                'mandal': request.mandal,
                'coordinates': f"{request.district}, {request.mandal}"
            }
        
        return recommendation
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Crop recommendation error: {str(e)}")


@router.get("/supported-crops")
async def get_supported_crops():
    """Get list of supported crops with their characteristics"""
    try:
        from app.ml_models.crop_fertilizer_recommender import crop_recommender
        
        crops_info = {}
        
        for crop, rules in crop_recommender.crop_rules.items():
            timing_rules = crop_recommender.timing_rules[crop]
            fertilizer_rules = crop_recommender.fertilizer_rules[crop]
            
            crops_info[crop] = {
                'name': crop.title(),
                'planting_season': timing_rules['planting_season'],
                'growth_duration_days': timing_rules['growth_duration_days'],
                'optimal_conditions': {
                    'temperature_range': rules['temp_range'],
                    'humidity_range': rules['humidity_range'],
                    'ph_range': rules['ph_range'],
                    'rainfall_range': rules['rainfall_range']
                },
                'nutrient_requirements': fertilizer_rules['total_npk'],
                'fertilizer_applications': len(timing_rules['fertilizer_schedule'])
            }
        
        return {
            'success': True,
            'supported_crops': crops_info,
            'total_crops': len(crops_info),
            'model_features': ['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting supported crops: {str(e)}")


@router.get("/quick-recommendation")
async def quick_crop_recommendation(
    nitrogen: float = Query(...),
    phosphorus: float = Query(...),
    potassium: float = Query(...),
    ph: float = Query(...),
    temperature: float = Query(25),
    humidity: float = Query(70),
    rainfall: float = Query(150),
    area_acres: float = Query(1.0)
):
    """Quick crop recommendation with query parameters"""
    try:
        soil_data = {
            'n': nitrogen,
            'p': phosphorus,
            'k': potassium,
            'ph': ph,
            'organic_matter': 1.0
        }
        
        weather_data = {
            'temperature': temperature,
            'humidity': humidity,
            'rainfall': rainfall
        }
        
        # Simple forecast
        weather_forecast = []
        for i in range(14):
            date = datetime.now() + timedelta(days=i)
            weather_forecast.append({
                'date': date.strftime('%Y-%m-%d'),
                'temperature': temperature + np.random.normal(0, 2),
                'humidity': humidity + np.random.normal(0, 5),
                'rainfall': max(0, rainfall + np.random.exponential(5))
            })
        
        recommendation = get_crop_fertilizer_recommendation(
            soil_data, weather_data, weather_forecast, area_acres
        )
        
        return recommendation
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Quick recommendation error: {str(e)}")


@router.get("/crop-details/{crop_name}")
async def get_crop_details(crop_name: str):
    """Get detailed information about a specific crop"""
    try:
        from app.ml_models.crop_fertilizer_recommender import crop_recommender
        
        crop_name = crop_name.lower()
        
        if crop_name not in crop_recommender.crop_rules:
            raise HTTPException(status_code=404, detail=f"Crop '{crop_name}' not found")
        
        crop_rules = crop_recommender.crop_rules[crop_name]
        fertilizer_rules = crop_recommender.fertilizer_rules[crop_name]
        timing_rules = crop_recommender.timing_rules[crop_name]
        
        return {
            'success': True,
            'crop': crop_name,
            'details': {
                'planting_season': timing_rules['planting_season'],
                'growth_duration_days': timing_rules['growth_duration_days'],
                'optimal_conditions': {
                    'temperature': crop_rules['temp_range'],
                    'humidity': crop_rules['humidity_range'],
                    'ph': crop_rules['ph_range'],
                    'rainfall': crop_rules['rainfall_range']
                },
                'nutrient_requirements': fertilizer_rules['total_npk'],
                'fertilizer_schedule': timing_rules['fertilizer_schedule'],
                'fertilizer_requirements_per_acre': {
                    'basal': fertilizer_rules['basal'],
                    'top_dressing': fertilizer_rules['top_dressing']
                }
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Crop details error: {str(e)}")


@router.post("/soil-analysis")
async def analyze_soil_for_crops(soil_data: SoilData):
    """Analyze soil data and suggest suitable crops"""
    try:
        from app.ml_models.crop_fertilizer_recommender import crop_recommender
        
        # Use default weather for soil analysis
        weather_data = {'temperature': 25, 'humidity': 70, 'rainfall': 150}
        
        soil_dict = {
            'n': soil_data.nitrogen,
            'p': soil_data.phosphorus,
            'k': soil_data.potassium,
            'ph': soil_data.ph,
            'organic_matter': soil_data.organic_matter
        }
        
        # Get crop recommendations
        crop_recs = crop_recommender.recommend_crop(soil_dict, weather_data)
        
        # Soil analysis
        soil_analysis = {
            'nitrogen_status': 'High' if soil_data.nitrogen > 80 else 'Medium' if soil_data.nitrogen > 50 else 'Low',
            'phosphorus_status': 'High' if soil_data.phosphorus > 45 else 'Medium' if soil_data.phosphorus > 30 else 'Low',
            'potassium_status': 'High' if soil_data.potassium > 45 else 'Medium' if soil_data.potassium > 30 else 'Low',
            'ph_status': 'Optimal' if 6.0 <= soil_data.ph <= 7.0 else 'Acidic' if soil_data.ph < 6.0 else 'Alkaline',
            'organic_matter_status': 'Good' if soil_data.organic_matter > 2.0 else 'Moderate' if soil_data.organic_matter > 1.0 else 'Poor'
        }
        
        return {
            'success': True,
            'soil_analysis': soil_analysis,
            'suitable_crops': crop_recs,
            'recommendations': {
                'improvement_suggestions': _get_soil_improvement_suggestions(soil_analysis),
                'best_practices': _get_best_practices(crop_recs[:3] if crop_recs else [])
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Soil analysis error: {str(e)}")


def _get_soil_improvement_suggestions(soil_analysis: Dict) -> List[str]:
    """Get soil improvement suggestions"""
    suggestions = []
    
    if soil_analysis['nitrogen_status'] == 'Low':
        suggestions.append("Add nitrogen-rich fertilizers or organic manure")
    if soil_analysis['phosphorus_status'] == 'Low':
        suggestions.append("Apply phosphorus fertilizers (DAP, SSP)")
    if soil_analysis['potassium_status'] == 'Low':
        suggestions.append("Add potassium fertilizers (MOP, SOP)")
    if soil_analysis['ph_status'] == 'Acidic':
        suggestions.append("Apply lime to raise pH")
    elif soil_analysis['ph_status'] == 'Alkaline':
        suggestions.append("Add organic matter to lower pH")
    if soil_analysis['organic_matter_status'] == 'Poor':
        suggestions.append("Incorporate organic manure and compost")
    
    return suggestions


def _get_best_practices(crops: List[Dict]) -> List[str]:
    """Get best practices for top recommended crops"""
    practices = []
    
    for crop_rec in crops:
        crop = crop_rec['crop']
        if crop == 'paddy':
            practices.append("For paddy: Maintain standing water during critical stages")
        elif crop == 'maize':
            practices.append("For maize: Ensure proper drainage and avoid waterlogging")
        elif crop == 'cotton':
            practices.append("For cotton: Monitor for pests during flowering stage")
        elif crop == 'groundnut':
            practices.append("For groundnut: Avoid excessive nitrogen as it fixes its own")
        elif crop == 'chilli':
            practices.append("For chilli: Provide regular irrigation and avoid water stress")
    
    return practices[:3]  # Top 3 practices


# Import numpy for random weather generation
import numpy as np
