"""
Weather-Based Agricultural Recommendation API
Provides comprehensive weather-based recommendations for farming
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional, Dict
from datetime import datetime, date, timedelta
import logging

from app.database import get_db
from app.models.user import User
from app.models.field import Field
from app.ml_models.weather_recommender import get_weather_recommendations
from app.utils.weather_utils import get_current_weather, get_weather_forecast
from app.api.deps import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/weather-recommendations/{field_id}")
async def get_field_weather_recommendations(
    field_id: str,
    days: int = Query(default=7, ge=1, le=14, description="Number of forecast days"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get comprehensive weather-based agricultural recommendations for a field
    
    Args:
        field_id: Field UUID
        days: Number of forecast days to consider (1-14)
        db: Database session
        current_user: Authenticated user
        
    Returns:
        Comprehensive weather-based recommendations
    """
    try:
        # Validate field access
        field = db.query(Field).filter(
            Field.field_id == field_id,
            Field.user_id == current_user.user_id
        ).first()
        
        if not field:
            raise HTTPException(
                status_code=404,
                detail="Field not found or access denied"
            )
        
        # Get crop and field information
        crop_type = field.current_crop or "rice"
        area_acres = float(field.area_ha) * 2.47105  # Convert ha to acres
        
        # Get weather data (using mock location for now)
        district = "NTR"  # Could be from field location data
        mandal = "Vijayawada"  # Could be from field location data
        
        current_weather = get_current_weather(district, mandal)
        forecast_data = get_weather_forecast(district, mandal, days)
        
        # Generate weather recommendations
        recommendations = get_weather_recommendations(
            crop_type=crop_type,
            current_weather=current_weather.get('weather', {}),
            forecast_data=forecast_data,
            field_area_acres=area_acres
        )
        
        # Add field information
        recommendations['field_info'] = {
            'field_id': field_id,
            'crop_type': crop_type,
            'area_acres': area_acres,
            'area_ha': field.area_ha,
            'location': {
                'district': district,
                'mandal': mandal
            }
        }
        
        # Add current weather summary
        recommendations['current_weather'] = current_weather.get('weather', {})
        
        # Add forecast summary
        recommendations['forecast_summary'] = {
            'total_days': len(forecast_data),
            'forecast_data': forecast_data
        }
        
        return {
            'status': 'success',
            'timestamp': datetime.now().isoformat(),
            'recommendations': recommendations
        }
        
    except Exception as e:
        logger.error(f"Error generating weather recommendations: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error generating weather recommendations: {str(e)}"
        )

