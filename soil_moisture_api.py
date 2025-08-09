import requests
import os
import numpy as np
from datetime import datetime, timedelta
import rasterio
from rasterio.warp import transform_bounds
import json

NASA_USERNAME = os.environ.get('NASA_USERNAME', '')
NASA_PASSWORD = os.environ.get('NASA_PASSWORD', '')

def get_soil_moisture(lat, lon):
    """
    Get soil moisture data for a given latitude and longitude using NASA's SMAP (Soil Moisture Active Passive) data.
    """
    try:
        # NASA Earthdata API endpoint for SMAP data
        base_url = "https://cmr.earthdata.nasa.gov/search/granules.umm_json"
        
        # Search parameters for SMAP data
        params = {
            'collection_concept_id': 'C1940468264-GES_DISC',  # SMAP L3 Global 36 km EASE-Grid Soil Moisture
            'bounding_box': f"{lon-0.01},{lat-0.01},{lon+0.01},{lat+0.01}",
            'temporal': f"{datetime.now().strftime('%Y-%m-%d')}T00:00:00Z,{datetime.now().strftime('%Y-%m-%d')}T23:59:59Z"
        }
        
        # Make request to NASA Earthdata API
        response = requests.get(base_url, params=params, auth=(NASA_USERNAME, NASA_PASSWORD))
        response.raise_for_status()
        
        # Parse response
        data = response.json()
        
        if not data.get('hits'):
            raise Exception("No SMAP data found for the given coordinates")
            
        # Get the download URL for the SMAP data
        download_url = data['results'][0]['links'][0]['href']
        
        # Download and process the SMAP data
        with rasterio.open(download_url) as src:
            # Read the soil moisture data
            soil_moisture_data = src.read(1)
            
            # Get the soil moisture value at the specified coordinates
            row, col = src.index(lon, lat)
            soil_moisture = soil_moisture_data[row, col]
            
            # Convert to percentage (SMAP data is in m³/m³)
            soil_moisture_percentage = float(soil_moisture * 100)
            
            return soil_moisture_percentage
            
    except Exception as e:
        print(f"Error fetching soil moisture data: {str(e)}")
        # Fallback to approximate values based on region and season
        month = datetime.now().month
        
        # Base moisture levels by region
        region_moisture = {
            'Himalayas': 60,
            'Western Ghats': 75,
            'Eastern Ghats': 70,
            'Deccan Plateau': 45,
            'Indo-Gangetic Plain': 65,
            'Coastal Plains': 80
        }
        
        # Seasonal adjustments
        season_factor = {
            'monsoon': 1.3,      # June to September
            'post_monsoon': 1.1,  # October to November
            'winter': 0.9,       # December to February
            'summer': 0.7        # March to May
        }
        
        # Determine region based on coordinates
        if lat >= 30:  # Himalayas
            base_moisture = region_moisture['Himalayas']
        elif 20 <= lat < 30 and lon < 80:  # Western Ghats
            base_moisture = region_moisture['Western Ghats']
        elif 20 <= lat < 30 and lon >= 80:  # Eastern Ghats
            base_moisture = region_moisture['Eastern Ghats']
        elif 15 <= lat < 20:  # Deccan Plateau
            base_moisture = region_moisture['Deccan Plateau']
        elif lat < 15 and 70 <= lon <= 90:  # Coastal Plains
            base_moisture = region_moisture['Coastal Plains']
        else:  # Indo-Gangetic Plain
            base_moisture = region_moisture['Indo-Gangetic Plain']
            
        # Determine season
        if month in [6, 7, 8, 9]:
            season = 'monsoon'
        elif month in [10, 11]:
            season = 'post_monsoon'
        elif month in [12, 1, 2]:
            season = 'winter'
        else:
            season = 'summer'
            
        # Calculate final moisture value
        moisture = base_moisture * season_factor[season]
        
        # Ensure value is within reasonable bounds
        return min(95, max(20, moisture)) 