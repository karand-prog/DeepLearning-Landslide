#!/usr/bin/env python3
"""
Risk Assessment Examples - Shows how the system generates different risk levels
"""

import requests
import json
from datetime import datetime

def test_risk_scenarios():
    """Test different risk scenarios to show how the system works"""
    
    print("🏔️  LANDSLIDE RISK ASSESSMENT ANALYSIS")
    print("=" * 60)
    print(f"📅 Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print()
    
    # Test scenarios with different risk levels
    scenarios = [
        {
            "name": "🟢 LOW RISK SCENARIO",
            "description": "Stable weather, low rainfall, good vegetation",
            "data": {
                "rainfall_7d": 15.0,      # Low rainfall
                "soil_moisture": 45.0,     # Low soil moisture  
                "slope": 8.0,              # Gentle slope
                "ndvi": 0.75,              # Good vegetation
                "elevation": 350.0         # Moderate elevation
            }
        },
        {
            "name": "🟡 MEDIUM RISK SCENARIO", 
            "description": "Moderate rainfall, steeper slope, average conditions",
            "data": {
                "rainfall_7d": 85.0,       # Moderate rainfall
                "soil_moisture": 68.0,     # Moderate soil moisture
                "slope": 25.0,             # Moderate slope
                "ndvi": 0.45,              # Average vegetation
                "elevation": 520.0         # Higher elevation
            }
        },
        {
            "name": "🔴 HIGH RISK SCENARIO",
            "description": "Heavy rainfall, steep slope, saturated soil",
            "data": {
                "rainfall_7d": 185.0,      # Heavy rainfall
                "soil_moisture": 88.0,     # High soil moisture
                "slope": 42.0,             # Steep slope  
                "ndvi": 0.25,              # Poor vegetation
                "elevation": 680.0         # High elevation
            }
        },
        {
            "name": "🚨 EXTREME RISK SCENARIO",
            "description": "Extreme weather, very steep slope, saturated conditions",
            "data": {
                "rainfall_7d": 275.0,      # Extreme rainfall
                "soil_moisture": 92.0,     # Very high soil moisture
                "slope": 55.0,             # Very steep slope
                "ndvi": 0.15,              # Very poor vegetation  
                "elevation": 750.0         # Very high elevation
            }
        }
    ]
    
    for i, scenario in enumerate(scenarios, 1):
        print(f"\n{scenario['name']}")
        print("-" * 50)
        print(f"📝 Description: {scenario['description']}")
        print()
        
        # Show input parameters
        print("📊 INPUT PARAMETERS:")
        data = scenario['data']
        print(f"   🌧️  7-Day Rainfall: {data['rainfall_7d']} mm")
        print(f"   💧 Soil Moisture: {data['soil_moisture']}%")
        print(f"   📐 Slope Angle: {data['slope']}°")
        print(f"   🌱 NDVI (Vegetation): {data['ndvi']}")
        print(f"   🏔️  Elevation: {data['elevation']} m")
        print()
        
        # Analyze risk factors
        print("⚠️  RISK FACTOR ANALYSIS:")
        risk_factors = []
        
        # Rainfall analysis
        if data['rainfall_7d'] > 150:
            risk_factors.append("❌ EXTREME rainfall - Very high landslide trigger")
        elif data['rainfall_7d'] > 100:
            risk_factors.append("⚠️  HIGH rainfall - Significant landslide risk")
        elif data['rainfall_7d'] > 50:
            risk_factors.append("⚠️  MODERATE rainfall - Some landslide risk")
        else:
            risk_factors.append("✅ LOW rainfall - Minimal landslide trigger")
        
        # Soil moisture analysis
        if data['soil_moisture'] > 85:
            risk_factors.append("❌ SATURATED soil - Very unstable conditions")
        elif data['soil_moisture'] > 70:
            risk_factors.append("⚠️  HIGH soil moisture - Unstable conditions")
        elif data['soil_moisture'] > 50:
            risk_factors.append("⚠️  MODERATE soil moisture - Some instability")
        else:
            risk_factors.append("✅ LOW soil moisture - Stable conditions")
        
        # Slope analysis
        if data['slope'] > 40:
            risk_factors.append("❌ VERY STEEP slope - Extremely vulnerable")
        elif data['slope'] > 25:
            risk_factors.append("⚠️  STEEP slope - High vulnerability")
        elif data['slope'] > 15:
            risk_factors.append("⚠️  MODERATE slope - Some vulnerability")
        else:
            risk_factors.append("✅ GENTLE slope - Low vulnerability")
        
        # Vegetation analysis
        if data['ndvi'] < 0.3:
            risk_factors.append("❌ POOR vegetation - High erosion risk")
        elif data['ndvi'] < 0.5:
            risk_factors.append("⚠️  MODERATE vegetation - Some erosion risk")
        else:
            risk_factors.append("✅ GOOD vegetation - Low erosion risk")
        
        # Elevation analysis  
        if 300 <= data['elevation'] <= 800:
            risk_factors.append("⚠️  VULNERABLE elevation range")
        else:
            risk_factors.append("✅ Lower risk elevation range")
        
        for factor in risk_factors:
            print(f"   {factor}")
        print()
        
        # Predict expected risk level
        print("🎯 EXPECTED RISK ASSESSMENT:")
        
        # Count risk indicators
        high_risk_count = sum(1 for factor in risk_factors if "❌" in factor)
        medium_risk_count = sum(1 for factor in risk_factors if "⚠️" in factor)
        low_risk_count = sum(1 for factor in risk_factors if "✅" in factor)
        
        if high_risk_count >= 2:
            expected_risk = "HIGH"
            expected_prob = "70-95%"
            print(f"   🔴 Expected Level: {expected_risk}")
            print(f"   📈 Expected Probability: {expected_prob}")
            print(f"   🚨 Actions: Immediate evacuation planning, continuous monitoring")
        elif high_risk_count >= 1 or medium_risk_count >= 3:
            expected_risk = "MEDIUM"
            expected_prob = "40-70%"
            print(f"   🟡 Expected Level: {expected_risk}")
            print(f"   📈 Expected Probability: {expected_prob}")
            print(f"   ⚠️  Actions: Stay alert, prepare emergency kit, monitor conditions")
        else:
            expected_risk = "LOW"
            expected_prob = "0-40%"
            print(f"   🟢 Expected Level: {expected_risk}")
            print(f"   📈 Expected Probability: {expected_prob}")
            print(f"   ✅ Actions: Continue monitoring, no immediate action needed")
        
        print()
        
        # Try to get actual prediction from the API (if running)
        try:
            response = requests.post(
                'http://127.0.0.1:5000/api/predict',
                json=data,
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                actual_prob = result['probability']
                actual_risk = result['risk_level']
                
                print("🤖 ACTUAL MODEL PREDICTION:")
                print(f"   🎯 Actual Level: {actual_risk}")
                print(f"   📊 Actual Probability: {actual_prob:.1f}%")
                
                # Compare with expectation
                if actual_risk.upper() == expected_risk:
                    print(f"   ✅ Matches expected risk level!")
                else:
                    print(f"   ⚠️  Different from expected ({expected_risk})")
                
        except Exception as e:
            print("🤖 ACTUAL MODEL PREDICTION:")
            print(f"   ❌ Flask API not accessible: {str(e)}")
            print(f"   💡 Run 'python app.py' to test actual predictions")
        
        if i < len(scenarios):
            print("\n" + "="*60)

    # Summary explanation
    print(f"\n\n📚 RISK ASSESSMENT BASIS:")
    print("-" * 30)
    print("The system determines risk levels based on:")
    print("1. 🧠 MACHINE LEARNING MODEL trained on historical landslide data")
    print("2. 🌍 REAL-TIME ENVIRONMENTAL DATA from verified sources")
    print("3. 📊 SCIENTIFIC THRESHOLDS based on geological research")
    print("4. 🔄 MULTI-FACTOR ANALYSIS considering all parameters together")
    print()
    print("Risk is NOT arbitrary - it's calculated from:")
    print("• Rainfall intensity and duration")
    print("• Soil saturation levels")  
    print("• Slope steepness and stability")
    print("• Vegetation cover and erosion protection")
    print("• Elevation and topographical factors")
    print("• Historical landslide patterns")
    print()
    print("🎯 The model outputs a PROBABILITY SCORE (0-100%)")
    print("📋 This probability is then classified into risk levels:")
    print("   • 0-40%: LOW Risk")
    print("   • 40-70%: MEDIUM Risk") 
    print("   • 70-100%: HIGH Risk")

if __name__ == "__main__":
    test_risk_scenarios()
