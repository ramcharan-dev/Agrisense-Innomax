"""
API routes for Weather Data Integration
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional, Dict
from datetime import datetime, date, timedelta
import requests
import json

from app.database import get_db
from app.models.soil_health import SoilHealthCard
from app.schemas.soil_health import SoilHealthAnalysis
from app.utils.weather_utils import (
    get_current_weather, get_weather_forecast, get_historical_weather,
    get_rainfall_prediction, get_temperature_prediction, analyze_weather_patterns
)
from app.config import settings

router = APIRouter()


@router.get("/weather/current/{district}/{mandal}")
async def get_current_weather_data(
    district: str,
    mandal: str,
    db: Session = Depends(get_db)
):
    """Get current weather data for a location"""
    try:
        # Get current weather
        weather_data = get_current_weather(district, mandal)
        
        # Get agricultural weather interpretation
        agri_interpretation = interpret_weather_for_agriculture(weather_data)
        
        # Get fertilizer timing recommendations
        fertilizer_timing = get_fertilizer_timing_recommendations(weather_data)
        
        # Get disease risk assessment
        disease_risk = assess_disease_risk(weather_data)
        
        return {
            'location': {'district': district, 'mandal': mandal},
            'timestamp': datetime.now().isoformat(),
            'current_weather': weather_data,
            'agricultural_interpretation': agri_interpretation,
            'fertilizer_timing': fertilizer_timing,
            'disease_risk_assessment': disease_risk
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting current weather: {str(e)}")


@router.get("/weather/forecast/{district}/{mandal}")
async def get_weather_forecast_data(
    district: str,
    mandal: str,
    days: int = Query(7, ge=1, le=15),
    db: Session = Depends(get_db)
):
    """Get weather forecast for a location"""
    try:
        # Get weather forecast
        forecast_data = get_weather_forecast(district, mandal, days)
        
        # Analyze forecast for agriculture
        forecast_analysis = analyze_weather_forecast(forecast_data)
        
        # Get fertilizer application windows
        application_windows = identify_fertilizer_windows(forecast_data)
        
        # Get irrigation recommendations
        irrigation_recommendations = get_irrigation_recommendations(forecast_data)
        
        return {
            'location': {'district': district, 'mandal': mandal},
            'forecast_period': f"{days} days",
            'forecast_data': forecast_data,
            'forecast_analysis': forecast_analysis,
            'fertilizer_application_windows': application_windows,
            'irrigation_recommendations': irrigation_recommendations
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting weather forecast: {str(e)}")


@router.get("/weather/historical/{district}/{mandal}")
async def get_historical_weather_data(
    district: str,
    mandal: str,
    start_date: date,
    end_date: date,
    db: Session = Depends(get_db)
):
    """Get historical weather data for a location"""
    try:
        # Get historical weather
        historical_data = get_historical_weather(district, mandal, start_date, end_date)
        
        # Analyze weather patterns
        weather_patterns = analyze_weather_patterns(historical_data)
        
        # Calculate seasonal averages
        seasonal_averages = calculate_seasonal_averages(historical_data)
        
        # Identify extreme weather events
        extreme_events = identify_extreme_weather_events(historical_data)
        
        return {
            'location': {'district': district, 'mandal': mandal},
            'period': f"{start_date} to {end_date}",
            'historical_data': historical_data,
            'weather_patterns': weather_patterns,
            'seasonal_averages': seasonal_averages,
            'extreme_events': extreme_events
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting historical weather: {str(e)}")


@router.get("/weather/rainfall-analysis/{district}")
async def get_rainfall_analysis(
    district: str,
    season: str = Query(..., regex="^(Rabi|Kharif)$"),
    year: int = Query(..., ge=2020, le=2024),
    db: Session = Depends(get_db)
):
    """Get rainfall analysis for a district and season"""
    try:
        # Define season dates
        season_dates = get_season_dates(season, year)
        
        # Get rainfall data for the season
        rainfall_data = get_seasonal_rainfall_data(district, season_dates)
        
        # Analyze rainfall patterns
        rainfall_analysis = analyze_rainfall_patterns(rainfall_data)
        
        # Get rainfall prediction
        rainfall_prediction = get_rainfall_prediction(district, season, year)
        
        # Compare with historical averages
        historical_comparison = compare_with_historical_rainfall(rainfall_data, district, season)
        
        return {
            'district': district,
            'season': season,
            'year': year,
            'season_period': season_dates,
            'rainfall_data': rainfall_data,
            'rainfall_analysis': rainfall_analysis,
            'rainfall_prediction': rainfall_prediction,
            'historical_comparison': historical_comparison
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting rainfall analysis: {str(e)}")


@router.get("/weather/fertilizer-adjustments/{field_id}")
async def get_weather_based_fertilizer_adjustments(
    field_id: str,
    db: Session = Depends(get_db)
):
    """Get fertilizer recommendations adjusted based on weather"""
    try:
        from app.models.field import Field
        
        # Get field information
        field = db.query(Field).filter(Field.field_id == field_id).first()
        if not field:
            raise HTTPException(status_code=404, detail="Field not found")
        
        # Get location information
        # Assuming field has district and mandal information or coordinates
        district = getattr(field, 'district', 'NTR')
        mandal = getattr(field, 'mandal', 'Unknown')
        
        # Get current weather and forecast
        current_weather = get_current_weather(district, mandal)
        forecast_data = get_weather_forecast(district, mandal, 7)
        
        # Get weather-based adjustments
        adjustments = calculate_weather_adjustments(current_weather, forecast_data)
        
        # Get application recommendations
        application_recommendations = get_weather_based_application_recommendations(
            current_weather, forecast_data
        )
        
        # Get risk factors
        risk_factors = assess_weather_risk_factors(current_weather, forecast_data)
        
        return {
            'field_id': field_id,
            'location': {'district': district, 'mandal': mandal},
            'current_weather': current_weather,
            'weather_forecast': forecast_data,
            'fertilizer_adjustments': adjustments,
            'application_recommendations': application_recommendations,
            'risk_factors': risk_factors
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting fertilizer adjustments: {str(e)}")


@router.get("/weather/crop-suitability/{district}/{crop_name}")
async def assess_crop_suitability(
    district: str,
    crop_name: str,
    season: str = Query(..., regex="^(Rabi|Kharif)$"),
    db: Session = Depends(get_db)
):
    """Assess crop suitability based on weather conditions"""
    try:
        # Get crop weather requirements
        crop_requirements = get_crop_weather_requirements(crop_name, season)
        
        # Get current weather data
        current_weather = get_current_weather(district, 'Unknown')
        
        # Get forecast data
        forecast_data = get_weather_forecast(district, 'Unknown', 30)
        
        # Assess suitability
        suitability_score = calculate_crop_suitability_score(
            crop_requirements, current_weather, forecast_data
        )
        
        # Get recommendations
        recommendations = get_crop_suitability_recommendations(
            suitability_score, crop_requirements, current_weather
        )
        
        # Get risk assessment
        risk_assessment = assess_crop_weather_risks(
            crop_requirements, current_weather, forecast_data
        )
        
        return {
            'district': district,
            'crop': crop_name,
            'season': season,
            'crop_requirements': crop_requirements,
            'suitability_score': suitability_score,
            'suitability_category': classify_suitability(suitability_score),
            'recommendations': recommendations,
            'risk_assessment': risk_assessment
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error assessing crop suitability: {str(e)}")


@router.get("/weather/disease-alerts/{district}/{mandal}")
async def get_disease_weather_alerts(
    district: str,
    mandal: str,
    db: Session = Depends(get_db)
):
    """Get disease alerts based on weather conditions"""
    try:
        # Get current weather and forecast
        current_weather = get_current_weather(district, mandal)
        forecast_data = get_weather_forecast(district, mandal, 10)
        
        # Assess disease risks
        disease_risks = assess_weather_related_disease_risks(current_weather, forecast_data)
        
        # Get high-risk periods
        high_risk_periods = identify_high_risk_periods(forecast_data)
        
        # Get preventive recommendations
        preventive_recommendations = get_disease_preventive_recommendations(disease_risks)
        
        return {
            'location': {'district': district, 'mandal': mandal},
            'current_conditions': current_weather,
            'disease_risks': disease_risks,
            'high_risk_periods': high_risk_periods,
            'preventive_recommendations': preventive_recommendations,
            'alert_level': calculate_overall_alert_level(disease_risks)
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting disease alerts: {str(e)}")


# Helper functions
def interpret_weather_for_agriculture(weather_data: Dict) -> Dict:
    """Interpret weather data for agricultural implications"""
    interpretation = {
        'temperature_status': 'optimal',
        'humidity_status': 'optimal',
        'rainfall_status': 'adequate',
        'overall_suitability': 'good',
        'recommendations': []
    }
    
    temp = weather_data.get('temperature', 25)
    humidity = weather_data.get('humidity', 60)
    rainfall = weather_data.get('rainfall', 0)
    
    # Temperature interpretation
    if temp < 15:
        interpretation['temperature_status'] = 'low'
        interpretation['recommendations'].append('Low temperature may slow growth - consider cold protection')
    elif temp > 35:
        interpretation['temperature_status'] = 'high'
        interpretation['recommendations'].append('High temperature - ensure adequate irrigation')
    
    # Humidity interpretation
    if humidity > 80:
        interpretation['humidity_status'] = 'high'
        interpretation['recommendations'].append('High humidity - increased disease risk, monitor closely')
    elif humidity < 40:
        interpretation['humidity_status'] = 'low'
        interpretation['recommendations'].append('Low humidity - increased irrigation needs')
    
    # Rainfall interpretation
    if rainfall > 50:
        interpretation['rainfall_status'] = 'excessive'
        interpretation['recommendations'].append('Heavy rainfall - delay fertilizer application')
    elif rainfall < 5:
        interpretation['rainfall_status'] = 'insufficient'
        interpretation['recommendations'].append('Low rainfall - irrigation needed before fertilizer application')
    
    # Overall suitability
    if (interpretation['temperature_status'] == 'optimal' and 
        interpretation['humidity_status'] == 'optimal' and 
        interpretation['rainfall_status'] == 'adequate'):
        interpretation['overall_suitability'] = 'excellent'
    elif 'high' in [interpretation['temperature_status'], interpretation['humidity_status']] or \
         interpretation['rainfall_status'] in ['excessive', 'insufficient']:
        interpretation['overall_suitability'] = 'poor'
    else:
        interpretation['overall_suitability'] = 'moderate'
    
    return interpretation


def get_fertilizer_timing_recommendations(weather_data: Dict) -> Dict:
    """Get fertilizer timing recommendations based on weather"""
    recommendations = {
        'can_apply_fertilizer': True,
        'best_timing': 'morning',
        'application_method': 'broadcasting',
        'precautions': []
    }
    
    temp = weather_data.get('temperature', 25)
    humidity = weather_data.get('humidity', 60)
    rainfall = weather_data.get('rainfall', 0)
    wind_speed = weather_data.get('wind_speed', 5)
    
    # Check if conditions are suitable
    if rainfall > 10:
        recommendations['can_apply_fertilizer'] = False
        recommendations['precautions'].append('Heavy rainfall - fertilizer will be washed away')
    
    if wind_speed > 15:
        recommendations['application_method'] = 'drill'
        recommendations['precautions'].append('High wind - use drill application to prevent drift')
    
    if temp > 35:
        recommendations['best_timing'] = 'early_morning'
        recommendations['precautions'].append('High temperature - apply early morning to reduce volatilization')
    
    if humidity > 85:
        recommendations['precautions'].append('High humidity - increased risk of leaf burn')
    
    return recommendations


def assess_disease_risk(weather_data: Dict) -> Dict:
    """Assess disease risk based on weather conditions"""
    risk_assessment = {
        'overall_risk': 'low',
        'fungal_diseases': 'low',
        'bacterial_diseases': 'low',
        'viral_diseases': 'low',
        'high_risk_diseases': [],
        'preventive_measures': []
    }
    
    temp = weather_data.get('temperature', 25)
    humidity = weather_data.get('humidity', 60)
    rainfall = weather_data.get('rainfall', 0)
    
    # Fungal disease risk
    if humidity > 80 and temp >= 20 and temp <= 30:
        risk_assessment['fungal_diseases'] = 'high'
        risk_assessment['high_risk_diseases'].extend(['blast', 'sheath_blight', 'leaf_spot'])
        risk_assessment['preventive_measures'].append('Apply preventive fungicide')
    
    # Bacterial disease risk
    if rainfall > 20 and temp >= 25 and temp <= 35:
        risk_assessment['bacterial_diseases'] = 'medium'
        risk_assessment['high_risk_diseases'].append('bacterial_leaf_blight')
        risk_assessment['preventive_measures'].append('Monitor for bacterial symptoms')
    
    # Overall risk calculation
    if any(risk == 'high' for risk in [risk_assessment['fungal_diseases'], risk_assessment['bacterial_diseases']]):
        risk_assessment['overall_risk'] = 'high'
    elif any(risk == 'medium' for risk in [risk_assessment['fungal_diseases'], risk_assessment['bacterial_diseases']]):
        risk_assessment['overall_risk'] = 'medium'
    
    return risk_assessment


def analyze_weather_forecast(forecast_data: List[Dict]) -> Dict:
    """Analyze weather forecast for agricultural implications"""
    if not forecast_data:
        return {'status': 'no_data'}
    
    analysis = {
        'temperature_trend': 'stable',
        'rainfall_pattern': 'normal',
        'overall_conditions': 'favorable',
        'key_insights': [],
        'warnings': []
    }
    
    temperatures = [day.get('temperature', 25) for day in forecast_data]
    rainfall = [day.get('rainfall', 0) for day in forecast_data]
    
    # Temperature trend
    if len(temperatures) > 1:
        if temperatures[-1] > temperatures[0] + 3:
            analysis['temperature_trend'] = 'rising'
            analysis['key_insights'].append('Temperature rising - monitor crop stress')
        elif temperatures[-1] < temperatures[0] - 3:
            analysis['temperature_trend'] = 'falling'
            analysis['key_insights'].append('Temperature falling - adjust irrigation')
    
    # Rainfall pattern
    total_rainfall = sum(rainfall)
    if total_rainfall > 100:
        analysis['rainfall_pattern'] = 'heavy'
        analysis['warnings'].append('Heavy rainfall expected - delay field operations')
    elif total_rainfall < 10:
        analysis['rainfall_pattern'] = 'dry'
        analysis['warnings'].append('Dry period expected - plan irrigation')
    
    # Check for extreme conditions
    max_temp = max(temperatures)
    min_temp = min(temperatures)
    
    if max_temp > 38:
        analysis['warnings'].append('High temperature stress expected')
        analysis['overall_conditions'] = 'stressful'
    
    if min_temp < 10:
        analysis['warnings'].append('Low temperature stress expected')
        analysis['overall_conditions'] = 'stressful'
    
    return analysis


def identify_fertilizer_windows(forecast_data: List[Dict]) -> List[Dict]:
    """Identify optimal windows for fertilizer application"""
    windows = []
    
    for i, day in enumerate(forecast_data):
        temp = day.get('temperature', 25)
        rainfall = day.get('rainfall', 0)
        humidity = day.get('humidity', 60)
        wind_speed = day.get('wind_speed', 5)
        
        # Check if conditions are suitable
        suitable = True
        reasons = []
        
        if rainfall > 10:
            suitable = False
            reasons.append('Heavy rainfall')
        
        if wind_speed > 15:
            suitable = False
            reasons.append('High wind')
        
        if temp > 38 or temp < 15:
            suitable = False
            reasons.append('Extreme temperature')
        
        if suitable:
            windows.append({
                'date': day.get('date'),
                'suitability_score': calculate_suitability_score(temp, humidity, rainfall, wind_speed),
                'best_timing': 'early_morning' if temp > 30 else 'morning'
            })
    
    return windows


def get_irrigation_recommendations(forecast_data: List[Dict]) -> Dict:
    """Get irrigation recommendations based on forecast"""
    recommendations = {
        'irrigation_needed': False,
        'urgency': 'low',
        'amount_mm': 0,
        'timing': 'morning',
        'notes': []
    }
    
    total_rainfall = sum(day.get('rainfall', 0) for day in forecast_data[:3])  # Next 3 days
    avg_temp = sum(day.get('temperature', 25) for day in forecast_data[:3]) / 3
    
    if total_rainfall < 10 and avg_temp > 30:
        recommendations['irrigation_needed'] = True
        recommendations['urgency'] = 'high'
        recommendations['amount_mm'] = 30
        recommendations['notes'].append('Hot and dry conditions - irrigation critical')
    elif total_rainfall < 20:
        recommendations['irrigation_needed'] = True
        recommendations['urgency'] = 'medium'
        recommendations['amount_mm'] = 20
        recommendations['notes'].append('Low rainfall - light irrigation recommended')
    
    return recommendations


def calculate_suitability_score(temp: float, humidity: float, rainfall: float, wind_speed: float) -> float:
    """Calculate suitability score for field operations"""
    score = 100
    
    # Temperature penalties
    if temp < 15 or temp > 35:
        score -= 20
    elif temp < 18 or temp > 32:
        score -= 10
    
    # Rainfall penalties
    if rainfall > 20:
        score -= 30
    elif rainfall > 10:
        score -= 15
    elif rainfall < 2:
        score -= 5
    
    # Wind penalties
    if wind_speed > 20:
        score -= 20
    elif wind_speed > 15:
        score -= 10
    
    # Humidity considerations
    if humidity > 90:
        score -= 10
    
    return max(0, score)


def get_season_dates(season: str, year: int) -> Dict:
    """Get start and end dates for a season"""
    if season == 'Kharif':
        return {
            'start_date': date(year, 6, 1),  # June 1
            'end_date': date(year, 10, 31)   # October 31
        }
    else:  # Rabi
        return {
            'start_date': date(year, 10, 1),  # October 1
            'end_date': date(year, 3, 31)     # March 31
        }


def get_seasonal_rainfall_data(district: str, season_dates: Dict) -> List[Dict]:
    """Get rainfall data for a specific season"""
    # This would integrate with actual weather API
    # For now, return mock data
    return [
        {'date': '2024-06-01', 'rainfall': 15.5},
        {'date': '2024-06-02', 'rainfall': 8.2},
        # ... more data
    ]


def analyze_rainfall_patterns(rainfall_data: List[Dict]) -> Dict:
    """Analyze rainfall patterns"""
    if not rainfall_data:
        return {'status': 'no_data'}
    
    rainfall_values = [day['rainfall'] for day in rainfall_data]
    total_rainfall = sum(rainfall_values)
    avg_rainfall = total_rainfall / len(rainfall_values)
    max_rainfall = max(rainfall_values)
    
    return {
        'total_rainfall': total_rainfall,
        'average_daily': avg_rainfall,
        'maximum_daily': max_rainfall,
        'rainy_days': len([r for r in rainfall_values if r > 2.5]),
        'pattern': 'normal' if 20 <= avg_rainfall <= 50 else 'abnormal'
    }


def get_crop_weather_requirements(crop_name: str, season: str) -> Dict:
    """Get weather requirements for a specific crop"""
    # This would come from a database of crop requirements
    crop_requirements = {
        'rice': {
            'optimal_temp_range': (20, 35),
            'optimal_humidity': (60, 80),
            'water_requirement': 'high',
            'sensitive_to': 'drought, flood'
        },
        'wheat': {
            'optimal_temp_range': (15, 25),
            'optimal_humidity': (50, 70),
            'water_requirement': 'medium',
            'sensitive_to': 'heat, frost'
        }
        # ... more crops
    }
    
    return crop_requirements.get(crop_name.lower(), {})


def calculate_crop_suitability_score(requirements: Dict, current_weather: Dict, forecast: List[Dict]) -> float:
    """Calculate suitability score for a crop"""
    score = 100
    
    if not requirements:
        return score
    
    current_temp = current_weather.get('temperature', 25)
    current_humidity = current_weather.get('humidity', 60)
    
    # Temperature suitability
    temp_range = requirements.get('optimal_temp_range', (15, 35))
    if current_temp < temp_range[0] or current_temp > temp_range[1]:
        score -= 30
    
    # Humidity suitability
    humidity_range = requirements.get('optimal_humidity', (50, 80))
    if current_humidity < humidity_range[0] or current_humidity > humidity_range[1]:
        score -= 20
    
    return max(0, score)


def classify_suitability(score: float) -> str:
    """Classify suitability score into categories"""
    if score >= 80:
        return 'excellent'
    elif score >= 60:
        return 'good'
    elif score >= 40:
        return 'moderate'
    else:
        return 'poor'


def get_crop_suitability_recommendations(score: float, requirements: Dict, weather: Dict) -> List[str]:
    """Get recommendations based on crop suitability"""
    recommendations = []
    
    if score < 60:
        recommendations.append("Current conditions not optimal - consider alternative crop")
        recommendations.append("If proceeding, implement protective measures")
    
    if weather.get('temperature', 25) > 35:
        recommendations.append("High temperature - ensure adequate irrigation")
    
    if weather.get('humidity', 60) < 40:
        recommendations.append("Low humidity - increased irrigation frequency needed")
    
    return recommendations


def assess_crop_weather_risks(requirements: Dict, current_weather: Dict, forecast: List[Dict]) -> Dict:
    """Assess weather-related risks for a crop"""
    risks = {
        'heat_stress': 'low',
        'drought_stress': 'low',
        'flood_risk': 'low',
        'disease_pressure': 'low'
    }
    
    temp = current_weather.get('temperature', 25)
    humidity = current_weather.get('humidity', 60)
    rainfall = current_weather.get('rainfall', 0)
    
    if temp > 35:
        risks['heat_stress'] = 'high'
    elif temp > 30:
        risks['heat_stress'] = 'medium'
    
    if rainfall < 5 and humidity < 40:
        risks['drought_stress'] = 'high'
    
    if rainfall > 50:
        risks['flood_risk'] = 'high'
    
    if humidity > 85:
        risks['disease_pressure'] = 'high'
    
    return risks


def calculate_weather_adjustments(current_weather: Dict, forecast: List[Dict]) -> Dict:
    """Calculate fertilizer adjustments based on weather"""
    adjustments = {
        'nitrogen_adjustment': 0,
        'phosphorus_adjustment': 0,
        'potassium_adjustment': 0,
        'timing_adjustment': 'none',
        'application_method_adjustment': 'none',
        'reasons': []
    }
    
    temp = current_weather.get('temperature', 25)
    rainfall = current_weather.get('rainfall', 0)
    humidity = current_weather.get('humidity', 60)
    
    # High temperature - reduce nitrogen to prevent volatilization
    if temp > 35:
        adjustments['nitrogen_adjustment'] = -10
        adjustments['timing_adjustment'] = 'early_morning'
        adjustments['reasons'].append('High temperature - reduce nitrogen, apply early morning')
    
    # High rainfall - delay application
    if rainfall > 20:
        adjustments['timing_adjustment'] = 'delay'
        adjustments['reasons'].append('Heavy rainfall - delay fertilizer application')
    
    # High humidity - increased disease risk
    if humidity > 85:
        adjustments['application_method_adjustment'] = 'drill'
        adjustments['reasons'].append('High humidity - use drill application to reduce leaf exposure')
    
    return adjustments


def get_weather_based_application_recommendations(current_weather: Dict, forecast: List[Dict]) -> List[str]:
    """Get application recommendations based on weather"""
    recommendations = []
    
    temp = current_weather.get('temperature', 25)
    rainfall = current_weather.get('rainfall', 0)
    
    if temp > 35:
        recommendations.append("Apply fertilizers early morning to reduce volatilization loss")
    
    if rainfall > 10:
        recommendations.append("Delay fertilizer application until after rainfall")
    
    # Check forecast for next 3 days
    forecast_rainfall = sum(day.get('rainfall', 0) for day in forecast[:3])
    if forecast_rainfall > 30:
        recommendations.append("Heavy rainfall expected - consider split application")
    
    return recommendations


def assess_weather_risk_factors(current_weather: Dict, forecast: List[Dict]) -> Dict:
    """Assess weather-related risk factors"""
    risks = {
        'volatilization_risk': 'low',
        'leaching_risk': 'low',
        'runoff_risk': 'low',
        'overall_risk': 'low'
    }
    
    temp = current_weather.get('temperature', 25)
    rainfall = current_weather.get('rainfall', 0)
    
    if temp > 35:
        risks['volatilization_risk'] = 'high'
    
    if rainfall > 30:
        risks['leaching_risk'] = 'high'
        risks['runoff_risk'] = 'high'
    
    if any(risk == 'high' for risk in [risks['volatilization_risk'], risks['leaching_risk'], risks['runoff_risk']]):
        risks['overall_risk'] = 'high'
    
    return risks


def assess_weather_related_disease_risks(current_weather: Dict, forecast: List[Dict]) -> Dict:
    """Assess disease risks based on weather"""
    risks = {
        'blast_risk': 'low',
        'blight_risk': 'low',
        'sheath_blight_risk': 'low',
        'overall_risk': 'low'
    }
    
    temp = current_weather.get('temperature', 25)
    humidity = current_weather.get('humidity', 60)
    rainfall = current_weather.get('rainfall', 0)
    
    # Blast risk (high humidity, moderate temp)
    if humidity > 85 and 20 <= temp <= 30:
        risks['blast_risk'] = 'high'
    
    # Blight risk (high rainfall, high humidity)
    if rainfall > 15 and humidity > 80:
        risks['blight_risk'] = 'high'
    
    # Sheath blight risk (high humidity, high temp)
    if humidity > 90 and temp > 28:
        risks['sheath_blight_risk'] = 'high'
    
    return risks


def identify_high_risk_periods(forecast: List[Dict]) -> List[Dict]:
    """Identify high-risk periods for disease"""
    high_risk_periods = []
    
    for day in forecast:
        temp = day.get('temperature', 25)
        humidity = day.get('humidity', 60)
        rainfall = day.get('rainfall', 0)
        
        risk_score = 0
        
        if humidity > 85:
            risk_score += 3
        elif humidity > 75:
            risk_score += 2
        
        if rainfall > 10:
            risk_score += 2
        elif rainfall > 5:
            risk_score += 1
        
        if 20 <= temp <= 30:
            risk_score += 1
        
        if risk_score >= 4:
            high_risk_periods.append({
                'date': day.get('date'),
                'risk_score': risk_score,
                'conditions': {'temperature': temp, 'humidity': humidity, 'rainfall': rainfall}
            })
    
    return high_risk_periods


def get_disease_preventive_recommendations(disease_risks: Dict) -> List[str]:
    """Get preventive recommendations based on disease risks"""
    recommendations = []
    
    if disease_risks.get('blast_risk') == 'high':
        recommendations.append("Apply preventive fungicide for blast")
        recommendations.append("Ensure proper field drainage")
    
    if disease_risks.get('blight_risk') == 'high':
        recommendations.append("Monitor for bacterial blight symptoms")
        recommendations.append("Avoid excessive nitrogen application")
    
    if disease_risks.get('sheath_blight_risk') == 'high':
        recommendations.append("Apply fungicide for sheath blight")
        recommendations.append("Reduce plant density if possible")
    
    if disease_risks.get('overall_risk') == 'high':
        recommendations.append("Increase field scouting frequency")
        recommendations.append("Prepare fungicide application plan")
    
    return recommendations


def calculate_overall_alert_level(disease_risks: Dict) -> str:
    """Calculate overall alert level"""
    high_risks = sum(1 for risk in disease_risks.values() if risk == 'high')
    medium_risks = sum(1 for risk in disease_risks.values() if risk == 'medium')
    
    if high_risks >= 2:
        return 'high'
    elif high_risks >= 1 or medium_risks >= 2:
        return 'medium'
    else:
        return 'low'
