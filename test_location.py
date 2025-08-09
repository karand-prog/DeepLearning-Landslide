#!/usr/bin/env python3
"""
Test script to verify location handling improvements
"""

import requests
import json

def test_location_weather(location):
    """Test weather API for a specific location"""
    try:
        response = requests.get(f'http://127.0.0.1:5000/api/weather?location={location}')
        if response.status_code == 200:
            data = response.json()
            print(f"\n✅ Location: {location}")
            print(f"   City: {data['location']['name']}")
            print(f"   Region: {data['location']['region']}")
            print(f"   Country: {data['location']['country']}")
            print(f"   Coordinates: {data['location']['lat']}, {data['location']['lon']}")
            print(f"   Current Temp: {data['current']['temp_c']}°C")
            print(f"   Current Rainfall: {data['current']['precip_mm']}mm")
            print(f"   Forecast Days: {len(data['forecast']['forecastday'])}")
            return True
        else:
            print(f"\n❌ Location: {location} - Status: {response.status_code}")
            return False
    except Exception as e:
        print(f"\n❌ Location: {location} - Error: {str(e)}")
        return False

def main():
    """Test various locations"""
    print("Testing Location Weather API...")
    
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
        "Jalna,Maharashtra",
        "Vidarbha",
        "Marathwada",
        "Konkan",
        "Western Maharashtra",
        "Khandesh"
    ]
    
    success_count = 0
    total_count = len(test_locations)
    
    for location in test_locations:
        if test_location_weather(location):
            success_count += 1
    
    print(f"\n📊 Test Results:")
    print(f"   Total Locations: {total_count}")
    print(f"   Successful: {success_count}")
    print(f"   Failed: {total_count - success_count}")
    print(f"   Success Rate: {(success_count/total_count)*100:.1f}%")

if __name__ == "__main__":
    main()
