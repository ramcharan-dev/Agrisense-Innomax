"""
Test real satellite data integration
"""
from app.utils.satellite_utils import get_earth_engine_data

def test_real_satellite_data():
    """Test getting real satellite data"""
    print("🛰️ Testing Real Satellite Data Integration")
    print("=" * 50)
    
    # Test location (Andhra Pradesh)
    latitude = 16.5062
    longitude = 80.6480
    
    try:
        print(f"📍 Location: {latitude}, {longitude}")
        print("📡 Fetching satellite data...")
        
        # Get real satellite data
        data = get_earth_engine_data(latitude, longitude)
        
        if data:
            print("✅ Satellite data retrieved successfully!")
            print(f"📊 Data Source: {data.get('data_source', 'Unknown')}")
            print(f"🎯 Data Quality: {data.get('data_quality', 'Unknown')}")
            print(f"📅 Acquisition Date: {data.get('acquisition_date', 'Unknown')}")
            
            # Show vegetation indices
            indices = data.get('vegetation_indices', {})
            print(f"\n🌿 Vegetation Indices:")
            print(f"   NDVI: {indices.get('ndvi', 0):.3f}")
            print(f"   EVI: {indices.get('evi', 0):.3f}")
            print(f"   NDWI: {indices.get('ndwi', 0):.3f}")
            print(f"   SAVI: {indices.get('savi', 0):.3f}")
            
            # Show soil moisture
            print(f"\n💧 Soil Moisture: {data.get('soil_moisture', 0):.3f}")
            
            # Show raw bands
            bands = data.get('raw_bands', {})
            print(f"\n📈 Raw Bands (Reflectance):")
            print(f"   Red: {bands.get('red', 0):.3f}")
            print(f"   Green: {bands.get('green', 0):.3f}")
            print(f"   Blue: {bands.get('blue', 0):.3f}")
            print(f"   NIR: {bands.get('nir', 0):.3f}")
            
            # Additional info
            if 'image_id' in data:
                print(f"\n🆔 Image ID: {data['image_id']}")
            if 'cloud_cover' in data:
                print(f"☁️ Cloud Cover: {data['cloud_cover']}%")
            
            return True
        else:
            print("❌ No satellite data retrieved")
            return False
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

if __name__ == "__main__":
    success = test_real_satellite_data()
    
    if success:
        print("\n🎉 Real satellite data integration is working!")
        print("🔄 The satellite API now provides actual Earth Engine data instead of mock data.")
    else:
        print("\n⚠️ Satellite data integration needs troubleshooting.")
