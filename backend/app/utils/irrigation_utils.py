"""
Irrigation Advisory System - AI-powered recommendations
"""
from typing import Dict, List, Optional
from datetime import datetime, date, timedelta
import requests
import json

def calculate_irrigation_requirement(
    soil_moisture: float,
    weather_data: Dict,
    crop_type: str,
    crop_stage: str,
    soil_type: str = "red_soil"
) -> Dict:
    """Calculate AI-based irrigation requirements"""
    
    # Base irrigation needs by crop type and stage
    crop_requirements = {
        "paddy": {
            "nursery": {"daily_mm": 5.0, "days": 25},
            "vegetative": {"daily_mm": 8.0, "days": 35},
            "reproductive": {"daily_mm": 10.0, "days": 30},
            "maturity": {"daily_mm": 6.0, "days": 25}
        },
        "cotton": {
            "vegetative": {"daily_mm": 6.0, "days": 45},
            "flowering": {"daily_mm": 8.0, "days": 30},
            "boll_development": {"daily_mm": 7.0, "days": 40},
            "maturity": {"daily_mm": 4.0, "days": 20}
        },
        "chilli": {
            "vegetative": {"daily_mm": 4.0, "days": 30},
            "flowering": {"daily_mm": 6.0, "days": 25},
            "fruit_development": {"daily_mm": 5.0, "days": 35},
            "maturity": {"daily_mm": 3.0, "days": 15}
        },
        "maize": {
            "vegetative": {"daily_mm": 5.0, "days": 30},
            "tasseling": {"daily_mm": 7.0, "days": 15},
            "grain_filling": {"daily_mm": 6.0, "days": 30},
            "maturity": {"daily_mm": 3.0, "days": 15}
        }
    }
    
    # Soil type adjustment factors
    soil_factors = {
        "red_soil": {"water_holding": 0.7, "drainage_rate": 0.8},
        "black_soil": {"water_holding": 1.2, "drainage_rate": 0.6},
        "sandy_soil": {"water_holding": 0.5, "drainage_rate": 1.2},
        "clay_soil": {"water_holding": 1.0, "drainage_rate": 0.7}
    }
    
    crop_info = crop_requirements.get(crop_type.lower(), crop_requirements.get("paddy", {}))
    stage_info = crop_info.get(crop_stage.lower(), crop_info.get("vegetative", {"daily_mm": 5.0, "days": 30}))
    soil_info = soil_factors.get(soil_type.lower(), soil_factors["red_soil"])
    
    # Weather adjustments
    temp = weather_data.get('temperature', 30)
    humidity = weather_data.get('humidity', 60)
    rainfall = weather_data.get('rainfall', 0)
    wind_speed = weather_data.get('wind_speed', 5)
    
    # Temperature adjustment (higher temp = more water needed)
    temp_factor = 1.0 + ((temp - 25) * 0.02) if temp > 25 else 1.0
    
    # Humidity adjustment (lower humidity = more water needed)
    humidity_factor = 1.5 - (humidity / 100)
    
    # Wind adjustment (higher wind = more water needed)
    wind_factor = 1.0 + (wind_speed * 0.01)
    
    # Rainfall contribution
    effective_rainfall = rainfall * 0.7  # 70% of rainfall is effective
    
    # Calculate irrigation requirement
    base_requirement = stage_info["daily_mm"]
    soil_adjusted = base_requirement * soil_info["water_holding"]
    weather_adjusted = soil_adjusted * temp_factor * humidity_factor * wind_factor
    
    irrigation_needed = max(0, weather_adjusted - effective_rainfall)
    
    # Irrigation scheduling
    if irrigation_needed > 8:
        schedule = "Daily irrigation recommended"
        frequency = "daily"
    elif irrigation_needed > 4:
        schedule = "Alternate day irrigation"
        frequency = "alternate"
    else:
        schedule = "Irrigation every 3-4 days"
        frequency = "weekly"
    
    return {
        "crop_type": crop_type,
        "crop_stage": crop_stage,
        "soil_type": soil_type,
        "irrigation_requirement_mm": round(irrigation_needed, 1),
        "effective_rainfall_mm": round(effective_rainfall, 1),
        "base_requirement_mm": base_requirement,
        "adjustment_factors": {
            "temperature": round(temp_factor, 2),
            "humidity": round(humidity_factor, 2),
            "wind": round(wind_factor, 2),
            "soil_type": round(soil_info["water_holding"], 2)
        },
        "irrigation_schedule": schedule,
        "frequency": frequency,
        "recommendation": generate_irrigation_recommendation(
            irrigation_needed, soil_moisture, crop_type, crop_stage
        )
    }


def generate_irrigation_recommendation(
    irrigation_mm: float,
    soil_moisture: float,
    crop_type: str,
    crop_stage: str
) -> str:
    """Generate AI-based irrigation recommendation"""
    
    if irrigation_mm > 8:
        return f"High irrigation requirement ({irrigation_mm:.1f}mm). Apply flood irrigation for {crop_type} during {crop_stage} stage. Monitor soil moisture closely."
    elif irrigation_mm > 4:
        return f"Moderate irrigation needed ({irrigation_mm:.1f}mm). Use drip or sprinkler irrigation for {crop_type} in {crop_stage} stage."
    elif irrigation_mm > 0:
        return f"Light irrigation recommended ({irrigation_mm:.1f}mm). Apply minimal irrigation to maintain soil moisture for {crop_type}."
    else:
        return f"No irrigation needed. Current rainfall and soil moisture are sufficient for {crop_type} in {crop_stage} stage."


