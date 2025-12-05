#!/usr/bin/env python3
"""
Test extrapolation with real data
"""

import requests
import json

def test_extrapolation():
    """Test extrapolation endpoint with real data"""
    
    # Test extrapolation with different areas
    test_cases = [
        {
            'name': 'NTR District Area',
            'bounds': {
                'min_lat': 16.4,
                'max_lat': 16.6,
                'min_lon': 80.6,
                'max_lon': 80.7,
                'soil_parameters': ['nitrogen', 'phosphorus', 'potassium', 'ph', 'organic_matter']
            }
        },
        {
            'name': 'Smaller Area',
            'bounds': {
                'min_lat': 16.45,
                'max_lat': 16.55,
                'min_lon': 80.64,
                'max_lon': 80.68,
                'soil_parameters': ['nitrogen', 'phosphorus', 'potassium']
            }
        },
        {
            'name': 'Different Parameters',
            'bounds': {
                'min_lat': 16.48,
                'max_lat': 16.52,
                'min_lon': 80.65,
                'max_lon': 80.67,
                'soil_parameters': ['nitrogen', 'phosphorus', 'potassium', 'ph', 'organic_matter', 'electrical_conductivity']
            }
        }
    ]
    
    for i, test_case in enumerate(test_cases):
        print(f"\n=== Test Case {i+1}: {test_case['name']} ===")
        
        try:
            response = requests.post(
                'http://localhost:8001/api/satellite/satellite/extrapolate-area?resolution=0.01',
                json=test_case['bounds'],
                timeout=15
            )
            
            print(f"Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                
                print(f"Message: {data.get('message')}")
                print(f"Data Source: {data.get('data_source')}")
                print(f"Grid Points: {data.get('grid_points')}")
                print(f"Resolution: {data.get('resolution')}")
                
                extrapolated = data.get('extrapolated_data', {})
                for param, values in extrapolated.items():
                    if values:
                        print(f"{param.title()}: {values}")
                
                # Check if using real data
                if 'real' in str(data.get('data_source', '')).lower():
                    print("✅ REAL DATA EXTRAPOLATION!")
                else:
                    print("⚠️  Mock extrapolation (insufficient real data)")
                    
            else:
                print(f"Error: {response.text[:200]}")
                
        except Exception as e:
            print(f"Request Error: {str(e)}")

if __name__ == "__main__":
    print("Testing Soil Data Extrapolation")
    print("=" * 50)
    test_extrapolation()
