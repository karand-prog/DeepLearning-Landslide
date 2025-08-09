#!/usr/bin/env python3
"""
Test script for the new terrain data service
"""

import requests
import json
from terrain_data_service import terrain_service

def test_terrain_data(location):
    """Test terrain data for a specific location"""
    try:
        print(f"\n📍 Testing location: {location}")
        
        # Test the terrain service directly
        terrain_data = terrain_service.get_terrain_data(location)
        
        print(f"   ✅ Terrain data retrieved successfully!")
        print(f"   🏔️  Elevation: {terrain_data['elevation']} m")
        print(f"   🌱 NDVI: {terrain_data['ndvi']}")
        print(f"   📐 Slope: {terrain_data['slope']}°")
        print(f"   💧 Soil Moisture: {terrain_data['soil_moisture']}%")
        print(f"   🌍 Soil Type: {terrain_data['soil_type']}")
        print(f"   📍 Coordinates: {terrain_data['coordinates']['lat']}, {terrain_data['coordinates']['lon']}")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
        return False

def test_flask_api(location):
    """Test the Flask API endpoint"""
    try:
        print(f"\n🌐 Testing Flask API for: {location}")
        
        response = requests.get(f'http://127.0.0.1:5000/api/terrain?location={location}')
        
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Flask API working!")
            print(f"   🏔️  Elevation: {data['elevation']} m")
            print(f"   🌱 NDVI: {data['ndvi']}")
            print(f"   📐 Slope: {data['slope']}°")
            print(f"   💧 Soil Moisture: {data['soil_moisture']}%")
            print(f"   🌍 Soil Type: {data['soil_type']}")
            return True
        else:
            print(f"   ❌ Flask API error: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"   ❌ Flask API not accessible: {str(e)}")
        return False

def main():
    """Main test function"""
    print("🏔️  Terrain Data Service Test")
    print("=" * 50)
    
    # Test locations
    test_locations = [
        "Mumbai",
        "Delhi", 
        "Bangalore",
        "Nanded",
        "Purna,Maharashtra",
        "Nagpur,Maharashtra",
        "Aurangabad,Maharashtra",
        "Solapur,Maharashtra",
        "Kolhapur,Maharashtra",
        "Nashik,Maharashtra",
        "Amravati,Maharashtra",
        "Akola,Maharashtra",
        "Yavatmal,Maharashtra",
        "Wardha,Maharashtra",
        "Chandrapur,Maharashtra",
        "Gadchiroli,Maharashtra",
        "Gondia,Maharashtra",
        "Bhandara,Maharashtra",
        "Washim,Maharashtra",
        "Buldhana,Maharashtra",
        "Jalgaon,Maharashtra",
        "Dhule,Maharashtra",
        "Nandurbar,Maharashtra",
        "Thane,Maharashtra",
        "Palghar,Maharashtra",
        "Raigad,Maharashtra",
        "Ratnagiri,Maharashtra",
        "Sindhudurg,Maharashtra",
        "Satara,Maharashtra",
        "Sangli,Maharashtra",
        "Beed,Maharashtra",
        "Latur,Maharashtra",
        "Osmanabad,Maharashtra",
        "Parbhani,Maharashtra",
        "Hingoli,Maharashtra",
        "Jalna,Maharashtra"
    ]
    
    print(f"\n🧪 Testing {len(test_locations)} locations...")
    
    # Test terrain service directly
    print("\n📊 Testing Terrain Service Directly:")
    service_success = 0
    for location in test_locations[:5]:  # Test first 5 locations
        if test_terrain_data(location):
            service_success += 1
    
    # Test Flask API
    print("\n📊 Testing Flask API:")
    api_success = 0
    for location in test_locations[:5]:  # Test first 5 locations
        if test_flask_api(location):
            api_success += 1
    
    # Summary
    print(f"\n📈 Test Results:")
    print(f"   Terrain Service: {service_success}/5 successful")
    print(f"   Flask API: {api_success}/5 successful")
    
    if service_success > 0:
        print(f"   ✅ Terrain data service is working!")
    else:
        print(f"   ❌ Terrain data service has issues")
    
    if api_success > 0:
        print(f"   ✅ Flask API is working!")
    else:
        print(f"   ❌ Flask API has issues")
    
    # Test specific data validation
    print(f"\n🔍 Data Validation:")
    try:
        test_data = terrain_service.get_terrain_data("Mumbai")
        
        # Check data ranges
        elevation_ok = 0 <= test_data['elevation'] <= 5000
        ndvi_ok = 0 <= test_data['ndvi'] <= 1
        slope_ok = 0 <= test_data['slope'] <= 90
        moisture_ok = 0 <= test_data['soil_moisture'] <= 100
        
        print(f"   Elevation range (0-5000m): {'✅' if elevation_ok else '❌'}")
        print(f"   NDVI range (0-1): {'✅' if ndvi_ok else '❌'}")
        print(f"   Slope range (0-90°): {'✅' if slope_ok else '❌'}")
        print(f"   Soil moisture range (0-100%): {'✅' if moisture_ok else '❌'}")
        print(f"   Soil type present: {'✅' if test_data['soil_type'] else '❌'}")
        
    except Exception as e:
        print(f"   ❌ Data validation failed: {str(e)}")

if __name__ == "__main__":
    main()
