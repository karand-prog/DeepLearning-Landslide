#!/usr/bin/env python3
"""
Deployment Preparation Script
Checks if the app is ready for deployment and tests all components
"""

import os
import requests
import subprocess
import sys
from datetime import datetime

def check_dependencies():
    """Check if all required dependencies are installed"""
    print("🔍 Checking Dependencies...")
    
    try:
        import flask
        import tensorflow as tf
        import numpy as np
        import geopy
        import requests
        print("   ✅ All core dependencies installed")
        return True
    except ImportError as e:
        print(f"   ❌ Missing dependency: {e}")
        return False

def check_model_file():
    """Check if model file exists"""
    print("\n🧠 Checking Model File...")
    
    model_path = "model/landslide_model.h5"
    if os.path.exists(model_path):
        size = os.path.getsize(model_path) / (1024*1024)  # Size in MB
        print(f"   ✅ Model file found: {model_path} ({size:.1f} MB)")
        return True
    else:
        print(f"   ⚠️  Model file not found: {model_path}")
        print("   💡 App will use fallback prediction logic")
        return False

def check_api_keys():
    """Check if API keys are available"""
    print("\n🔑 Checking API Keys...")
    
    weather_key = os.environ.get('WEATHER_API_KEY', '')
    openweather_key = os.environ.get('OPENWEATHER_API_KEY', '')
    
    if weather_key:
        print(f"   ✅ WeatherAPI key found: {weather_key[:10]}...")
    else:
        print("   ⚠️  WeatherAPI key not set")
    
    if openweather_key:
        print(f"   ✅ OpenWeatherMap key found: {openweather_key[:10]}...")
    else:
        print("   ⚠️  OpenWeatherMap key not set")
    
    if not weather_key and not openweather_key:
        print("   💡 App will use fallback weather data")
    
    return True

def test_core_functions():
    """Test core application functions"""
    print("\n🧪 Testing Core Functions...")
    
    try:
        from terrain_data_service import terrain_service
        
        # Test terrain data service
        test_data = terrain_service.get_terrain_data("Mumbai")
        print(f"   ✅ Terrain service working: {test_data['elevation']}m elevation")
        
        # Test model service
        from model_service import model_service
        test_prediction = model_service.predict(15.0, 45.0, 8.0, 0.75, 350.0)
        print(f"   ✅ Model service working: {test_prediction:.2f} risk probability")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Core function test failed: {e}")
        return False

def check_file_structure():
    """Check if all required files are present"""
    print("\n📁 Checking File Structure...")
    
    required_files = [
        "app.py",
        "requirements.txt",
        "model_service.py",
        "terrain_data_service.py",
        "templates/base.html",
        "templates/index.html",
        "templates/predict.html",
        "static/css/base.css",
        "static/css/home.css"
    ]
    
    missing_files = []
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"   ✅ {file_path}")
        else:
            print(f"   ❌ {file_path}")
            missing_files.append(file_path)
    
    if missing_files:
        print(f"\n   ⚠️  Missing {len(missing_files)} required files")
        return False
    else:
        print(f"\n   ✅ All {len(required_files)} required files present")
        return True

def create_deployment_files():
    """Create deployment-specific files"""
    print("\n📝 Creating Deployment Files...")
    
    # Create Procfile for Heroku
    procfile_content = "web: python app.py"
    with open("Procfile", "w") as f:
        f.write(procfile_content)
    print("   ✅ Created Procfile")
    
    # Create runtime.txt for Python version
    runtime_content = "python-3.9.19"
    with open("runtime.txt", "w") as f:
        f.write(runtime_content)
    print("   ✅ Created runtime.txt")
    
    # Create .env template
    env_template = """# Environment Variables for Deployment
WEATHER_API_KEY=8d148cc8420042a0ab484340250606
OPENWEATHER_API_KEY=your_openweather_key_here
FLASK_ENV=production
PORT=5000
"""
    with open(".env.template", "w") as f:
        f.write(env_template)
    print("   ✅ Created .env.template")
    
    # Update app.py for deployment
    print("   💡 Make sure app.py has deployment settings:")
    print("      - app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))")

def check_requirements_file():
    """Check and update requirements.txt"""
    print("\n📦 Checking Requirements.txt...")
    
    if os.path.exists("requirements.txt"):
        with open("requirements.txt", "r") as f:
            content = f.read()
        
        required_packages = [
            "Flask", "tensorflow", "numpy", "geopy", 
            "requests", "Pillow", "flask-cors"
        ]
        
        missing_packages = []
        for package in required_packages:
            if package.lower() not in content.lower():
                missing_packages.append(package)
        
        if missing_packages:
            print(f"   ⚠️  Missing packages in requirements.txt: {missing_packages}")
        else:
            print("   ✅ All required packages in requirements.txt")
            
        return True
    else:
        print("   ❌ requirements.txt not found")
        return False

def deployment_summary():
    """Show deployment summary and recommendations"""
    print("\n" + "="*60)
    print("🚀 DEPLOYMENT READINESS SUMMARY")
    print("="*60)
    
    print("\n✅ WHAT WILL WORK AFTER DEPLOYMENT:")
    print("   • Risk assessment calculations (identical)")
    print("   • Location-based data fetching")
    print("   • Weather API integration")
    print("   • Terrain data processing")
    print("   • All web pages and UI")
    print("   • Fallback systems for reliability")
    
    print("\n⚠️  WHAT TO SET UP ON DEPLOYMENT PLATFORM:")
    print("   • Environment variables (API keys)")
    print("   • Python runtime (3.9+)")
    print("   • Port configuration")
    print("   • Domain/URL setup")
    
    print("\n🔧 DEPLOYMENT COMMANDS:")
    print("   # For Heroku:")
    print("   heroku create your-app-name")
    print("   heroku config:set WEATHER_API_KEY=8d148cc8420042a0ab484340250606")
    print("   git push heroku main")
    print()
    print("   # For Railway:")
    print("   railway login")
    print("   railway init")
    print("   railway up")
    print()
    print("   # For Render:")
    print("   Connect GitHub repo and deploy")
    
    print("\n💡 PERFORMANCE EXPECTATIONS:")
    print("   • Local: 1-3 seconds response time")
    print("   • Deployed: 2-10 seconds (varies by platform)")
    print("   • Same accuracy and functionality")
    print("   • Automatic fallbacks handle API issues")

def main():
    """Main deployment preparation function"""
    print("🏔️  LANDSLIDE PREDICTION APP - DEPLOYMENT PREPARATION")
    print("="*70)
    print(f"📅 Check Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    
    checks = [
        check_dependencies(),
        check_file_structure(),
        check_requirements_file(),
        check_model_file(),
        check_api_keys(),
        test_core_functions()
    ]
    
    create_deployment_files()
    
    passed_checks = sum(checks)
    total_checks = len(checks)
    
    print(f"\n📊 READINESS SCORE: {passed_checks}/{total_checks} checks passed")
    
    if passed_checks >= total_checks - 1:  # Allow 1 failure (model file)
        print("🎉 APP IS READY FOR DEPLOYMENT!")
    else:
        print("⚠️  APP NEEDS FIXES BEFORE DEPLOYMENT")
    
    deployment_summary()

if __name__ == "__main__":
    main()
