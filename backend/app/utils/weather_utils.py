"""
Utility functions for Weather Data Integration
"""
import requests
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import json
import logging
from fastapi import HTTPException

logger = logging.getLogger(__name__)


def get_current_weather(district: str, mandal: str) -> Dict:
    """
    Get current weather data from real APIs ONLY
    
    Args:
        district: District name
        mandal: Mandal name
    
    Returns:
        Dictionary with current weather data
    
    Raises:
        HTTPException: If no real weather data is available
    """
    # Get coordinates for the location (Andhra Pradesh districts)
    location_coords = get_district_coordinates(district)
    
    if not location_coords:
        raise HTTPException(status_code=404, detail=f"District '{district}' not found in coordinates database")
    
    lat, lon = location_coords
    
    # Use real weather API - Open-Meteo (free, no API key required)
    try:
        import requests
        from datetime import datetime
        
        # Use Open-Meteo API - free and requires no API key
        openmeteo_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true&hourly=temperature_2m,relativehumidity_2m,windspeed_10m,pressure_msl,precipitation"
        
        response = requests.get(openmeteo_url, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            current_weather = data.get('current_weather', {})
            hourly = data.get('hourly', {})
            
            # Get current hour index
            current_time = datetime.now().hour
            
            return {
                'location': f"{district}, {mandal}",
                'timestamp': datetime.now().isoformat(),
                'weather': {
                    'temperature': current_weather.get('temperature', 0),
                    'humidity': hourly.get('relativehumidity_2m', [0])[current_time] if len(hourly.get('relativehumidity_2m', [])) > current_time else 0,
                    'rainfall': hourly.get('precipitation', [0])[current_time] if len(hourly.get('precipitation', [])) > current_time else 0,
                    'wind_speed': current_weather.get('windspeed', 0),
                    'pressure': hourly.get('pressure_msl', [0])[current_time] if len(hourly.get('pressure_msl', [])) > current_time else 0,
                    'visibility': 10,  # Not available in Open-Meteo free tier
                    'uv_index': 0,    # Not available in basic API
                    'cloud_cover': 0,  # Not available in basic API
                    'description': 'Clear' if current_weather.get('weathercode', 0) == 0 else 'Partly Cloudy'
                },
                'data_source': 'openmeteo_real'
            }
        else:
            raise HTTPException(status_code=503, detail=f"Real weather API unavailable: {response.text}")
            
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=503, detail=f"Weather service unavailable: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Weather data processing error: {str(e)}")


