#!/usr/bin/env python3
"""
Test live predictions from the running Flask app
"""

import requests
import json
import time

def test_predictions():
    print('🏔️  TESTING ACTUAL MODEL PREDICTIONS')
    print('='*50)

    # Test different scenarios
    scenarios = [
        {
            'name': '🟢 LOW RISK SCENARIO',
            'data': {
                'rainfall_7d': 15.0,
                'soil_moisture': 45.0, 
                'slope': 8.0,
                'ndvi': 0.75,
                'elevation': 350.0
            }
        },
        {
            'name': '🟡 MEDIUM RISK SCENARIO',
            'data': {
                'rainfall_7d': 85.0,
                'soil_moisture': 68.0,
                'slope': 25.0, 
                'ndvi': 0.45,
                'elevation': 520.0
            }
        },
        {
            'name': '🔴 HIGH RISK SCENARIO',
            'data': {
                'rainfall_7d': 185.0,
                'soil_moisture': 88.0,
                'slope': 42.0,
                'ndvi': 0.25,
                'elevation': 680.0
            }
        }
    ]

    # Wait a moment for Flask to start
    print("⏳ Waiting for Flask server to start...")
    time.sleep(3)

    for scenario in scenarios:
        print(f'\n{scenario["name"]}')
        print('-'*40)
        data = scenario['data']
        print(f'📊 Inputs: Rain={data["rainfall_7d"]}mm, Soil={data["soil_moisture"]}%, Slope={data["slope"]}°, NDVI={data["ndvi"]}, Elev={data["elevation"]}m')
        
        try:
            response = requests.post('http://127.0.0.1:5000/api/predict', json=data, timeout=10)
            if response.status_code == 200:
                result = response.json()
                prob = result['probability']
                risk = result['risk_level']
                print(f'🎯 RESULT: {risk} RISK - {prob:.1f}% probability')
                print(f'📋 Recommendations: {result["recommendations"][0]}')
                
                # Show risk factors
                print(f'⚠️  Risk Factors:')
                for factor in result["risk_factors"]:
                    print(f'   • {factor}')
            else:
                print(f'❌ Error: {response.status_code} - {response.text}')
        except Exception as e:
            print(f'❌ Error: {str(e)}')

    print(f'\n✅ Model predictions completed!')
    
    # Test location-based data fetching
    print(f'\n🌍 TESTING LOCATION-BASED DATA FETCHING')
    print('='*50)
    
    test_locations = ["Mumbai", "Nanded,Maharashtra", "Delhi"]
    
    for location in test_locations:
        print(f'\n📍 Testing: {location}')
        print('-'*30)
        
        try:
            # Test weather data
            weather_response = requests.get(f'http://127.0.0.1:5000/api/weather?location={location}', timeout=10)
            if weather_response.status_code == 200:
                weather_data = weather_response.json()
                rainfall_7d = sum(day['day']['totalprecip_mm'] for day in weather_data['forecast']['forecastday'])
                print(f'🌧️  7-day rainfall: {rainfall_7d:.1f}mm')
            
            # Test terrain data  
            terrain_response = requests.get(f'http://127.0.0.1:5000/api/terrain?location={location}', timeout=10)
            if terrain_response.status_code == 200:
                terrain_data = terrain_response.json()
                print(f'🏔️  Elevation: {terrain_data["elevation"]}m')
                print(f'📐 Slope: {terrain_data["slope"]:.1f}°')
                print(f'💧 Soil Moisture: {terrain_data["soil_moisture"]:.1f}%')
                print(f'🌱 NDVI: {terrain_data["ndvi"]:.3f}')
                print(f'🌍 Soil Type: {terrain_data["soil_type"]}')
                
        except Exception as e:
            print(f'❌ Error: {str(e)}')

if __name__ == "__main__":
    test_predictions()
