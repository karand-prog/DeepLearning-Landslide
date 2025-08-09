import requests
import json
import numpy as np
from PIL import Image
import io
import base64

def test_prediction(location, expected_risk_level=None):
    """Test prediction for a given location"""
    print(f"\nTesting location: {location}")
    
    # First get terrain data
    terrain_response = requests.get(f'http://localhost:5000/api/terrain?location={location}')
    if terrain_response.status_code != 200:
        print(f"Error getting terrain data: {terrain_response.json()}")
        return
    
    terrain_data = terrain_response.json()
    print("\nTerrain Data:")
    print(f"Elevation: {terrain_data['elevation']}m")
    print(f"NDVI: {terrain_data['ndvi']}")
    print(f"Slope: {terrain_data['slope']}°")
    print(f"Soil Moisture: {terrain_data['soil_moisture']}%")
    print(f"Soil Type: {terrain_data['soil_type']}")
    
    # Test different rainfall scenarios
    rainfall_scenarios = [50.0, 150.0, 300.0]  # Low, Medium, High rainfall
    
    for rainfall in rainfall_scenarios:
        print(f"\nTesting with rainfall: {rainfall}mm")
        
        # Create prediction request
        prediction_data = {
            'rainfall_7d': rainfall,
            'soil_moisture': terrain_data['soil_moisture'],
            'slope': terrain_data['slope'],
            'ndvi': terrain_data['ndvi'],
            'elevation': terrain_data['elevation']
        }
        
        # Make prediction request
        prediction_response = requests.post(
            'http://localhost:5000/api/predict',
            json=prediction_data
        )
        
        if prediction_response.status_code != 200:
            print(f"Error making prediction: {prediction_response.json()}")
            continue
        
        result = prediction_response.json()
        print("\nPrediction Result:")
        print(f"Risk Level: {result['risk_level']}")
        print(f"Probability: {result['probability']:.2f}%")
        print("\nRisk Factors:")
        for factor in result['risk_factors']:
            print(f"- {factor}")
        print("\nRecommendations:")
        for rec in result['recommendations']:
            print(f"- {rec}")
        
        if expected_risk_level and result['risk_level'] != expected_risk_level:
            print(f"\nWARNING: Expected risk level {expected_risk_level} but got {result['risk_level']}")

def test_edge_cases():
    """Test edge cases with extreme values"""
    print("\nTesting Edge Cases:")
    
    # Test case 1: Very high rainfall
    test_prediction("Mumbai, Maharashtra")
    
    # Test case 2: Very steep slope
    test_prediction("Darjeeling, West Bengal")
    
    # Test case 3: Low risk area
    test_prediction("Delhi, India")
    
    # Test case 4: Coastal area
    test_prediction("Kochi, Kerala")

def test_model_consistency():
    """Test model consistency with same inputs"""
    print("\nTesting Model Consistency:")
    
    # Test same location multiple times
    for i in range(3):
        print(f"\nTest {i+1}:")
        test_prediction("Pune, Maharashtra")

if __name__ == "__main__":
    print("Starting Model Tests...")
    
    # Test basic functionality
    test_prediction("Pune, Maharashtra")
    
    # Test edge cases
    test_edge_cases()
    
    # Test model consistency
    test_model_consistency() 