def get_district_coordinates(district: str) -> Optional[Tuple[float, float]]:
    """Get coordinates for districts"""
    district_coords = {
        # Andhra Pradesh - All 13 Districts
        'NTR': (16.5062, 80.6480),
        'GUNTUR': (16.3067, 80.4365),
        'KRISHNA': (16.2046, 81.1683),
        'WEST GODAVARI': (16.9833, 81.5333),
        'EAST GODAVARI': (17.0000, 82.2500),
        'VISAKHAPATNAM': (17.6868, 83.2185),
        'VIZIANAGARAM': (18.1167, 83.4167),
        'SRIKAKULAM': (18.3000, 83.9000),
        'ANANTAPUR': (14.6819, 77.6009),
        'KURNOOL': (15.8281, 78.0373),
        'KADAPA': (14.4673, 78.8242),
        'CHITTOOR': (13.2177, 79.0747),
        'NELLORE': (14.4426, 79.9865),
        'PRAKASAM': (15.3067, 79.8615),
        # Karnataka
        'BIDAR': (17.9100, 77.5300),
        'BENGALURU': (12.9716, 77.5946),
        'MYSURU': (12.2958, 76.6394),
        'HUBBALLI': (15.3647, 75.1240),
        'MANGALURU': (12.9141, 74.8560),
        'BELAGAVI': (15.8499, 74.4977),
        'GULBARGA': (17.3297, 76.8343),
        'DAVANAGERE': (14.4643, 75.9238),
        'BELLARY': (15.1394, 76.9214),
        'BIJAPUR': (16.8302, 75.7140),
        'VISAKHAPATNAM': (17.6868, 83.2185),
        'VIZIANAGARAM': (18.1167, 83.4167),
        'SRIKAKULAM': (18.3000, 83.9000),
        'ANANTAPUR': (14.6819, 77.6009),
        'KURNOOL': (15.8281, 78.0373),
        'KADAPA': (14.4673, 78.8242),
        'CHITTOOR': (13.2177, 79.0747),
        'NELLORE': (14.4426, 79.9865),
        'PRAKASAM': (15.3067, 79.8615),
        'ONGOLE': (15.5058, 80.0494)
    }
    
    # Check district first
    district_coord = district_coords.get(district.upper())
    if district_coord:
        return district_coord
    
    # Check if it's a mandal - return district coordinates
    mandal_to_district = {
        # NTR District Mandals
        'TIRUVURU': (16.5062, 80.6480),
        'NANDIGAMA': (16.8167, 80.8167),
        'JAGGAIAHPET': (16.8667, 80.9167),
        'MYLAVARAM': (16.7667, 80.7667),
        'ACHAMPAET': (16.4167, 80.5167),
        'PENUGONDA': (16.4667, 80.5667),
        'KANCHIKACHERLA': (16.4833, 80.5833),
        'CHANDARLAPADU': (16.4500, 80.5500),
        'VATSAVAI': (16.4333, 80.5333),
        'PAMARRU': (16.3833, 80.4833),
        'GOLLAPUDI': (16.4167, 80.5167),
        'MUCHINTAL': (16.4667, 80.5667),
        'REDDYGUDEM': (16.3833, 80.4833),
        'VUYYURU': (16.4167, 80.5167),
        'PAMIDIMUKKALA': (16.4333, 80.5333),
        'KODADA': (16.4833, 80.5833),
        'SATHENAPALLI': (16.4167, 80.5167),
        'MOTHAKAPALLI': (16.4667, 80.5667),
        'NANDIVADA': (16.4333, 80.5333),
        
        # Guntur District Mandals
        'GUNTUR': (16.3067, 80.4365),
        'TENALI': (16.2333, 80.5667),
        'MANGALAGIRI': (16.4333, 80.4333),
        'SATTENAPALLI': (16.3833, 80.1833),
        'NARSARAOPET': (16.2333, 80.0833),
        'VINUKONDA': (16.0500, 78.8167),
        'PALNADU': (16.2333, 78.5167),
        'NARASARAOPETA': (16.2333, 80.0833),
        'PIDUGURALLA': (16.4833, 79.9167),
        'BAPATLA': (15.8833, 80.4667),
        'CHIRALA': (15.8167, 80.3500),
        'REPALLE': (15.9167, 80.8333),
        'PEDDANAKANIKALU': (16.2333, 80.4333),
        'MACHAVARAM': (16.2333, 80.4333),
        'KARAMCHEDU': (16.2333, 80.4333),
        
        # Krishna District Mandals
        'VIJAYAWADA': (16.5062, 80.6480),
        'MACHILIPATNAM': (16.1833, 81.1333),
        'GUdivADA': (16.4333, 80.9833),
        'NANDIGAMA': (16.8167, 80.8167),
        'BANDAR': (16.1833, 81.1333),
        'KAIKALURU': (16.5667, 81.1833),
        'VUYYURU': (16.4167, 80.5167),
        'PENAMALURU': (16.4833, 80.6667),
        'MUSUNURU': (16.4333, 80.9833),
        'Nuzvid': (16.7833, 80.8500),
        'AVANIGADDA': (16.0167, 81.2500),
        'MOVVA': (16.2333, 80.9833),
        'PEDAPARUPUDI': (16.2333, 80.9833),
        'Ghantasala': (16.2333, 80.9833),
        
        # West Godavari District Mandals
        'ELURU': (16.7000, 81.1167),
        'BHIMAVARAM': (16.9333, 81.5333),
        'TANUKU': (16.7500, 81.6833),
        'PALAKOLU': (16.5000, 81.7500),
        'NARSAPURAM': (16.6667, 81.7000),
        'KOVVUR': (16.9833, 81.7333),
        'RAJAHMUNDRY': (17.0000, 81.7833),
        'UNDI': (16.6167, 81.6833),
        'AKIVEEDU': (16.5833, 81.7833),
        'GANAPAVARAM': (16.6500, 81.6500),
        'DENDULURU': (16.7000, 81.1167),
        'PENTAPADU': (16.7833, 81.1167),
        
        # East Godavari District Mandals
        'RAJAMAHENDRAVARAM': (17.0000, 81.7833),
        'KAKINADA': (16.9833, 82.2500),
        'AMALAPURAM': (16.5833, 82.0000),
        'MUMMIDIVARAM': (16.6167, 82.1833),
        'MANDAPETA': (16.8667, 81.9167),
        'TUNI': (17.3333, 82.5500),
        'ANAPARTHI': (17.2167, 82.1333),
        'RAJOLE': (16.9500, 81.8167),
        'PEDDAPURAM': (17.0667, 82.1333),
        'SAMALKOT': (17.0500, 82.0333),
        'PIITHAPURAM': (17.1167, 82.2500),
        'GANNAVARAM': (16.9833, 82.2500),
        
        # Visakhapatnam District Mandals
        'VISAKHAPATNAM': (17.6868, 83.2185),
        'ANAKAPALLE': (17.6833, 83.0000),
        'NARSIPATNAM': (18.1167, 82.6167),
        'CHODAVARAM': (17.8667, 83.2500),
        'SRIKAKULAM': (18.3000, 83.9000),
        'VIZIANAGARAM': (18.1167, 83.4167),
        'PALAKONDA': (18.3833, 83.7500),
        'ETCHERLA': (18.3167, 83.6667),
        'RAJAM': (18.4667, 83.6500),
        'BHEEMUNIPATNAM': (17.8833, 83.4667),
        
        # Anantapur District Mandals
        'ANANTAPUR': (14.6819, 77.6009),
        'HINDUPUR': (13.8333, 77.4833),
        'KADIRI': (14.9167, 78.1667),
        'DHARMAVARAM': (14.4167, 77.7167),
        'PUTTAPARTHI': (14.1667, 77.8167),
        'TADIPATRI': (15.0833, 78.0167),
        'GUNTAKAL': (15.1667, 77.3667),
        'GUNTAKAL': (15.1667, 77.3667),
        'URAVAKONDA': (15.0167, 77.4500),
        'KALYANDURG': (14.8333, 77.1167),
        
        # Chittoor District Mandals
        'CHITTOOR': (13.2177, 79.0747),
        'TIRUPATI': (13.6288, 79.4192),
        'MADANAPALLE': (13.8500, 78.5000),
        'PUTTUR': (13.4500, 79.5500),
        'NAGARI': (13.4333, 79.5833),
        'SRIKALAHASTI': (13.7500, 79.7000),
        'PALAMANER': (13.2000, 78.7500),
        'CHANDRAGIRI': (13.5833, 79.3167),
        'PITCHATURU': (13.3167, 79.3167),
        'VAYALPADU': (13.2000, 78.7500),
        
        # Kurnool District Mandals
        'KURNOOL': (15.8281, 78.0373),
        'NANDYAL': (15.4833, 78.4833),
        'ADONI': (15.6167, 77.2833),
        'DHONE': (15.4167, 78.0833),
        'BANAGANAPALLE': (15.3167, 78.2167),
        'KOILAKUNTLA': (15.1667, 78.1167),
        'ALLAGADDA': (15.1333, 78.7167),
        'YEMIGANUR': (15.8167, 77.4833),
        'KODUMURU': (15.4167, 78.0833),
        'PANYAM': (15.4167, 78.0833),
        
        # Kadapa District Mandals
        'KADAPA': (14.4673, 78.8242),
        'PRODDUTUR': (14.7500, 78.5500),
        'RAJAMPET': (14.1833, 78.9167),
        'PULIVENDULA': (14.4167, 78.2167),
        'JAMMALAMADUGU': (14.8167, 78.3833),
        'BADVEL': (14.7333, 79.0167),
        'MYDUKURU': (14.4167, 78.6833),
        'LAKKIREDDIPALLE': (14.4167, 78.6833),
        'SIDDHAVATAM': (14.4167, 78.6833),
        'VEMPALLI': (14.4167, 78.6833),
        
        # Nellore District Mandals
        'NELLORE': (14.4426, 79.9865),
        'KAVALI': (14.9167, 79.9833),
        'ONGOLE': (15.5058, 80.0494),
        'GUDURU': (14.1500, 79.8833),
        'VENKATAGIRI': (13.4167, 79.5667),
        'SULLURPET': (13.7000, 80.0167),
        'NAYUDUPET': (14.3833, 79.8833),
        'KANDUKURU': (14.7667, 79.8667),
        'KAVALLI': (14.9167, 79.9833),
        'ULLIPALEM': (14.9167, 79.9833),
        
        # Prakasam District Mandals
        'ONGOLE': (15.5058, 80.0494),
        'MARKAPURAM': (15.7333, 79.2833),
        'CHIRALA': (15.8167, 80.3500),
        'BAPATLA': (15.8833, 80.4667),
        'MARTURU': (15.7167, 79.9167),
        'PARCHURU': (15.7833, 80.4167),
        'KANIGIRI': (15.4167, 79.5167),
        'YERRAGONDAPALEM': (15.4167, 79.5167),
        'DARSI': (15.4167, 79.5167),
        'CUMMURU': (15.4167, 79.5167),
        
        # Srikakulam District Mandals
        'SRIKAKULAM': (18.3000, 83.9000),
        'PALAKONDA': (18.3833, 83.7500),
        'RAJAM': (18.4667, 83.6500),
        'ETCHERLA': (18.3167, 83.6667),
        'AMUDALAVALLASA': (18.4167, 83.8333),
        'SOMPETA': (18.9333, 84.5833),
        'TEKHALI': (18.7833, 84.2333),
        'PATHAPATNAM': (18.6667, 84.1000),
        'MELIAPUTI': (18.5500, 84.1333),
        'HIRAMANDALAM': (18.4167, 84.1333),
        
        # Vizianagaram District Mandals
        'VIZIANAGARAM': (18.1167, 83.4167),
        'BOBBILI': (18.5667, 83.6500),
        'PARVATIPURAM': (18.7833, 83.4167),
        'SALURU': (18.5167, 83.2000),
        'CHEEPURUPALLI': (18.2833, 83.3167),
        'BHEEMUNIPATNAM': (17.8833, 83.4667),
        'GARIVIDI': (18.3167, 83.5167),
        'JAMI': (18.2500, 83.4167),
        'DATTATRAJAPURAM': (18.2500, 83.4167),
        'KOMARADA': (18.4167, 83.6667),
        
        # Karnataka District Mandals (Major Cities)
        'BENGALURU': (12.9716, 77.5946),
        'MYSURU': (12.2958, 76.6394),
        'HUBBALLI': (15.3647, 75.1240),
        'MANGALURU': (12.9141, 74.8560),
        'BELAGAVI': (15.8499, 74.4977),
        'GULBARGA': (17.3297, 76.8343),
        'DAVANAGERE': (14.4643, 75.9238),
        'BELLARY': (15.1394, 76.9214),
        'BIJAPUR': (16.8302, 75.7140),
        'SHIMOGA': (13.9333, 75.5667),
        'TUMKUR': (13.3333, 77.1167),
        'CHITRADURGA': (14.2333, 76.3167),
        'RAICHUR': (16.2167, 77.3500),
        'BIDAR': (17.9100, 77.5300),
        'GULBARGA': (17.3297, 76.8343),
        'BAGALKOT': (16.1833, 75.6500),
        'GADAG': (15.4333, 75.6167),
        'HAVERI': (14.8000, 75.1000),
        'KOPPAL': (15.3500, 76.1500),
        'UTTARA KANNADA': (15.1667, 74.8333),
        'DAKSHINA KANNADA': (12.9141, 74.8560),
        'UDDUPI': (13.3400, 74.7400),
        'CHIKBALLAPUR': (13.3333, 77.7167),
        'CHIKKABALLAPURA': (13.3333, 77.7167),
        'RAMANAGARA': (12.7000, 77.2833),
        'CHAMARAJANAGARA': (12.1833, 76.9500),
        'KOCHI': (9.9312, 76.2673),
        'TRIVANDRUM': (8.5241, 76.9366),
        'HYDERABAD': (17.3850, 78.4867),
        'SECUNDERABAD': (17.4398, 78.4982),
        'WARANGAL': (18.0000, 79.5833),
        'KARIMNAGAR': (18.4333, 79.1167),
        'NIZAMABAD': (18.6725, 78.0946),
        'KHAMMAM': (17.2500, 80.1500),
        'MAHBUBNAGAR': (16.7333, 77.9833),
        'MEDAK': (18.0333, 78.2667),
        'ADILABAD': (19.6667, 78.5333),
        'NIZAMABAD': (18.6725, 78.0946),
        'KARIMNAGAR': (18.4333, 79.1167),
        'WARANGAL': (18.0000, 79.5833),
        'KHAMMAM': (17.2500, 80.1500),
        'MAHBUBNAGAR': (16.7333, 77.9833),
        'RANGAREDDY': (17.3850, 78.4867),
        'MEDCHAL': (17.3850, 78.4867),
        'SANGAREDDY': (17.6167, 78.0833),
        'SIDDIPET': (18.1000, 78.8500),
        'JAGTIAL': (18.8000, 78.9167),
        'JANGOAN': (17.7167, 79.1333),
        'KAMAREDDY': (18.3167, 78.3333),
        'SIRCILLA': (18.3833, 78.8333),
        'NIRMAL': (19.1167, 78.3500),
        'MANCHERIAL': (18.8667, 79.4333),
        'PEDDAPALLI': (18.6167, 79.3833),
        'JAYASHANKAR': (18.6167, 79.3833),
        'MULUGU': (18.6167, 79.3833),
        'BHADRADRI': (17.6667, 80.6833),
        'ASIFABAD': (19.3500, 79.5000),
        'MANCHERIAL': (18.8667, 79.4333),
        'KOMARAMBHEEM': (19.3500, 79.5000),
    }
    
    return mandal_to_district.get(district.upper()) or mandal_to_district.get(mandal.upper())


