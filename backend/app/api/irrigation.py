"""
API routes for Irrigation Advisory System
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional, Dict
from datetime import datetime, date, timedelta
from pydantic import BaseModel

from app.database import get_db
from app.utils.irrigation_utils import (
    get_irrigation_advisory,
    calculate_irrigation_requirement,
    get_weather_forecast_advisory,
    calculate_water_stress_indicators,
    get_irrigation_efficiency_tips
)

router = APIRouter()


class IrrigationRequest(BaseModel):
    district: str
    mandal: str
    crop_type: str
    crop_stage: str
    soil_moisture: float = 50.0
    soil_type: str = "red_soil"


class IrrigationScheduleRequest(BaseModel):
    district: str
    mandal: str
    crop_type: str
    crop_stage: str
    soil_type: str = "red_soil"
    area_hectares: float = 1.0
    irrigation_method: str = "flood"


@router.post("/irrigation-advisory")
async def get_irrigation_recommendation(request: IrrigationRequest):
    """Get AI-powered irrigation advisory"""
    try:
        advisory = get_irrigation_advisory(
            request.district,
            request.mandal,
            request.crop_type,
            request.crop_stage,
            request.soil_moisture,
            request.soil_type
        )
        
        return {
            "success": True,
            "advisory": advisory,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Irrigation advisory error: {str(e)}")


@router.post("/irrigation-schedule")
async def create_irrigation_schedule(request: IrrigationScheduleRequest):
    """Create detailed irrigation schedule"""
    try:
        from app.utils.weather_utils import get_current_weather
        
        # Get current weather
        weather_data = get_current_weather(request.district, request.mandal)
        
        # Calculate irrigation requirements
        irrigation_calc = calculate_irrigation_requirement(
            50.0,  # Default soil moisture
            weather_data.get('weather', {}),
            request.crop_type,
            request.crop_stage,
            request.soil_type
        )
        
        # Create 7-day schedule
        schedule = create_weekly_irrigation_schedule(
            irrigation_calc,
            request.area_hectares,
            request.irrigation_method,
            request.crop_type,
            request.crop_stage
        )
        
        return {
            "success": True,
            "schedule": schedule,
            "irrigation_calculation": irrigation_calc,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Irrigation scheduling error: {str(e)}")


@router.get("/irrigation-requirements/{crop_type}")
async def get_crop_irrigation_requirements(
    crop_type: str,
    soil_type: str = Query("red_soil"),
    district: str = Query("NTR"),
    mandal: str = Query("Tiruvuru")
):
    """Get irrigation requirements for specific crop"""
    try:
        from app.utils.weather_utils import get_current_weather
        
        weather_data = get_current_weather(district, mandal)
        
        # Calculate requirements for all crop stages
        stages = ["nursery", "vegetative", "reproductive", "maturity"] if crop_type == "paddy" else \
                 ["vegetative", "flowering", "boll_development", "maturity"] if crop_type == "cotton" else \
                 ["vegetative", "flowering", "fruit_development", "maturity"]
        
        requirements = {}
        for stage in stages:
            try:
                req = calculate_irrigation_requirement(
                    50.0,
                    weather_data.get('weather', {}),
                    crop_type,
                    stage,
                    soil_type
                )
                requirements[stage] = req
            except:
                continue
        
        return {
            "crop_type": crop_type,
            "soil_type": soil_type,
            "location": {"district": district, "mandal": mandal},
            "requirements_by_stage": requirements,
            "current_weather": weather_data.get('weather', {}),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Requirements calculation error: {str(e)}")


@router.get("/water-stress-analysis")
async def get_water_stress_analysis(
    district: str = Query(...),
    mandal: str = Query(...),
    crop_type: str = Query(...),
    crop_stage: str = Query(...),
    soil_moisture: float = Query(50.0)
):
    """Analyze water stress indicators"""
    try:
        from app.utils.weather_utils import get_current_weather
        
        weather_data = get_current_weather(district, mandal)
        
        stress_analysis = calculate_water_stress_indicators(
            soil_moisture,
            weather_data.get('weather', {}),
            crop_type,
            crop_stage
        )
        
        return {
            "location": {"district": district, "mandal": mandal},
            "crop_info": {"type": crop_type, "stage": crop_stage},
            "current_conditions": {
                "soil_moisture": soil_moisture,
                "weather": weather_data.get('weather', {})
            },
            "stress_analysis": stress_analysis,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Stress analysis error: {str(e)}")


@router.get("/irrigation-efficiency")
async def get_irrigation_efficiency_recommendations(
    crop_type: str = Query(...),
    soil_type: str = Query("red_soil"),
    irrigation_method: str = Query("flood"),
    area_hectares: float = Query(1.0)
):
    """Get irrigation efficiency recommendations"""
    try:
        efficiency_tips = get_irrigation_efficiency_tips(
            crop_type,
            soil_type,
            5.0  # Default irrigation requirement
        )
        
        # Calculate water savings
        water_savings = calculate_water_savings(irrigation_method, area_hectares)
        
        return {
            "crop_type": crop_type,
            "soil_type": soil_type,
            "irrigation_method": irrigation_method,
            "area_hectares": area_hectares,
            "efficiency_recommendations": efficiency_tips,
            "water_savings_potential": water_savings,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Efficiency analysis error: {str(e)}")


def create_weekly_irrigation_schedule(
    irrigation_calc: Dict,
    area_hectares: float,
    irrigation_method: str,
    crop_type: str,
    crop_stage: str
) -> Dict:
    """Create 7-day irrigation schedule"""
    
    daily_requirement = irrigation_calc['irrigation_requirement_mm']
    frequency = irrigation_calc['frequency']
    
    # Water requirement in liters per hectare per mm
    water_per_mm_hectare = 10000  # 1mm over 1 hectare = 10,000 liters
    
    daily_water_liters = daily_requirement * water_per_mm_hectare * area_hectares
    
    # Create schedule
    schedule = []
    base_date = datetime.now()
    
    if frequency == "daily":
        for day in range(7):
            schedule_date = (base_date + timedelta(days=day)).strftime("%Y-%m-%d")
            schedule.append({
                "date": schedule_date,
                "irrigation_required": True,
                "water_liters": round(daily_water_liters, 0),
                "duration_minutes": calculate_irrigation_duration(
                    daily_water_liters, irrigation_method, area_hectares
                ),
                "method": irrigation_method,
                "notes": f"Daily irrigation for {crop_type} - {crop_stage}"
            })
    
    elif frequency == "alternate":
        for day in range(7):
            schedule_date = (base_date + timedelta(days=day)).strftime("%Y-%m-%d")
            irrigate = day % 2 == 0
            schedule.append({
                "date": schedule_date,
                "irrigation_required": irrigate,
                "water_liters": round(daily_water_liters * 2, 0) if irrigate else 0,
                "duration_minutes": calculate_irrigation_duration(
                    daily_water_liters * 2, irrigation_method, area_hectares
                ) if irrigate else 0,
                "method": irrigation_method,
                "notes": f"Alternate day irrigation for {crop_type}" if irrigate else "No irrigation needed"
            })
    
    else:  # weekly
        for day in range(7):
            schedule_date = (base_date + timedelta(days=day)).strftime("%Y-%m-%d")
            irrigate = day == 0  # First day only
            schedule.append({
                "date": schedule_date,
                "irrigation_required": irrigate,
                "water_liters": round(daily_water_liters * 3, 0) if irrigate else 0,
                "duration_minutes": calculate_irrigation_duration(
                    daily_water_liters * 3, irrigation_method, area_hectares
                ) if irrigate else 0,
                "method": irrigation_method,
                "notes": f"Weekly irrigation for {crop_type}" if irrigate else "No irrigation needed"
            })
    
    return {
        "schedule": schedule,
        "total_weekly_water_liters": sum(item["water_liters"] for item in schedule),
        "irrigation_frequency": frequency,
        "area_hectares": area_hectares,
        "crop_info": {"type": crop_type, "stage": crop_stage}
    }


def calculate_irrigation_duration(
    water_liters: float,
    method: str,
    area_hectares: float
) -> int:
    """Calculate irrigation duration in minutes"""
    
    # Flow rates in liters per minute per hectare
    flow_rates = {
        "flood": 10000,      # 10,000 L/min/hectare
        "sprinkler": 2000,   # 2,000 L/min/hectare
        "drip": 500,         # 500 L/min/hectare
        "furrow": 5000       # 5,000 L/min/hectare
    }
    
    flow_rate = flow_rates.get(method.lower(), flow_rates["flood"])
    total_flow_rate = flow_rate * area_hectares
    
    duration_minutes = int(water_liters / total_flow_rate) if total_flow_rate > 0 else 0
    return max(1, duration_minutes)


def calculate_water_savings(method: str, area_hectares: float) -> Dict:
    """Calculate potential water savings"""
    
    # Water efficiency by method
    efficiency = {
        "flood": {"efficiency": 0.4, "savings_percent": 0},
        "sprinkler": {"efficiency": 0.7, "savings_percent": 30},
        "drip": {"efficiency": 0.9, "savings_percent": 50},
        "furrow": {"efficiency": 0.6, "savings_percent": 20}
    }
    
    method_info = efficiency.get(method.lower(), efficiency["flood"])
    
    # Assume 50mm per week water requirement
    weekly_requirement = 50000 * area_hectares  # 50mm * 10,000 L/mm * hectares
    
    actual_water_needed = weekly_requirement / method_info["efficiency"]
    water_saved = weekly_requirement - actual_water_needed
    
    return {
        "current_method_efficiency": method_info["efficiency"] * 100,
        "potential_savings_percent": method_info["savings_percent"],
        "weekly_water_saved_liters": round(water_saved, 0),
        "annual_water_saved_liters": round(water_saved * 52, 0),
        "recommendation": get_efficiency_recommendation(method)
    }


def get_efficiency_recommendation(current_method: str) -> str:
    """Get efficiency improvement recommendation"""
    
    recommendations = {
        "flood": "Consider switching to drip irrigation for 50% water savings",
        "sprinkler": "Drip irrigation can provide additional 20% water savings",
        "drip": "Current method is highly efficient",
        "furrow": "Sprinkler or drip irrigation can improve water efficiency"
    }
    
    return recommendations.get(current_method.lower(), "Consider modern irrigation methods")