@router.get("/weather-alerts/{field_id}")
async def get_field_weather_alerts(
    field_id: str,
    days: int = Query(default=3, ge=1, le=7, description="Days to check for alerts"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get weather alerts for a field
    
    Args:
        field_id: Field UUID
        days: Number of days to check for alerts
        db: Database session
        current_user: Authenticated user
        
    Returns:
        Weather alerts and warnings
    """
    try:
        # Validate field access
        field = db.query(Field).filter(
            Field.field_id == field_id,
            Field.user_id == current_user.user_id
        ).first()
        
        if not field:
            raise HTTPException(
                status_code=404,
                detail="Field not found or access denied"
            )
        
        # Get weather data
        district = "NTR"
        mandal = "Vijayawada"
        
        current_weather = get_current_weather(district, mandal)
        forecast_data = get_weather_forecast(district, mandal, days)
        
        # Generate alerts
        alerts = generate_weather_alerts(current_weather, forecast_data, field.current_crop or "rice")
        
        return {
            'status': 'success',
            'field_id': field_id,
            'crop_type': field.current_crop or "rice",
            'timestamp': datetime.now().isoformat(),
            'alerts': alerts,
            'current_conditions': current_weather.get('weather', {}),
            'forecast_summary': {
                'days_analyzed': len(forecast_data),
                'forecast_data': forecast_data[:days]
            }
        }
        
    except Exception as e:
        logger.error(f"Error generating weather alerts: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error generating weather alerts: {str(e)}"
        )

@router.get("/irrigation-advisory/{field_id}")
async def get_irrigation_advisory(
    field_id: str,
    days: int = Query(default=5, ge=1, le=10, description="Days to consider for irrigation planning"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get irrigation recommendations based on weather conditions
    
    Args:
        field_id: Field UUID
        days: Number of days to consider
        db: Database session
        current_user: Authenticated user
        
    Returns:
        Irrigation recommendations and schedule
    """
    try:
        # Validate field access
        field = db.query(Field).filter(
            Field.field_id == field_id,
            Field.user_id == current_user.user_id
        ).first()
        
        if not field:
            raise HTTPException(
                status_code=404,
                detail="Field not found or access denied"
            )
        
        # Get weather data
        district = "NTR"
        mandal = "Vijayawada"
        
        current_weather = get_current_weather(district, mandal)
        forecast_data = get_weather_forecast(district, mandal, days)
        
        # Generate irrigation recommendations
        irrigation_advisory = generate_irrigation_advisory(
            current_weather, forecast_data, field.current_crop or "rice", 
            float(field.area_ha) * 2.47105
        )
        
        return {
            'status': 'success',
            'field_id': field_id,
            'crop_type': field.current_crop or "rice",
            'area_acres': float(field.area_ha) * 2.47105,
            'timestamp': datetime.now().isoformat(),
            'irrigation_advisory': irrigation_advisory,
            'weather_summary': {
                'current': current_weather.get('weather', {}),
                'forecast_days': len(forecast_data)
            }
        }
        
    except Exception as e:
        logger.error(f"Error generating irrigation advisory: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error generating irrigation advisory: {str(e)}"
        )

@router.get("/field-operations/{field_id}")
async def get_field_operations_advisory(
    field_id: str,
    days: int = Query(default=3, ge=1, le=7, description="Days to consider for field operations"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get field operations suitability based on weather conditions
    
    Args:
        field_id: Field UUID
        days: Number of days to consider
        db: Database session
        current_user: Authenticated user
        
    Returns:
        Field operations recommendations and suitability
    """
    try:
        # Validate field access
        field = db.query(Field).filter(
            Field.field_id == field_id,
            Field.user_id == current_user.user_id
        ).first()
        
        if not field:
            raise HTTPException(
                status_code=404,
                detail="Field not found or access denied"
            )
        
        # Get weather data
        district = "NTR"
        mandal = "Vijayawada"
        
        current_weather = get_current_weather(district, mandal)
        forecast_data = get_weather_forecast(district, mandal, days)
        
        # Generate field operations recommendations
        from app.ml_models.weather_recommender import WeatherBasedRecommender
        recommender = WeatherBasedRecommender()
        field_operations = recommender._assess_field_operations(current_weather.get('weather', {}), forecast_data)
        
        return {
            'status': 'success',
            'field_id': field_id,
            'crop_type': field.current_crop or "rice",
            'timestamp': datetime.now().isoformat(),
            'field_operations': field_operations,
            'weather_summary': {
                'current': current_weather.get('weather', {}),
                'forecast_days': len(forecast_data)
            },
            'recommendations': generate_field_operation_recommendations(field_operations)
        }
        
    except Exception as e:
        logger.error(f"Error generating field operations advisory: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error generating field operations advisory: {str(e)}"
        )

def generate_weather_alerts(current_weather: Dict, forecast_data: List[Dict], crop_type: str) -> Dict:
    """Generate weather alerts for crops"""
    alerts = {
        'immediate_alerts': [],
        'forecast_alerts': [],
        'risk_level': 'low',
        'recommendations': []
    }
    
    current_temp = current_weather.get('weather', {}).get('temperature', 25)
    current_humidity = current_weather.get('weather', {}).get('humidity', 60)
    current_rainfall = current_weather.get('weather', {}).get('rainfall', 0)
    
    # Immediate alerts
    if current_temp > 38:
        alerts['immediate_alerts'].append({
            'type': 'extreme_heat',
            'severity': 'high',
            'message': f'Extreme temperature: {current_temp}°C',
            'recommendation': 'Provide shade and increase irrigation'
        })
    
    if current_rainfall > 50:
        alerts['immediate_alerts'].append({
            'type': 'heavy_rainfall',
            'severity': 'high',
            'message': f'Heavy rainfall: {current_rainfall}mm',
            'recommendation': 'Avoid field operations, ensure drainage'
        })
    
    if current_humidity > 90:
        alerts['immediate_alerts'].append({
            'type': 'high_humidity',
            'severity': 'medium',
            'message': f'Very high humidity: {current_humidity}%',
            'recommendation': 'Monitor for fungal diseases'
        })
    
    # Forecast alerts
    for day in forecast_data[:3]:
        day_temp = day.get('temperature', 25)
        day_rainfall = day.get('rainfall', 0)
        day_rainfall_prob = day.get('rainfall_probability', 0)
        
        if day_temp > 38:
            alerts['forecast_alerts'].append({
                'type': 'heat_wave_forecast',
                'date': day.get('date'),
                'severity': 'high',
                'message': f'Heat wave expected: {day_temp}°C',
                'recommendation': 'Prepare heat protection measures'
            })
        
        if day_rainfall_prob > 80:
            alerts['forecast_alerts'].append({
                'type': 'heavy_rain_forecast',
                'date': day.get('date'),
                'severity': 'high',
                'message': f'Heavy rain likely: {day_rainfall_prob}% chance',
                'recommendation': 'Delay fertilizer application, prepare drainage'
            })
    
    # Calculate overall risk level
    total_alerts = len(alerts['immediate_alerts']) + len(alerts['forecast_alerts'])
    high_severity_alerts = [a for a in alerts['immediate_alerts'] + alerts['forecast_alerts'] if a.get('severity') == 'high']
    
    if len(high_severity_alerts) > 0:
        alerts['risk_level'] = 'high'
    elif total_alerts > 2:
        alerts['risk_level'] = 'medium'
    else:
        alerts['risk_level'] = 'low'
    
    # Generate recommendations
    if alerts['risk_level'] == 'high':
        alerts['recommendations'].extend([
            'Monitor crops intensively',
            'Postpone field operations if necessary',
            'Implement protective measures immediately'
        ])
    elif alerts['risk_level'] == 'medium':
        alerts['recommendations'].extend([
            'Increase monitoring frequency',
            'Be prepared to adjust field operations',
            'Review irrigation and fertilizer schedules'
        ])
    
    return alerts

def generate_irrigation_advisory(current_weather: Dict, forecast_data: List[Dict], 
                                crop_type: str, area_acres: float) -> Dict:
    """Generate irrigation recommendations"""
    from app.ml_models.weather_recommender import WeatherBasedRecommender
    recommender = WeatherBasedRecommender()
    
    return recommender._generate_irrigation_recommendations(
        current_weather.get('weather', {}), forecast_data, crop_type, area_acres
    )

def generate_field_operation_recommendations(field_operations: Dict) -> List[str]:
    """Generate recommendations based on field operations assessment"""
    recommendations = []
    
    for operation, assessment in field_operations.items():
        suitability = assessment.get('suitability', 'moderate')
        reason = assessment.get('reason', '')
        
        if suitability == 'excellent':
            recommendations.append(f"{operation.replace('_', ' ').title()}: Excellent conditions - proceed as planned")
        elif suitability == 'good':
            recommendations.append(f"{operation.replace('_', ' ').title()}: Good conditions - suitable for operations")
        elif suitability == 'moderate':
            recommendations.append(f"{operation.replace('_', ' ').title()}: Moderate conditions - proceed with caution")
        elif suitability == 'poor':
            recommendations.append(f"{operation.replace('_', ' ').title()}: Poor conditions - avoid operations")
    
    return recommendations