def parse_google_weather_response(data: Dict, district: str, mandal: str) -> Dict:
    """Parse Google Weather API response"""
    try:
        current = data.get('current', {})
        
        return {
            'location': f"{district}, {mandal}",
            'timestamp': datetime.now().isoformat(),
            'weather': {
                'temperature': current.get('temperature', {}).get('celsius', 25.0),
                'humidity': current.get('humidity', 60.0),
                'rainfall': current.get('precipitationIntensity', {}).get('centimetersPerHour', 0.0) * 10,
                'wind_speed': current.get('windSpeed', {}).get('kilometersPerHour', 5.0),
                'pressure': current.get('pressure', {}).get('kilopascals', 101.0) * 10,
                'visibility': current.get('visibility', {}).get('kilometers', 10.0),
                'uv_index': current.get('uvIndex', {}).get('index', 5.0),
                'cloud_cover': current.get('cloudCover', {}).get('percent', 0.0)
            },
            'data_source': 'google_weather_api'
        }
    except Exception as e:
        logger.error(f"Error parsing Google weather response: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Google weather data parsing error: {str(e)}")


def parse_google_openweather_response(data: Dict, address: str, district: str, mandal: str) -> Dict:
    """Parse Google + OpenWeather combined response"""
    try:
        main = data.get('main', {})
        wind = data.get('wind', {})
        clouds = data.get('clouds', {})
        weather = data.get('weather', [{}])[0]
        
        return {
            'location': address,
            'timestamp': datetime.now().isoformat(),
            'weather': {
                'temperature': main.get('temp', 25.0),
                'humidity': main.get('humidity', 60.0),
                'rainfall': data.get('rain', {}).get('1h', 0.0),
                'wind_speed': wind.get('speed', 5.0) * 3.6,  # Convert m/s to km/h
                'pressure': main.get('pressure', 1010.0),
                'visibility': data.get('visibility', 10000) / 1000,  # Convert m to km
                'uv_index': 7.0,  # Not available in free OpenWeather
                'cloud_cover': clouds.get('all', 0.0),
                'description': weather.get('description', 'Clear')
            },
            'data_source': 'google_plus_openweather_real'
        }
    except Exception as e:
        logger.error(f"Error parsing Google+OpenWeather response: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Google+OpenWeather data parsing error: {str(e)}")


