#!/usr/bin/env python3
"""
Test real weather API integration
"""

import requests
import json

def test_weather_api():
    """Test real weather API"""
    # NTR district coordinates
    lat, lon = 16.5062, 80.6480
    
    # Try WeatherAPI.com (free tier)
    try:
        api_key = "demo"  # Get your free key from weatherapi.com
        url = f"http://api.weatherapi.com/v1/current.json?key={api_key}&q={lat},{lon}&aqi=no"
        response = requests.get(url, timeout=10)
        
        print(f"WeatherAPI.com Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            current = data.get('current', {})
            location = data.get('location', {})
            
            weather = {
                'temperature': current.get('temp_c'),
                'humidity': current.get('humidity'),
                'pressure': current.get('pressure_mb'),
                'wind_speed': current.get('wind_kph'),
                'description': current.get('condition', {}).get('text'),
                'location': location.get('name', 'Unknown'),
                'real': True,
                'source': 'weatherapi.com'
            }
            
            print("REAL WEATHER DATA:")
            print(json.dumps(weather, indent=2))
            return weather
        else:
            print(f"Error: {response.text[:200]}")
            
    except Exception as e:
        print(f"WeatherAPI.com failed: {str(e)}")
    
    # Try OpenWeatherMap (demo)
    try:
        api_key = "demo"
        url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={api_key}&units=metric"
        response = requests.get(url, timeout=10)
        
        print(f"\nOpenWeatherMap Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            weather = {
                'temperature': data['main']['temp'],
                'humidity': data['main']['humidity'],
                'pressure': data['main']['pressure'],
                'wind_speed': data['wind']['speed'] * 3.6,
                'description': data['weather'][0]['description'],
                'location': data['name'],
                'real': True,
                'source': 'openweathermap.org'
            }
            
            print("REAL WEATHER DATA:")
            print(json.dumps(weather, indent=2))
            return weather
        else:
            print(f"Error: {response.text[:200]}")
            
    except Exception as e:
        print(f"OpenWeatherMap failed: {str(e)}")
    
    print("\nTo get REAL weather data:")
    print("1. Get free API key from https://www.weatherapi.com/")
    print("2. Replace 'demo' with your actual API key")
    print("3. Weather will be REAL-TIME!")
    
    return None

if __name__ == "__main__":
    test_weather_api()
