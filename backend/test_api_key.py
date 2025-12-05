"""
Test API Key for Google Earth Engine / Google Cloud Services
"""
import os
import requests
from datetime import datetime

def test_google_api_key():
    """Test if the Google API key is valid"""
    api_key = os.getenv('GEE_API_KEY')
    
    if not api_key:
        print("❌ GEE_API_KEY environment variable not found")
        return False
    
    print(f"✅ Found API key: {api_key[:20]}...")
    
    # Test with Google Maps API (simple test)
    try:
        # Test with Google Static Maps API
        test_url = f"https://maps.googleapis.com/maps/api/staticmap"
        params = {
            'center': '16.5062,80.6480',  # Andhra Pradesh coordinates
            'zoom': 10,
            'size': '400x400',
            'key': api_key
        }
        
        response = requests.get(test_url, params=params, timeout=10)
        
        if response.status_code == 200:
            print("✅ Google API key is valid and working")
            print(f"Response size: {len(response.content)} bytes")
            return True
        elif response.status_code == 403:
            print("❌ API key invalid or lacks permissions")
            print(f"Error: {response.text}")
            return False
        else:
            print(f"⚠️ Unexpected status code: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error testing API key: {str(e)}")
        return False

def test_earth_engine_auth():
    """Test Google Earth Engine authentication"""
    try:
        import ee
        
        print("🌍 Testing Google Earth Engine...")
        
        # Try to initialize Earth Engine
        try:
            ee.Initialize()
            print("✅ Earth Engine initialized successfully")
            
            # Test a simple operation
            point = ee.Geometry.Point(80.6480, 16.5062)
            image = ee.Image('LANDSAT/LC08/C01/T1_SR/LC08_144051_20240115')
            
            # Try to get band info
            band_info = image.bandNames().getInfo()
            print(f"✅ Retrieved band info: {band_info[:3]}...")  # Show first 3 bands
            
            return True
            
        except Exception as ee_error:
            print(f"❌ Earth Engine initialization failed: {str(ee_error)}")
            print("💡 Try running: earthengine authenticate")
            return False
            
    except ImportError:
        print("❌ Earth Engine API not installed")
        print("💡 Run: pip install earthengine-api")
        return False

def setup_environment_variables():
    """Show required environment variables"""
    print("\n📋 Required Environment Variables:")
    print("=" * 50)
    
    vars_needed = {
        'GEE_API_KEY': 'Google API Key (you provided this)',
        'GEE_SERVICE_ACCOUNT_EMAIL': 'GEE Service Account Email (optional)',
        'GEE_SERVICE_ACCOUNT_KEY': 'Path to GEE Service Account Key (optional)',
        'SENTINEL_HUB_CLIENT_ID': 'Sentinel Hub Client ID (optional)',
        'SENTINEL_HUB_CLIENT_SECRET': 'Sentinel Hub Client Secret (optional)',
        'USGS_API_KEY': 'USGS API Key (optional)',
        'USGS_USERNAME': 'USGS Username (optional)',
        'USGS_PASSWORD': 'USGS Password (optional)'
    }
    
    for var, desc in vars_needed.items():
        value = os.getenv(var)
        status = "✅ Set" if value else "❌ Not set"
        print(f"{status} {var}: {desc}")
    
    print(f"\n💾 To set environment variables permanently:")
    print("Windows PowerShell:")
    print(f'  $env:GEE_API_KEY="AIzaSyCz0bQ19xSRCkuNvadZRSXIlCejpLyXtMw"')
    print("\nOr create .env file in project root")

if __name__ == "__main__":
    print("🔑 Testing Satellite API Credentials")
    print("=" * 50)
    
    # Show environment status
    setup_environment_variables()
    
    # Test Google API key
    print("\n🌐 Testing Google API Key...")
    google_test = test_google_api_key()
    
    # Test Earth Engine
    print("\n🌍 Testing Earth Engine...")
    ee_test = test_earth_engine_auth()
    
    # Summary
    print("\n📊 Test Summary:")
    print("=" * 30)
    print(f"Google API Key: {'✅ Working' if google_test else '❌ Failed'}")
    print(f"Earth Engine: {'✅ Working' if ee_test else '❌ Failed'}")
    
    if google_test or ee_test:
        print("\n🎉 At least one satellite API is working!")
    else:
        print("\n⚠️ Need to configure API credentials")