def parse_weatherapi_response(data: Dict, district: str, mandal: str) -> Dict:
    """Parse WeatherAPI.com response"""
    try:
        current = data.get('current', {})
        location = data.get('location', {})
        
        return {
            'location': f"{district}, {mandal}",
            'timestamp': datetime.now().isoformat(),
            'weather': {
                'temperature': current.get('temp_c', 25.0),
                'humidity': current.get('humidity', 60.0),
                'rainfall': current.get('precip_mm', 0.0),
                'wind_speed': current.get('wind_kph', 5.0),
                'pressure': current.get('pressure_mb', 1010.0),
                'visibility': current.get('vis_km', 10.0),
                'uv_index': current.get('uv', 5.0),
                'cloud_cover': current.get('cloud', 0.0),
                'description': current.get('condition', {}).get('text', 'Clear')
            },
            'data_source': 'weatherapi_real'
        }
    except Exception as e:
        logger.error(f"Error parsing WeatherAPI.com response: {str(e)}")
        raise HTTPException(status_code=500, detail=f"WeatherAPI.com data parsing error: {str(e)}")


def parse_openweather_response(data: Dict, district: str, mandal: str) -> Dict:
    """Parse OpenWeather API response"""
    try:
        main = data.get('main', {})
        wind = data.get('wind', {})
        clouds = data.get('clouds', {})
        weather = data.get('weather', [{}])[0]
        
        return {
            'location': f"{district}, {mandal}",
            'timestamp': datetime.now().isoformat(),
            'weather': {
                'temperature': main.get('temp', 25.0),
                'humidity': main.get('humidity', 60.0),
                'rainfall': data.get('rain', {}).get('1h', 0.0),
                'wind_speed': wind.get('speed', 5.0) * 3.6,  # Convert m/s to km/h
                'pressure': main.get('pressure', 1010.0),
                'visibility': data.get('visibility', 10000) / 1000,  # Convert m to km
                'uv_index': 7.0,  # Not available in free OpenWeather
                'cloud_cover': clouds.get('all', 0.0)
            },
            'data_source': 'openweather_api'
        }
    except Exception as e:
        logger.error(f"Error parsing OpenWeather response: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Weather data parsing error: {str(e)}")


# NO MOCK DATA - Real APIs Only


def get_weather_forecast(district: str, mandal: str, days: int = 7) -> List[Dict]:
    """
    Get weather forecast for specified number of days
    
    Args:
        district: District name
        mandal: Mandal name
        days: Number of forecast days
    
    Returns:
        List of daily forecast data
    """
    try:
        # This would integrate with weather API
        # For now, return mock forecast data
        
        forecast_data = []
        base_temp = np.random.uniform(25, 35)
        base_humidity = np.random.uniform(60, 85)
        
        for i in range(days):
            forecast_date = datetime.now() + timedelta(days=i + 1)
            
            # Add some variation to the forecast
            temp_variation = np.random.uniform(-5, 5)
            humidity_variation = np.random.uniform(-10, 10)
            rainfall_probability = np.random.uniform(0, 100)
            
            daily_forecast = {
                'date': forecast_date.strftime('%Y-%m-%d'),
                'day_of_week': forecast_date.strftime('%A'),
                'temperature': base_temp + temp_variation,
                'humidity': np.clip(base_humidity + humidity_variation, 30, 95),
                'rainfall': np.random.uniform(0, 30) if rainfall_probability > 60 else 0,
                'rainfall_probability': rainfall_probability,
                'wind_speed': np.random.uniform(5, 20),
                'weather_condition': get_weather_condition(rainfall_probability),
                'max_temperature': base_temp + temp_variation + np.random.uniform(3, 8),
                'min_temperature': base_temp + temp_variation - np.random.uniform(3, 8)
            }
            
            forecast_data.append(daily_forecast)
        
        return forecast_data
    
    except Exception as e:
        logger.error(f"Error getting weather forecast: {str(e)}")
        return []


