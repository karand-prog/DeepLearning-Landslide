import requests
import os
import numpy as np
from datetime import datetime
import rasterio
from rasterio.warp import transform_bounds
import json

NASA_USERNAME = os.environ.get('NASA_USERNAME', '')
NASA_PASSWORD = os.environ.get('NASA_PASSWORD', '')

def get_elevation(lat, lon):
    """
    Get elevation data for a given latitude and longitude using SRTM data from NASA's Earthdata API.
    """
    try:
        # NASA Earthdata API endpoint for SRTM data
        base_url = "https://cmr.earthdata.nasa.gov/search/granules.umm_json"
        
        # Search parameters for SRTM data
        params = {
            'collection_concept_id': 'C1000000240-SRTMGL1',  # SRTM GL1 collection
            'bounding_box': f"{lon-0.01},{lat-0.01},{lon+0.01},{lat+0.01}",
            'temporal': f"{datetime.now().strftime('%Y-%m-%d')}T00:00:00Z,{datetime.now().strftime('%Y-%m-%d')}T23:59:59Z"
        }
        
        # Make request to NASA Earthdata API
        response = requests.get(base_url, params=params, auth=(NASA_USERNAME, NASA_PASSWORD))
        response.raise_for_status()
        
        # Parse response
        data = response.json()
        
        if not data.get('hits'):
            raise Exception("No SRTM data found for the given coordinates")
            
        # Get the download URL for the SRTM data
        download_url = data['results'][0]['links'][0]['href']
        
        # Download and process the SRTM data
        with rasterio.open(download_url) as src:
            # Read the elevation data
            elevation_data = src.read(1)
            
            # Get the elevation value at the specified coordinates
            row, col = src.index(lon, lat)
            elevation = elevation_data[row, col]
            
            return float(elevation)
            
    except Exception as e:
        print(f"Error fetching elevation data: {str(e)}")
        # Fallback to approximate elevation based on region
        # These are rough estimates based on typical elevations in India
        region_elevations = {
            'Himalayas': 3000,
            'Western Ghats': 1000,
            'Eastern Ghats': 800,
            'Deccan Plateau': 600,
            'Indo-Gangetic Plain': 200,
            'Coastal Plains': 50
        }
        
        # Determine region based on coordinates
        if lat >= 30:  # Himalayas
            return region_elevations['Himalayas']
        elif 20 <= lat < 30 and lon < 80:  # Western Ghats
            return region_elevations['Western Ghats']
        elif 20 <= lat < 30 and lon >= 80:  # Eastern Ghats
            return region_elevations['Eastern Ghats']
        elif 15 <= lat < 20:  # Deccan Plateau
            return region_elevations['Deccan Plateau']
        elif lat < 15 and 70 <= lon <= 90:  # Coastal Plains
            return region_elevations['Coastal Plains']
        else:  # Indo-Gangetic Plain
            return region_elevations['Indo-Gangetic Plain'] 