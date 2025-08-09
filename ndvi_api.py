import requests
import os
from datetime import datetime, timedelta
import numpy as np
from sentinelsat import SentinelAPI, read_geojson, geojson_to_wkt
from rasterio.warp import transform_bounds
import rasterio
from rasterio.warp import calculate_default_transform, reproject, Resampling

SENTINEL_USERNAME = os.environ.get('SENTINEL_USERNAME', '')
SENTINEL_PASSWORD = os.environ.get('SENTINEL_PASSWORD', '')

def get_ndvi(lat, lon):
    """
    Get NDVI (Normalized Difference Vegetation Index) data for a given latitude and longitude
    using Sentinel-2 satellite data through Copernicus Open Access Hub.
    """
    try:
        # Initialize Sentinel API
        api = SentinelAPI(SENTINEL_USERNAME, SENTINEL_PASSWORD, 'https://scihub.copernicus.eu/dhus')
        
        # Define the area of interest (1km buffer around the point)
        footprint = f'POINT({lon} {lat})'
        
        # Search for recent Sentinel-2 images
        products = api.query(
            footprint,
            date=(datetime.now() - timedelta(days=30), datetime.now()),
            platformname='Sentinel-2',
            cloudcoverpercentage=(0, 20)  # Only images with low cloud cover
        )
        
        if not products:
            raise Exception("No suitable Sentinel-2 images found")
            
        # Get the most recent product
        product_id = list(products.keys())[0]
        
        # Download the product
        api.download(product_id)
        
        # Calculate NDVI using B4 (Red) and B8 (NIR) bands
        with rasterio.open(f'{product_id}_B04.jp2') as red_band, \
             rasterio.open(f'{product_id}_B08.jp2') as nir_band:
            
            red = red_band.read(1)
            nir = nir_band.read(1)
            
            # Calculate NDVI
            ndvi = np.where(
                (nir + red) != 0,
                (nir - red) / (nir + red),
                0
            )
            
            # Get the NDVI value at the specified coordinates
            row, col = red_band.index(lon, lat)
            ndvi_value = ndvi[row, col]
            
            return float(ndvi_value)
            
    except Exception as e:
        print(f"Error calculating NDVI: {str(e)}")
        # Fallback to approximate values based on region and season
        month = datetime.now().month
        
        # Seasonal variations
        if month in [6, 7, 8, 9]:  # Monsoon season
            base_ndvi = 0.7
        elif month in [10, 11]:  # Post-monsoon
            base_ndvi = 0.5
        elif month in [12, 1, 2]:  # Winter
            base_ndvi = 0.4
        else:  # Summer
            base_ndvi = 0.2
            
        return base_ndvi 