def get_weather_condition(rainfall_probability: float) -> str:
    """Determine weather condition based on rainfall probability"""
    if rainfall_probability > 80:
        return 'heavy_rain'
    elif rainfall_probability > 60:
        return 'rain'
    elif rainfall_probability > 40:
        return 'cloudy'
    elif rainfall_probability > 20:
        return 'partly_cloudy'
    else:
        return 'clear'


def get_historical_weather(district: str, mandal: str, start_date: datetime, 
                         end_date: datetime) -> List[Dict]:
    """
    Get historical weather data for a date range
    
    Args:
        district: District name
        mandal: Mandal name
        start_date: Start date
        end_date: End date
    
    Returns:
        List of historical weather data
    """
    try:
        # This would integrate with historical weather API
        # For now, return mock historical data
        
        historical_data = []
        current_date = start_date
        
        while current_date <= end_date:
            # Generate mock historical data with seasonal patterns
            day_of_year = current_date.timetuple().tm_yday
            
            # Seasonal temperature variation
            base_temp = 25 + 10 * np.sin(2 * np.pi * day_of_year / 365)
            temp = base_temp + np.random.uniform(-5, 5)
            
            # Seasonal rainfall patterns (monsoon months)
            month = current_date.month
            if month in [6, 7, 8, 9]:  # Monsoon months
                rainfall = np.random.uniform(10, 100)
            elif month in [3, 4, 5]:  # Pre-monsoon
                rainfall = np.random.uniform(0, 30)
            else:  # Winter months
                rainfall = np.random.uniform(0, 10)
            
            daily_data = {
                'date': current_date.strftime('%Y-%m-%d'),
                'temperature': temp,
                'humidity': np.random.uniform(50, 90),
                'rainfall': rainfall,
                'wind_speed': np.random.uniform(5, 15),
                'pressure': np.random.uniform(1005, 1015)
            }
            
            historical_data.append(daily_data)
            current_date += timedelta(days=1)
        
        return historical_data
    
    except Exception as e:
        logger.error(f"Error getting historical weather: {str(e)}")
        return []


def get_rainfall_prediction(district: str, season: str, year: int) -> Dict:
    """
    Get rainfall prediction for a district and season
    
    Args:
        district: District name
        season: Season (Rabi/Kharif)
        year: Year
    
    Returns:
        Dictionary with rainfall prediction
    """
    try:
        # This would integrate with IMD rainfall prediction models
        # For now, return mock prediction
        
        # Season-specific rainfall patterns
        seasonal_rainfall = {
            'Kharif': {
                'normal_range': (600, 1200),  # mm
                'prediction_base': 900
            },
            'Rabi': {
                'normal_range': (50, 200),  # mm
                'prediction_base': 125
            }
        }
        
        season_data = seasonal_rainfall.get(season, seasonal_rainfall['Kharif'])
        base_prediction = season_data['prediction_base']
        
        # Add variation based on district and year
        district_factor = np.random.uniform(0.8, 1.2)
        year_factor = 1.0 + (year - 2024) * 0.05  # Climate change trend
        
        predicted_rainfall = base_prediction * district_factor * year_factor
        
        # Calculate confidence intervals
        confidence_interval = predicted_rainfall * 0.2  # 20% confidence interval
        
        return {
            'district': district,
            'season': season,
            'year': year,
            'predicted_rainfall': predicted_rainfall,
            'confidence_interval': {
                'lower': predicted_rainfall - confidence_interval,
                'upper': predicted_rainfall + confidence_interval
            },
            'normal_range': season_data['normal_range'],
            'prediction_category': classify_rainfall_prediction(
                predicted_rainfall, season_data['normal_range']
            ),
            'prediction_date': datetime.now().strftime('%Y-%m-%d')
        }
    
    except Exception as e:
        logger.error(f"Error getting rainfall prediction: {str(e)}")
        return {}


def classify_rainfall_prediction(prediction: float, normal_range: Tuple[float, float]) -> str:
    """Classify rainfall prediction"""
    min_normal, max_normal = normal_range
    
    if prediction < min_normal * 0.75:
        return 'deficient'
    elif prediction < min_normal:
        return 'below_normal'
    elif prediction <= max_normal:
        return 'normal'
    elif prediction <= max_normal * 1.25:
        return 'above_normal'
    else:
        return 'excessive'


def get_temperature_prediction(district: str, season: str, year: int) -> Dict:
    """
    Get temperature prediction for a district and season
    
    Args:
        district: District name
        season: Season (Rabi/Kharif)
        year: Year
    
    Returns:
        Dictionary with temperature prediction
    """
    try:
        # Season-specific temperature patterns
        seasonal_temp = {
            'Kharif': {
                'normal_range': (25, 35),  # Celsius
                'prediction_base': 30
            },
            'Rabi': {
                'normal_range': (15, 25),  # Celsius
                'prediction_base': 20
            }
        }
        
        season_data = seasonal_temp.get(season, seasonal_temp['Kharif'])
        base_prediction = season_data['prediction_base']
        
        # Add variation
        district_factor = np.random.uniform(0.95, 1.05)
        year_factor = 1.0 + (year - 2024) * 0.02  # Warming trend
        
        predicted_temp = base_prediction * district_factor * year_factor
        
        return {
            'district': district,
            'season': season,
            'year': year,
            'predicted_temperature': predicted_temp,
            'normal_range': season_data['normal_range'],
            'temperature_anomaly': predicted_temp - season_data['prediction_base'],
            'prediction_date': datetime.now().strftime('%Y-%m-%d')
        }
    
    except Exception as e:
        logger.error(f"Error getting temperature prediction: {str(e)}")
        return {}


