"""
Simple Test Script for AI Fertilizer Recommendation System
"""
import requests
import json

def test_ai_fertilizer():
    """Test AI fertilizer recommendation with real data"""
    
    # Test case 1: Paddy with weather integration
    print("=== Test 1: AI Paddy Recommendation ===")
    
    request_data = {
        "crop_type": "paddy",
        "area_acres": 2.0,
        "soil_n": 25,
        "soil_p": 15,
        "soil_k": 18,
        "soil_ph": 6.2,
        "crop_stage": "vegetative",
        "soil_type": "red_soil",
        "organic_matter": 1.2,
        "district": "NTR",
        "mandal": "Tiruvuru"
    }
    
    try:
        response = requests.post(
            'http://localhost:8001/api/fertilizer-ai/ai-fertilizer-recommendation',
            json=request_data,
            timeout=15
        )
        
        if response.status_code == 200:
            data = response.json()
            recommendation = data.get('recommendation', {})
            
            print("✅ SUCCESS - AI Recommendation Generated")
            print(f"Crop: {recommendation.get('crop_type')}")
            print(f"Area: {recommendation.get('area_acres')} acres")
            print(f"Model Version: {recommendation.get('model_version')}")
            print(f"Confidence Score: {recommendation.get('confidence_score')}")
            print(f"Total Cost: ₹{recommendation.get('total_cost_for_area')}")
            print(f"AI Insights: {recommendation.get('ai_insights')}")
            print(f"Weather Context: {recommendation.get('weather_context')}")
            
            # Show fertilizer products
            products = recommendation.get('fertilizer_products', [])
            print(f"Fertilizer Products ({len(products)}):")
            for product in products:
                print(f"  - {product.get('name')}: {product.get('quantity_kg')} kg")
            
        else:
            print(f"❌ Error: {response.status_code}")
            print(response.text[:200])
            
    except Exception as e:
        print(f"❌ Connection Error: {str(e)}")
    
    print("\n" + "="*50 + "\n")
    
    # Test case 2: Crop information
    print("=== Test 2: Crop Information ===")
    
    try:
        response = requests.get(
            'http://localhost:8001/api/fertilizer-ai/crop-information/paddy',
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            print("✅ SUCCESS - Crop Information Retrieved")
            print(f"Crop: {data.get('crop_type')}")
            print(f"Available Stages: {data.get('available_stages')}")
            print(f"Nutrient Requirements: {data.get('nutrient_requirements')}")
            print(f"Yield Potential: {data.get('yield_potential')} kg/ha")
            
        else:
            print(f"❌ Error: {response.status_code}")
            print(response.text[:200])
            
    except Exception as e:
        print(f"❌ Connection Error: {str(e)}")
    
    print("\n" + "="*50 + "\n")
    
    # Test case 3: Soil types
    print("=== Test 3: Soil Types Information ===")
    
    try:
        response = requests.get(
            'http://localhost:8001/api/fertilizer-ai/soil-types',
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            print("✅ SUCCESS - Soil Types Retrieved")
            soil_types = data.get('soil_types', {})
            for soil_type, info in soil_types.items():
                print(f"\n{soil_type}:")
                print(f"  Name: {info.get('name')}")
                print(f"  Best Crops: {info.get('best_crops')}")
                print(f"  Nutrient Factors: {info.get('nutrient_factors')}")
            
        else:
            print(f"❌ Error: {response.status_code}")
            print(response.text[:200])
            
    except Exception as e:
        print(f"❌ Connection Error: {str(e)}")

if __name__ == "__main__":
    print("🌾 Testing AI Fertilizer Recommendation System")
    print("Make sure server is running on http://localhost:8001")
    print("="*60 + "\n")
    
    test_ai_fertilizer()
    
    print("\n" + "="*60)
    print("🎯 Test Complete!")
    print("\n📋 Manual Testing Instructions:")
    print("1. Use Postman/curl to test endpoints")
    print("2. Check server logs for detailed information")
    print("3. Verify weather integration is working")
    print("4. Test different crops and soil types")
