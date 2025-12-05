"""
Utility functions for notifications
"""
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
import requests

def send_weather_alert(user_phone: str, weather_data: Dict[str, Any], field_name: str) -> bool:
    """Send weather alert notification"""
    try:
        # This would integrate with SMS service or push notification service
        # For now, we'll just return True
        message = f"Weather Alert for {field_name}: {weather_data.get('description', 'Weather change detected')}"
        print(f"Sending weather alert to {user_phone}: {message}")
        return True
    except Exception as e:
        print(f"Error sending weather alert: {str(e)}")
        return False

def send_crop_recommendation(user_phone: str, crop_type: str, recommendations: Dict[str, Any]) -> bool:
    """Send crop recommendation notification"""
    try:
        message = f"New recommendations for {crop_type}: {recommendations.get('summary', 'Check your app for details')}"
        print(f"Sending crop recommendation to {user_phone}: {message}")
        return True
    except Exception as e:
        print(f"Error sending crop recommendation: {str(e)}")
        return False

def create_fertilizer_notification(soil_data: Dict[str, Any], field_name: str) -> Dict[str, Any]:
    """Create fertilizer recommendation notification data"""
    recommendations = []
    
    # Nitrogen recommendations
    if soil_data.get("nitrogen", 0) < 20:
        recommendations.append("Apply nitrogen-rich fertilizer")
    
    # Phosphorus recommendations
    if soil_data.get("phosphorus", 0) < 15:
        recommendations.append("Add phosphorus supplement")
    
    # Potassium recommendations
    if soil_data.get("potassium", 0) < 15:
        recommendations.append("Include potassium in fertilizer mix")
    
    # pH recommendations
    ph = soil_data.get("ph", 7.0)
    if ph < 6.0:
        recommendations.append("Soil is acidic - consider lime application")
    elif ph > 7.5:
        recommendations.append("Soil is alkaline - consider sulfur application")
    
    return {
        "title": "Fertilizer Recommendations",
        "message": f"For {field_name}: " + "; ".join(recommendations) if recommendations else "Soil nutrients are balanced",
        "recommendations": recommendations,
        "priority": "high" if len(recommendations) > 2 else "normal"
    }

def create_weather_notification(weather_data: Dict[str, Any], field_name: str) -> Dict[str, Any]:
    """Create weather notification data"""
    notifications = []
    
    # Rain alerts
    if weather_data.get("rain_chance", 0) > 70:
        notifications.append("High chance of rain - delay fertilizer application")
    
    # Temperature alerts
    temp = weather_data.get("temperature", 25)
    if temp > 35:
        notifications.append("High temperature - ensure adequate irrigation")
    elif temp < 10:
        notifications.append("Low temperature - protect sensitive crops")
    
    # Humidity alerts
    humidity = weather_data.get("humidity", 50)
    if humidity > 80:
        notifications.append("High humidity - watch for fungal diseases")
    
    return {
        "title": "Weather Alert",
        "message": f"For {field_name}: " + "; ".join(notifications) if notifications else "Weather conditions are favorable",
        "alerts": notifications,
        "priority": "high" if len(notifications) > 1 else "normal"
    }