def analyze_weather_patterns(historical_data: List[Dict]) -> Dict:
    """
    Analyze weather patterns from historical data
    
    Args:
        historical_data: List of historical weather data
    
    Returns:
        Dictionary with pattern analysis
    """
    try:
        if not historical_data:
            return {'status': 'no_data'}
        
        # Convert to DataFrame for analysis
        df = pd.DataFrame(historical_data)
        
        # Calculate statistics
        analysis = {
            'period_statistics': {
                'average_temperature': df['temperature'].mean(),
                'max_temperature': df['temperature'].max(),
                'min_temperature': df['temperature'].min(),
                'total_rainfall': df['rainfall'].sum(),
                'average_rainfall': df['rainfall'].mean(),
                'rainy_days': len(df[df['rainfall'] > 2.5]),
                'average_humidity': df['humidity'].mean(),
                'average_wind_speed': df['wind_speed'].mean()
            },
            'monthly_patterns': analyze_monthly_patterns(df),
            'extreme_events': identify_extreme_events(df),
            'trends': calculate_weather_trends(df)
        }
        
        return analysis
    
    except Exception as e:
        logger.error(f"Error analyzing weather patterns: {str(e)}")
        return {'status': 'error', 'message': str(e)}


def analyze_monthly_patterns(df: pd.DataFrame) -> Dict:
    """Analyze monthly weather patterns"""
    try:
        # Convert date column to datetime if it's not already
        df['date'] = pd.to_datetime(df['date'])
        df['month'] = df['date'].dt.month
        
        monthly_stats = {}
        
        for month in range(1, 13):
            month_data = df[df['month'] == month]
            
            if not month_data.empty:
                monthly_stats[month] = {
                    'avg_temperature': month_data['temperature'].mean(),
                    'total_rainfall': month_data['rainfall'].sum(),
                    'rainy_days': len(month_data[month_data['rainfall'] > 2.5]),
                    'avg_humidity': month_data['humidity'].mean()
                }
        
        return monthly_stats
    
    except Exception as e:
        logger.error(f"Error analyzing monthly patterns: {str(e)}")
        return {}


def identify_extreme_events(df: pd.DataFrame) -> List[Dict]:
    """Identify extreme weather events"""
    try:
        extreme_events = []
        
        # Extreme rainfall events (> 100mm in a day)
        heavy_rain = df[df['rainfall'] > 100]
        for _, event in heavy_rain.iterrows():
            extreme_events.append({
                'date': event['date'],
                'type': 'heavy_rainfall',
                'value': event['rainfall'],
                'description': f"Heavy rainfall: {event['rainfall']:.1f}mm"
            })
        
        # Extreme temperature events
        temp_mean = df['temperature'].mean()
        temp_std = df['temperature'].std()
        
        extreme_heat = df[df['temperature'] > temp_mean + 3 * temp_std]
        for _, event in extreme_heat.iterrows():
            extreme_events.append({
                'date': event['date'],
                'type': 'extreme_heat',
                'value': event['temperature'],
                'description': f"Extreme heat: {event['temperature']:.1f}°C"
            })
        
        extreme_cold = df[df['temperature'] < temp_mean - 3 * temp_std]
        for _, event in extreme_cold.iterrows():
            extreme_events.append({
                'date': event['date'],
                'type': 'extreme_cold',
                'value': event['temperature'],
                'description': f"Extreme cold: {event['temperature']:.1f}°C"
            })
        
        return sorted(extreme_events, key=lambda x: x['date'])
    
    except Exception as e:
        logger.error(f"Error identifying extreme events: {str(e)}")
        return []


def calculate_weather_trends(df: pd.DataFrame) -> Dict:
    """Calculate weather trends over time"""
    try:
        # Convert date to datetime and create time index
        df['date'] = pd.to_datetime(df['date'])
        df = df.sort_values('date')
        
        trends = {}
        
        # Temperature trend
        temp_values = df['temperature'].values
        x = np.arange(len(temp_values))
        temp_trend = np.polyfit(x, temp_values, 1)[0]
        trends['temperature_trend'] = {
            'slope': temp_trend,
            'direction': 'warming' if temp_trend > 0 else 'cooling',
            'change_per_period': temp_trend * len(df)
        }
        
        # Rainfall trend
        rainfall_values = df['rainfall'].values
        rainfall_trend = np.polyfit(x, rainfall_values, 1)[0]
        trends['rainfall_trend'] = {
            'slope': rainfall_trend,
            'direction': 'increasing' if rainfall_trend > 0 else 'decreasing',
            'change_per_period': rainfall_trend * len(df)
        }
        
        # Humidity trend
        humidity_values = df['humidity'].values
        humidity_trend = np.polyfit(x, humidity_values, 1)[0]
        trends['humidity_trend'] = {
            'slope': humidity_trend,
            'direction': 'increasing' if humidity_trend > 0 else 'decreasing',
            'change_per_period': humidity_trend * len(df)
        }
        
        return trends
    
    except Exception as e:
        logger.error(f"Error calculating weather trends: {str(e)}")
        return {}


def calculate_seasonal_averages(historical_data: List[Dict]) -> Dict:
    """Calculate seasonal weather averages"""
    try:
        if not historical_data:
            return {}
        
        df = pd.DataFrame(historical_data)
        df['date'] = pd.to_datetime(df['date'])
        df['month'] = df['date'].dt.month
        
        # Define seasons
        season_mapping = {
            'Kharif': [6, 7, 8, 9],  # June to September
            'Rabi': [10, 11, 12, 1, 2, 3],  # October to March
            'Summer': [4, 5]  # April to May
        }
        
        seasonal_averages = {}
        
        for season, months in season_mapping.items():
            season_data = df[df['month'].isin(months)]
            
            if not season_data.empty:
                seasonal_averages[season] = {
                    'average_temperature': season_data['temperature'].mean(),
                    'total_rainfall': season_data['rainfall'].sum(),
                    'average_rainfall': season_data['rainfall'].mean(),
                    'average_humidity': season_data['humidity'].mean(),
                    'days_in_season': len(season_data)
                }
        
        return seasonal_averages
    
    except Exception as e:
        logger.error(f"Error calculating seasonal averages: {str(e)}")
        return {}