def get_irrigation_advisory(
    district: str,
    mandal: str,
    crop_type: str,
    crop_stage: str,
    soil_moisture: float = 50.0,
    soil_type: str = "red_soil"
) -> Dict:
    """Get comprehensive irrigation advisory"""
    
    try:
        # Get current weather data
        from app.utils.weather_utils import get_current_weather
        weather_data = get_current_weather(district, mandal)
        
        # Calculate irrigation requirements
        irrigation_calc = calculate_irrigation_requirement(
            soil_moisture,
            weather_data.get('weather', {}),
            crop_type,
            crop_stage,
            soil_type
        )
        
        # Get 7-day forecast (simplified)
        forecast = get_weather_forecast_advisory(district, mandal)
        
        # Water stress indicators
        stress_indicators = calculate_water_stress_indicators(
            soil_moisture, weather_data, crop_type, crop_stage
        )
        
        # Irrigation efficiency recommendations
        efficiency_tips = get_irrigation_efficiency_tips(
            crop_type, soil_type, irrigation_calc['irrigation_requirement_mm']
        )
        
        return {
            "location": {"district": district, "mandal": mandal},
            "timestamp": datetime.now().isoformat(),
            "crop_info": {
                "type": crop_type,
                "stage": crop_stage,
                "soil_type": soil_type,
                "current_soil_moisture": soil_moisture
            },
            "current_weather": weather_data.get('weather', {}),
            "irrigation_calculation": irrigation_calc,
            "weather_forecast": forecast,
            "water_stress_indicators": stress_indicators,
            "irrigation_efficiency": efficiency_tips,
            "data_source": "ai_irrigation_advisory"
        }
        
    except Exception as e:
        return {
            "error": f"Irrigation advisory error: {str(e)}",
            "data_source": "irrigation_advisory_error"
        }


def get_weather_forecast_advisory(district: str, mandal: str) -> Dict:
    """Get weather forecast for irrigation planning"""
    
    # Simplified forecast (in production, use real weather API)
    forecast = {
        "next_3_days": {
            "rainfall_probability": [30, 20, 15],
            "expected_rainfall": [2.5, 1.2, 0.8],
            "temperatures": [28, 29, 30],
            "humidity": [65, 62, 60]
        },
        "advisory": "Light rainfall expected in next 2 days. Plan irrigation accordingly.",
        "irrigation_planning": "Good window for irrigation on day 3"
    }
    
    return forecast


def calculate_water_stress_indicators(
    soil_moisture: float,
    weather_data: Dict,
    crop_type: str,
    crop_stage: str
) -> Dict:
    """Calculate water stress indicators"""
    
    temp = weather_data.get('temperature', 30)
    humidity = weather_data.get('humidity', 60)
    
    # Stress indicators
    moisture_stress = "Low" if soil_moisture > 60 else "Moderate" if soil_moisture > 40 else "High"
    temperature_stress = "Low" if temp < 30 else "Moderate" if temp < 35 else "High"
    humidity_stress = "Low" if humidity > 60 else "Moderate" if humidity > 40 else "High"
    
    # Overall stress level
    stress_levels = {"Low": 1, "Moderate": 2, "High": 3}
    overall_stress_score = (
        stress_levels[moisture_stress] + 
        stress_levels[temperature_stress] + 
        stress_levels[humidity_stress]
    ) / 3
    
    overall_stress = "Low" if overall_stress_score < 1.5 else "Moderate" if overall_stress_score < 2.5 else "High"
    
    return {
        "soil_moisture_stress": moisture_stress,
        "temperature_stress": temperature_stress,
        "humidity_stress": humidity_stress,
        "overall_stress_level": overall_stress,
        "stress_score": round(overall_stress_score, 2),
        "recommendation": "Monitor closely" if overall_stress != "Low" else "Normal conditions"
    }


def get_irrigation_efficiency_tips(
    crop_type: str,
    soil_type: str,
    irrigation_requirement: float
) -> Dict:
    """Get irrigation efficiency recommendations"""
    
    tips = []
    
    if irrigation_requirement > 6:
        tips.append("Consider drip irrigation to save 30-50% water")
        tips.append("Apply irrigation during early morning or evening")
    elif irrigation_requirement > 3:
        tips.append("Use sprinkler irrigation for better coverage")
        tips.append("Check soil moisture before irrigation")
    else:
        tips.append("Light irrigation sufficient")
        tips.append("Monitor rainfall forecast before irrigation")
    
    # Soil-specific tips
    if soil_type == "red_soil":
        tips.append("Red soil has low water holding - frequent light irrigation")
    elif soil_type == "black_soil":
        tips.append("Black soil retains moisture - reduce irrigation frequency")
    elif soil_type == "sandy_soil":
        tips.append("Sandy soil drains quickly - consider drip irrigation")
    
    # Crop-specific tips
    if crop_type == "paddy":
        tips.append("Maintain standing water for paddy during critical stages")
    elif crop_type == "cotton":
        tips.append("Avoid water stress during flowering and boll development")
    elif crop_type == "chilli":
        tips.append("Consistent moisture important for fruit development")
    
    return {
        "efficiency_tips": tips,
        "water_saving_potential": "20-40%" if irrigation_requirement > 6 else "10-20%",
        "best_method": "Drip irrigation" if irrigation_requirement > 6 else "Sprinkler irrigation"
    }
