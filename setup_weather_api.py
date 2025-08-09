#!/usr/bin/env python3
"""
Setup script for weather API configuration
"""

import os
import requests
from datetime import datetime

def test_weather_api_key(api_key, api_type="WeatherAPI.com"):
    """Test if a weather API key is working"""
    try:
        if api_type == "WeatherAPI.com":
            response = requests.get(
                'https://api.weatherapi.com/v1/forecast.json',
                params={
                    'key': api_key,
                    'q': 'Mumbai',
                    'days': 1
                },
                timeout=10
            )
        elif api_type == "OpenWeatherMap":
            response = requests.get(
                'https://api.openweathermap.org/data/2.5/weather',
                params={
                    'lat': 19.0760,
                    'lon': 72.8777,
                    'appid': api_key,
                    'units': 'metric'
                },
                timeout=10
            )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ {api_type} API key is working!")
            return True
        else:
            print(f"❌ {api_type} API key failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ {api_type} API key test failed: {str(e)}")
        return False

def main():
    """Main setup function"""
    print("🌤️  Weather API Setup")
    print("=" * 50)
    
    # Check current API keys
    print("\n📋 Current API Keys:")
    weather_api_key = os.environ.get('WEATHER_API_KEY', '8d148cc8420042a0ab484340250606')
    openweather_api_key = os.environ.get('OPENWEATHER_API_KEY', '')
    
    print(f"   WeatherAPI.com: {'✅ Configured' if weather_api_key else '❌ Not configured'}")
    print(f"   OpenWeatherMap: {'✅ Configured' if openweather_api_key else '❌ Not configured'}")
    
    # Test API keys
    print("\n🧪 Testing API Keys:")
    weather_working = test_weather_api_key(weather_api_key, "WeatherAPI.com")
    
    if openweather_api_key:
        openweather_working = test_weather_api_key(openweather_api_key, "OpenWeatherMap")
    else:
        openweather_working = False
    
    # Recommendations
    print("\n💡 Recommendations:")
    
    if not weather_working:
        print("   • WeatherAPI.com key is not working")
        print("   • Get a free key from: https://www.weatherapi.com/")
        print("   • Set environment variable: WEATHER_API_KEY=your_key_here")
    
    if not openweather_working:
        print("   • OpenWeatherMap key is not configured or not working")
        print("   • Get a free key from: https://openweathermap.org/api")
        print("   • Set environment variable: OPENWEATHER_API_KEY=your_key_here")
    
    if weather_working or openweather_working:
        print("   ✅ At least one weather API is working!")
        print("   • The system will use real weather data")
    else:
        print("   ⚠️  No weather APIs are working")
        print("   • The system will use fallback data")
    
    # Instructions for setting up environment variables
    print("\n🔧 Setup Instructions:")
    print("1. Get API keys from the websites mentioned above")
    print("2. Create a .env file in your project root:")
    print("   WEATHER_API_KEY=your_weatherapi_key_here")
    print("   OPENWEATHER_API_KEY=your_openweather_key_here")
    print("3. Restart your Flask application")
    
    # Test the Flask API
    print("\n🌐 Testing Flask Weather API:")
    try:
        response = requests.get('http://127.0.0.1:5000/api/weather?location=Mumbai')
        if response.status_code == 200:
            data = response.json()
            print("   ✅ Flask API is working!")
            print(f"   📍 Location: {data['location']['name']}")
            print(f"   🌡️  Temperature: {data['current']['temp_c']}°C")
            print(f"   💧 Rainfall: {data['current']['precip_mm']}mm")
        else:
            print(f"   ❌ Flask API error: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Flask API not accessible: {str(e)}")
        print("   • Make sure Flask app is running: python app.py")

if __name__ == "__main__":
    main()