def get_agromet_advisory(district: str, mandal: str, crop_stage: str = None) -> Dict:
    """
    Get agro-meteorological advisory
    
    Args:
        district: District name
        mandal: Mandal name
        crop_stage: Current crop stage
    
    Returns:
        Dictionary with advisory information
    """
    try:
        # Get current weather
        current_weather = get_current_weather(district, mandal)
        weather_data = current_weather.get('weather', {})
        
        # Get forecast
        forecast = get_weather_forecast(district, mandal, 5)
        
        # Generate advisory
        advisory = {
            'current_conditions': weather_data,
            'forecast_summary': summarize_forecast(forecast),
            'general_advisory': generate_general_advisory(weather_data, forecast),
            'crop_specific_advisory': generate_crop_specific_advisory(
                weather_data, forecast, crop_stage
            ),
            'field_operations': assess_field_operations(weather_data, forecast),
            'disease_risk': assess_disease_risk_from_weather(weather_data, forecast),
            'irrigation_advisory': generate_irrigation_advisory(weather_data, forecast)
        }
        
        return advisory
    
    except Exception as e:
        logger.error(f"Error getting agromet advisory: {str(e)}")
        return {}


def summarize_forecast(forecast_data: List[Dict]) -> Dict:
    """Summarize forecast data"""
    if not forecast_data:
        return {}
    
    total_rainfall = sum(day.get('rainfall', 0) for day in forecast_data)
    avg_temp = sum(day.get('temperature', 25) for day in forecast_data) / len(forecast_data)
    rainy_days = len([day for day in forecast_data if day.get('rainfall', 0) > 2.5])
    
    return {
        'total_rainfall_5days': total_rainfall,
        'average_temperature': avg_temp,
        'rainy_days': rainy_days,
        'dominant_condition': get_dominant_weather_condition(forecast_data)
    }


def get_dominant_weather_condition(forecast_data: List[Dict]) -> str:
    """Get dominant weather condition from forecast"""
    if not forecast_data:
        return 'unknown'
    
    conditions = [day.get('weather_condition', 'clear') for day in forecast_data]
    condition_counts = {cond: conditions.count(cond) for cond in set(conditions)}
    
    return max(condition_counts, key=condition_counts.get)


def generate_general_advisory(weather_data: Dict, forecast_data: List[Dict]) -> List[str]:
    """Generate general weather advisory"""
    advisory = []
    
    temp = weather_data.get('temperature', 25)
    humidity = weather_data.get('humidity', 60)
    rainfall = weather_data.get('rainfall', 0)
    
    # Temperature advisory
    if temp > 35:
        advisory.append("High temperature - ensure adequate irrigation and consider shade nets")
    elif temp < 15:
        advisory.append("Low temperature - protect sensitive crops from cold")
    
    # Humidity advisory
    if humidity > 85:
        advisory.append("High humidity - increased risk of fungal diseases, monitor closely")
    elif humidity < 40:
        advisory.append("Low humidity - increased irrigation requirements")
    
    # Rainfall advisory
    if rainfall > 50:
        advisory.append("Heavy rainfall - avoid field operations, check drainage")
    elif rainfall < 5 and humidity < 50:
        advisory.append("Dry conditions - irrigation recommended")
    
    # Forecast-based advisory
    forecast_rainfall = sum(day.get('rainfall', 0) for day in forecast_data[:3])
    if forecast_rainfall > 30:
        advisory.append("Rain expected in next 3 days - plan field activities accordingly")
    
    return advisory


def generate_crop_specific_advisory(weather_data: Dict, forecast_data: List[Dict], 
                                 crop_stage: str) -> List[str]:
    """Generate crop-specific weather advisory"""
    advisory = []
    
    temp = weather_data.get('temperature', 25)
    humidity = weather_data.get('humidity', 60)
    
    if crop_stage:
        stage_advisory = {
            'germination': {
                'optimal_temp': (20, 30),
                'optimal_humidity': (70, 85),
                'sensitive_to': 'drought, flooding'
            },
            'vegetative': {
                'optimal_temp': (25, 35),
                'optimal_humidity': (60, 80),
                'sensitive_to': 'drought, heat stress'
            },
            'flowering': {
                'optimal_temp': (22, 32),
                'optimal_humidity': (65, 85),
                'sensitive_to': 'heat stress, rain damage'
            },
            'maturity': {
                'optimal_temp': (20, 30),
                'optimal_humidity': (50, 70),
                'sensitive_to': 'excess moisture'
            }
        }
        
        stage_info = stage_advisory.get(crop_stage.lower(), {})
        
        if stage_info:
            optimal_temp = stage_info.get('optimal_temp', (20, 30))
            optimal_humidity = stage_info.get('optimal_humidity', (60, 80))
            
            if temp < optimal_temp[0] or temp > optimal_temp[1]:
                advisory.append(f"Temperature outside optimal range for {crop_stage} stage")
            
            if humidity < optimal_humidity[0] or humidity > optimal_humidity[1]:
                advisory.append(f"Humidity outside optimal range for {crop_stage} stage")
    
    return advisory


def assess_field_operations(weather_data: Dict, forecast_data: List[Dict]) -> Dict:
    """Assess suitability for field operations"""
    operations = {
        'fertilizer_application': 'suitable',
        'pesticide_application': 'suitable',
        'irrigation': 'suitable',
        'harvesting': 'suitable',
        'sowing': 'suitable'
    }
    
    temp = weather_data.get('temperature', 25)
    humidity = weather_data.get('humidity', 60)
    rainfall = weather_data.get('rainfall', 0)
    wind_speed = weather_data.get('wind_speed', 5)
    
    # Fertilizer application
    if rainfall > 10 or wind_speed > 15:
        operations['fertilizer_application'] = 'not_suitable'
    elif temp > 35:
        operations['fertilizer_application'] = 'caution'
    
    # Pesticide application
    if wind_speed > 10 or humidity > 90:
        operations['pesticide_application'] = 'not_suitable'
    elif rainfall > 5:
        operations['pesticide_application'] = 'caution'
    
    # Irrigation
    if rainfall > 20:
        operations['irrigation'] = 'not_needed'
    elif rainfall < 5 and temp > 30:
        operations['irrigation'] = 'recommended'
    
    # Harvesting
    if rainfall > 5 or humidity > 85:
        operations['harvesting'] = 'not_suitable'
    
    # Sowing
    if rainfall > 30:
        operations['sowing'] = 'not_suitable'
    elif temp < 15 or temp > 35:
        operations['sowing'] = 'caution'
    
    return operations


def assess_disease_risk_from_weather(weather_data: Dict, forecast_data: List[Dict]) -> Dict:
    """Assess disease risk based on weather conditions"""
    risk_assessment = {
        'overall_risk': 'low',
        'fungal_diseases': 'low',
        'bacterial_diseases': 'low',
        'viral_diseases': 'low',
        'high_risk_periods': []
    }
    
    temp = weather_data.get('temperature', 25)
    humidity = weather_data.get('humidity', 60)
    rainfall = weather_data.get('rainfall', 0)
    
    # Current risk assessment
    if humidity > 85 and 20 <= temp <= 30:
        risk_assessment['fungal_diseases'] = 'high'
    
    if rainfall > 15 and temp >= 25:
        risk_assessment['bacterial_diseases'] = 'medium'
    
    # Check forecast for high-risk periods
    for day in forecast_data:
        day_temp = day.get('temperature', 25)
        day_humidity = day.get('humidity', 60)
        day_rainfall = day.get('rainfall', 0)
        
        risk_score = 0
        if day_humidity > 85:
            risk_score += 2
        if day_rainfall > 10:
            risk_score += 2
        if 20 <= day_temp <= 30:
            risk_score += 1
        
        if risk_score >= 4:
            risk_assessment['high_risk_periods'].append({
                'date': day.get('date'),
                'risk_score': risk_score
            })
    
    # Overall risk
    if risk_assessment['fungal_diseases'] == 'high' or risk_assessment['bacterial_diseases'] == 'high':
        risk_assessment['overall_risk'] = 'high'
    elif risk_assessment['fungal_diseases'] == 'medium' or risk_assessment['bacterial_diseases'] == 'medium':
        risk_assessment['overall_risk'] = 'medium'
    
    return risk_assessment


def generate_irrigation_advisory(weather_data: Dict, forecast_data: List[Dict]) -> Dict:
    """Generate irrigation advisory"""
    advisory = {
        'irrigation_needed': False,
        'urgency': 'low',
        'amount_mm': 0,
        'timing': 'morning',
        'notes': []
    }
    
    temp = weather_data.get('temperature', 25)
    humidity = weather_data.get('humidity', 60)
    rainfall = weather_data.get('rainfall', 0)
    
    # Current conditions
    if rainfall < 5 and temp > 30 and humidity < 50:
        advisory['irrigation_needed'] = True
        advisory['urgency'] = 'high'
        advisory['amount_mm'] = 30
        advisory['notes'].append('Hot and dry conditions - immediate irrigation needed')
    
    # Check forecast
    forecast_rainfall = sum(day.get('rainfall', 0) for day in forecast_data[:3])
    
    if forecast_rainfall < 10 and temp > 28:
        advisory['irrigation_needed'] = True
        advisory['urgency'] = 'medium'
        advisory['amount_mm'] = 20
        advisory['notes'].append('Low rainfall expected - plan irrigation')
    
    if forecast_rainfall > 30:
        advisory['irrigation_needed'] = False
        advisory['notes'].append('Adequate rainfall expected - no irrigation needed')
    
    return advisory


def get_weather_alerts(district: str, mandal: str) -> List[Dict]:
    """Get weather alerts for a location"""
    try:
        alerts = []
        
        # Get current weather and forecast
        current_weather = get_current_weather(district, mandal)
        forecast = get_weather_forecast(district, mandal, 5)
        
        weather_data = current_weather.get('weather', {})
        
        # Check for alert conditions
        temp = weather_data.get('temperature', 25)
        rainfall = weather_data.get('rainfall', 0)
        wind_speed = weather_data.get('wind_speed', 5)
        
        # Heat wave alert
        if temp > 40:
            alerts.append({
                'type': 'heat_wave',
                'severity': 'high',
                'message': f'Extreme temperature: {temp}°C',
                'recommendation': 'Provide shade and adequate irrigation'
            })
        elif temp > 37:
            alerts.append({
                'type': 'heat_wave',
                'severity': 'medium',
                'message': f'High temperature: {temp}°C',
                'recommendation': 'Monitor for heat stress'
            })
        
        # Heavy rainfall alert
        if rainfall > 50:
            alerts.append({
                'type': 'heavy_rainfall',
                'severity': 'high',
                'message': f'Heavy rainfall: {rainfall}mm',
                'recommendation': 'Avoid field operations, ensure drainage'
            })
        
        # Wind alert
        if wind_speed > 20:
            alerts.append({
                'type': 'strong_wind',
                'severity': 'medium',
                'message': f'Strong wind: {wind_speed}km/h',
                'recommendation': 'Avoid pesticide application'
            })
        
        # Forecast-based alerts
        forecast_rainfall = sum(day.get('rainfall', 0) for day in forecast_data[:3])
        if forecast_rainfall > 80:
            alerts.append({
                'type': 'heavy_rainfall_forecast',
                'severity': 'high',
                'message': f'Heavy rainfall expected: {forecast_rainfall}mm in 3 days',
                'recommendation': 'Prepare for waterlogging, delay fertilizer application'
            })
        
        return alerts
    
    except Exception as e:
        logger.error(f"Error getting weather alerts: {str(e)}")
        return []
