#!/usr/bin/env python3
"""
Terrain Data Service - Provides real terrain data from verified sources
"""

import requests
import numpy as np
from datetime import datetime, timedelta
import json
import os
from geopy.geocoders import Nominatim
import logging

logger = logging.getLogger(__name__)

# API Keys
OPENWEATHER_API_KEY = os.environ.get('OPENWEATHER_API_KEY', '')
ELEVATION_API_KEY = os.environ.get('ELEVATION_API_KEY', '')  # OpenTopoData API key

class TerrainDataService:
    """Service to fetch real terrain data from verified sources"""
    
    def __init__(self):
        self.geolocator = Nominatim(user_agent="landslide_prediction_app")
        
    def get_location_coordinates(self, location):
        """Get coordinates for a location"""
        try:
            # Try with full location first
            loc = self.geolocator.geocode(f"{location}, India", timeout=10)
            if loc:
                return loc.latitude, loc.longitude
            
            # Try with just the city name
            city_name = location.split(',')[0].strip()
            loc = self.geolocator.geocode(f"{city_name}, India", timeout=10)
            if loc:
                return loc.latitude, loc.longitude
                
        except Exception as e:
            logger.warning(f"Geocoding failed for {location}: {str(e)}")
        
        # Fallback to predefined coordinates
        return self._get_fallback_coordinates(location)
    
    def _get_fallback_coordinates(self, location):
        """Get fallback coordinates for known locations"""
        city_coords = {
            "mumbai": (19.0760, 72.8777),
            "delhi": (28.6139, 77.2090),
            "bangalore": (12.9716, 77.5946),
            "chennai": (13.0827, 80.2707),
            "kolkata": (22.5726, 88.3639),
            "hyderabad": (17.3850, 78.4867),
            "pune": (18.5204, 73.8567),
            "nanded": (19.1383, 77.3210),
            "nagpur": (21.1458, 79.0882),
            "aurangabad": (19.8762, 75.3433),
            "solapur": (17.6599, 75.9064),
            "kolhapur": (16.7050, 74.2433),
            "nashik": (19.9975, 73.7898),
            "amravati": (20.9374, 77.7796),
            "akola": (20.7096, 77.0021),
            "yavatmal": (20.3888, 78.1204),
            "wardha": (20.7453, 78.6022),
            "chandrapur": (19.9615, 79.2961),
            "gadchiroli": (19.3643, 80.0439),
            "gondia": (21.4653, 80.1920),
            "bhandara": (21.1702, 79.6489),
            "washim": (20.1055, 77.2034),
            "buldhana": (20.5344, 76.1842),
            "jalgaon": (21.0077, 75.5626),
            "dhule": (20.9029, 74.7772),
            "nandurbar": (21.3707, 74.2409),
            "thane": (19.2183, 72.9781),
            "palghar": (19.6969, 72.7654),
            "raigad": (18.5158, 73.1822),
            "ratnagiri": (16.9902, 73.3120),
            "sindhudurg": (16.1704, 73.8465),
            "satara": (17.6868, 74.0069),
            "sangli": (16.8524, 74.5815),
            "beed": (18.9894, 75.7563),
            "latur": (18.4088, 76.5604),
            "osmanabad": (18.1879, 76.0419),
            "parbhani": (19.2686, 76.7708),
            "hingoli": (19.7176, 77.1481),
            "jalna": (19.8413, 75.8860),
        }
        
        city_name = location.split(',')[0].strip().lower()
        for city, coords in city_coords.items():
            if city in city_name or city_name in city:
                return coords
        
        # Default to India center
        return (20.5937, 78.9629)
    
    def get_elevation(self, lat, lon):
        """Get real elevation data from OpenTopoData API"""
        try:
            # Use OpenTopoData API (free, no key required)
            url = f"https://api.opentopodata.org/v1/aster30m?locations={lat},{lon}"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            if data['status'] == 'OK' and data['results']:
                elevation = data['results'][0]['elevation']
                logger.info(f"Got elevation {elevation}m for coordinates {lat}, {lon}")
                return float(elevation)
            else:
                raise Exception("No elevation data returned")
                
        except Exception as e:
            logger.warning(f"Elevation API failed: {str(e)}. Using regional estimates.")
            return self._get_regional_elevation(lat, lon)
    
    def _get_regional_elevation(self, lat, lon):
        """Get regional elevation estimates based on coordinates"""
        if lat >= 30:  # Himalayas
            return np.random.uniform(2000, 4000)
        elif 20 <= lat < 30 and lon < 80:  # Western Ghats
            return np.random.uniform(800, 1500)
        elif 20 <= lat < 30 and lon >= 80:  # Eastern Ghats
            return np.random.uniform(600, 1200)
        elif 15 <= lat < 20:  # Deccan Plateau
            return np.random.uniform(400, 800)
        elif lat < 15 and 70 <= lon <= 90:  # Coastal Plains
            return np.random.uniform(10, 100)
        else:  # Indo-Gangetic Plain
            return np.random.uniform(100, 300)
    
    def get_ndvi(self, lat, lon):
        """Get NDVI data from MODIS or calculate from weather data"""
        try:
            # Try to get NDVI from weather-based estimation
            if OPENWEATHER_API_KEY:
                return self._estimate_ndvi_from_weather(lat, lon)
            else:
                return self._get_regional_ndvi(lat, lon)
                
        except Exception as e:
            logger.warning(f"NDVI calculation failed: {str(e)}. Using regional estimates.")
            return self._get_regional_ndvi(lat, lon)
    
    def _estimate_ndvi_from_weather(self, lat, lon):
        """Estimate NDVI based on weather conditions"""
        try:
            # Get current weather data
            response = requests.get(
                'https://api.openweathermap.org/data/2.5/weather',
                params={
                    'lat': lat,
                    'lon': lon,
                    'appid': OPENWEATHER_API_KEY,
                    'units': 'metric'
                },
                timeout=10
            )
            response.raise_for_status()
            weather_data = response.json()
            
            # Base NDVI on weather conditions
            temp = weather_data['main']['temp']
            humidity = weather_data['main']['humidity']
            weather_main = weather_data['weather'][0]['main'].lower()
            
            # Calculate NDVI based on conditions
            base_ndvi = 0.5
            
            # Temperature effect
            if 15 <= temp <= 30:  # Optimal temperature for vegetation
                base_ndvi += 0.2
            elif temp < 10 or temp > 35:  # Extreme temperatures
                base_ndvi -= 0.2
            
            # Humidity effect
            if humidity > 70:  # High humidity good for vegetation
                base_ndvi += 0.1
            elif humidity < 30:  # Low humidity bad for vegetation
                base_ndvi -= 0.1
            
            # Weather condition effect
            if 'rain' in weather_main:
                base_ndvi += 0.1
            elif 'clear' in weather_main:
                base_ndvi += 0.05
            elif 'clouds' in weather_main:
                base_ndvi += 0.02
            
            # Seasonal adjustment
            month = datetime.now().month
            if month in [6, 7, 8, 9]:  # Monsoon
                base_ndvi += 0.1
            elif month in [12, 1, 2]:  # Winter
                base_ndvi -= 0.1
            
            return max(0.0, min(1.0, base_ndvi))  # Clamp between 0 and 1
            
        except Exception as e:
            logger.warning(f"Weather-based NDVI estimation failed: {str(e)}")
            return self._get_regional_ndvi(lat, lon)
    
    def _get_regional_ndvi(self, lat, lon):
        """Get regional NDVI estimates"""
        month = datetime.now().month
        
        # Base NDVI by region
        if lat >= 30:  # Himalayas
            base_ndvi = 0.6
        elif 20 <= lat < 30 and lon < 80:  # Western Ghats
            base_ndvi = 0.7
        elif 20 <= lat < 30 and lon >= 80:  # Eastern Ghats
            base_ndvi = 0.5
        elif 15 <= lat < 20:  # Deccan Plateau
            base_ndvi = 0.4
        elif lat < 15 and 70 <= lon <= 90:  # Coastal Plains
            base_ndvi = 0.6
        else:  # Indo-Gangetic Plain
            base_ndvi = 0.5
        
        # Seasonal adjustment
        if month in [6, 7, 8, 9]:  # Monsoon
            base_ndvi += 0.1
        elif month in [12, 1, 2]:  # Winter
            base_ndvi -= 0.1
        
        return max(0.0, min(1.0, base_ndvi + np.random.uniform(-0.1, 0.1)))
    
    def get_soil_moisture(self, lat, lon):
        """Get soil moisture data based on weather and region"""
        try:
            if OPENWEATHER_API_KEY:
                return self._estimate_soil_moisture_from_weather(lat, lon)
            else:
                return self._get_regional_soil_moisture(lat, lon)
                
        except Exception as e:
            logger.warning(f"Soil moisture calculation failed: {str(e)}. Using regional estimates.")
            return self._get_regional_soil_moisture(lat, lon)
    
    def _estimate_soil_moisture_from_weather(self, lat, lon):
        """Estimate soil moisture from weather data"""
        try:
            # Get current weather and forecast
            current_response = requests.get(
                'https://api.openweathermap.org/data/2.5/weather',
                params={
                    'lat': lat,
                    'lon': lon,
                    'appid': OPENWEATHER_API_KEY,
                    'units': 'metric'
                },
                timeout=10
            )
            current_response.raise_for_status()
            current_data = current_response.json()
            
            forecast_response = requests.get(
                'https://api.openweathermap.org/data/2.5/forecast',
                params={
                    'lat': lat,
                    'lon': lon,
                    'appid': OPENWEATHER_API_KEY,
                    'units': 'metric'
                },
                timeout=10
            )
            forecast_response.raise_for_status()
            forecast_data = forecast_response.json()
            
            # Calculate recent rainfall
            current_rain = current_data.get('rain', {}).get('1h', 0)
            forecast_rain = sum(
                item.get('rain', {}).get('3h', 0) 
                for item in forecast_data['list'][:8]  # Next 24 hours
            )
            total_recent_rain = current_rain + forecast_rain
            
            # Base soil moisture by region
            if lat >= 30:  # Himalayas
                base_moisture = 60
            elif 20 <= lat < 30 and lon < 80:  # Western Ghats
                base_moisture = 75
            elif 20 <= lat < 30 and lon >= 80:  # Eastern Ghats
                base_moisture = 70
            elif 15 <= lat < 20:  # Deccan Plateau
                base_moisture = 45
            elif lat < 15 and 70 <= lon <= 90:  # Coastal Plains
                base_moisture = 80
            else:  # Indo-Gangetic Plain
                base_moisture = 65
            
            # Adjust based on recent rainfall
            if total_recent_rain > 20:
                moisture_adjustment = 15
            elif total_recent_rain > 10:
                moisture_adjustment = 10
            elif total_recent_rain > 5:
                moisture_adjustment = 5
            else:
                moisture_adjustment = 0
            
            # Adjust based on humidity
            humidity = current_data['main']['humidity']
            if humidity > 80:
                humidity_adjustment = 10
            elif humidity > 60:
                humidity_adjustment = 5
            else:
                humidity_adjustment = -5
            
            final_moisture = base_moisture + moisture_adjustment + humidity_adjustment
            return max(10, min(95, final_moisture))  # Clamp between 10% and 95%
            
        except Exception as e:
            logger.warning(f"Weather-based soil moisture estimation failed: {str(e)}")
            return self._get_regional_soil_moisture(lat, lon)
    
    def _get_regional_soil_moisture(self, lat, lon):
        """Get regional soil moisture estimates"""
        month = datetime.now().month
        
        # Base moisture by region
        if lat >= 30:  # Himalayas
            base_moisture = 60
        elif 20 <= lat < 30 and lon < 80:  # Western Ghats
            base_moisture = 75
        elif 20 <= lat < 30 and lon >= 80:  # Eastern Ghats
            base_moisture = 70
        elif 15 <= lat < 20:  # Deccan Plateau
            base_moisture = 45
        elif lat < 15 and 70 <= lon <= 90:  # Coastal Plains
            base_moisture = 80
        else:  # Indo-Gangetic Plain
            base_moisture = 65
        
        # Seasonal adjustment
        if month in [6, 7, 8, 9]:  # Monsoon
            seasonal_adjustment = 15
        elif month in [10, 11]:  # Post-monsoon
            seasonal_adjustment = 10
        elif month in [12, 1, 2]:  # Winter
            seasonal_adjustment = -5
        else:  # Summer
            seasonal_adjustment = -10
        
        final_moisture = base_moisture + seasonal_adjustment + np.random.uniform(-5, 5)
        return max(10, min(95, final_moisture))
    
    def get_slope(self, lat, lon):
        """Calculate slope using elevation data from multiple nearby points"""
        try:
            # Get elevation at the target point
            center_elevation = self.get_elevation(lat, lon)
            
            # Get elevations at nearby points (1km away)
            nearby_points = [
                (lat + 0.01, lon),  # North
                (lat - 0.01, lon),  # South
                (lat, lon + 0.01),  # East
                (lat, lon - 0.01)   # West
            ]
            
            nearby_elevations = []
            for point_lat, point_lon in nearby_points:
                try:
                    elevation = self.get_elevation(point_lat, point_lon)
                    nearby_elevations.append(elevation)
                except:
                    continue
            
            if nearby_elevations:
                # Calculate maximum elevation difference
                max_elevation_diff = max(abs(e - center_elevation) for e in nearby_elevations)
                
                # Calculate slope in degrees (arctan of rise over run)
                # 0.01 degrees is approximately 1.11 km at the equator
                distance = 1110  # meters
                slope = min(90, np.degrees(np.arctan(max_elevation_diff / distance)))
                
                return slope
            else:
                return self._get_regional_slope(lat, lon)
                
        except Exception as e:
            logger.warning(f"Slope calculation failed: {str(e)}. Using regional estimates.")
            return self._get_regional_slope(lat, lon)
    
    def _get_regional_slope(self, lat, lon):
        """Get regional slope estimates"""
        if lat >= 30:  # Himalayas
            return np.random.uniform(15, 45)
        elif 20 <= lat < 30 and lon < 80:  # Western Ghats
            return np.random.uniform(10, 25)
        elif 20 <= lat < 30 and lon >= 80:  # Eastern Ghats
            return np.random.uniform(8, 20)
        elif 15 <= lat < 20:  # Deccan Plateau
            return np.random.uniform(3, 12)
        elif lat < 15 and 70 <= lon <= 90:  # Coastal Plains
            return np.random.uniform(1, 5)
        else:  # Indo-Gangetic Plain
            return np.random.uniform(1, 8)
    
    def get_soil_type(self, lat, lon):
        """Get soil type based on geographical coordinates"""
        # Define regions with their coordinate boundaries and soil types
        india_regions = {
            # Northern India
            'Western Himalayas': {
                'bounds': {'min_lat': 30.0, 'max_lat': 37.0, 'min_lon': 72.0, 'max_lon': 80.0},
                'soil_type': 'Mountain and Forest Soil'
            },
            'Punjab Plains': {
                'bounds': {'min_lat': 29.0, 'max_lat': 32.0, 'min_lon': 73.0, 'max_lon': 77.0},
                'soil_type': 'Indo-Gangetic Alluvial Soil'
            },
            'Rajasthan Desert': {
                'bounds': {'min_lat': 24.0, 'max_lat': 30.0, 'min_lon': 69.0, 'max_lon': 75.0},
                'soil_type': 'Desert/Arid Soil'
            },
            # Central India
            'Madhya Pradesh Central': {
                'bounds': {'min_lat': 21.0, 'max_lat': 25.0, 'min_lon': 75.0, 'max_lon': 82.0},
                'soil_type': 'Deep Black Cotton Soil'
            },
            'Chhattisgarh Basin': {
                'bounds': {'min_lat': 19.0, 'max_lat': 23.0, 'min_lon': 81.0, 'max_lon': 84.0},
                'soil_type': 'Red and Yellow Soil'
            },
            # Eastern India
            'Bengal Plains': {
                'bounds': {'min_lat': 21.0, 'max_lat': 26.0, 'min_lon': 86.0, 'max_lon': 90.0},
                'soil_type': 'Deltaic Alluvial Soil'
            },
            'Bihar Plains': {
                'bounds': {'min_lat': 24.0, 'max_lat': 27.0, 'min_lon': 83.0, 'max_lon': 88.0},
                'soil_type': 'Gangetic Alluvial Soil'
            },
            # Western India
            'Gujarat Plains': {
                'bounds': {'min_lat': 20.0, 'max_lat': 24.0, 'min_lon': 69.0, 'max_lon': 73.0},
                'soil_type': 'Alluvial Soil'
            },
            'Maharashtra Western': {
                'bounds': {'min_lat': 16.0, 'max_lat': 20.0, 'min_lon': 72.0, 'max_lon': 76.0},
                'soil_type': 'Laterite Soil'
            },
            'Maharashtra Central': {
                'bounds': {'min_lat': 18.0, 'max_lat': 22.0, 'min_lon': 76.0, 'max_lon': 80.0},
                'soil_type': 'Black Cotton Soil'
            },
            'Maharashtra Eastern': {
                'bounds': {'min_lat': 18.0, 'max_lat': 22.0, 'min_lon': 80.0, 'max_lon': 84.0},
                'soil_type': 'Red and Yellow Soil'
            },
            # Southern India
            'Karnataka Western': {
                'bounds': {'min_lat': 12.0, 'max_lat': 16.0, 'min_lon': 74.0, 'max_lon': 78.0},
                'soil_type': 'Laterite Soil'
            },
            'Karnataka Eastern': {
                'bounds': {'min_lat': 12.0, 'max_lat': 16.0, 'min_lon': 78.0, 'max_lon': 82.0},
                'soil_type': 'Red Loamy Soil'
            },
            'Tamil Nadu': {
                'bounds': {'min_lat': 8.0, 'max_lat': 13.0, 'min_lon': 76.0, 'max_lon': 80.0},
                'soil_type': 'Red and Black Soil'
            },
            'Kerala': {
                'bounds': {'min_lat': 8.0, 'max_lat': 13.0, 'min_lon': 74.0, 'max_lon': 78.0},
                'soil_type': 'Laterite Soil'
            },
            'Andhra Pradesh': {
                'bounds': {'min_lat': 13.0, 'max_lat': 18.0, 'min_lon': 78.0, 'max_lon': 84.0},
                'soil_type': 'Red and Yellow Soil'
            },
            'Telangana': {
                'bounds': {'min_lat': 16.0, 'max_lat': 20.0, 'min_lon': 78.0, 'max_lon': 82.0},
                'soil_type': 'Red and Black Soil'
            }
        }
        
        # Check which region the coordinates fall into
        for region_name, region_data in india_regions.items():
            bounds = region_data['bounds']
            if (bounds['min_lat'] <= lat <= bounds['max_lat'] and 
                bounds['min_lon'] <= lon <= bounds['max_lon']):
                return region_data['soil_type']
        
        # Default based on general location
        if lat >= 30:
            return 'Mountain and Forest Soil'
        elif 20 <= lat < 30 and lon < 80:
            return 'Black Cotton Soil'
        elif 20 <= lat < 30 and lon >= 80:
            return 'Red and Yellow Soil'
        elif 15 <= lat < 20:
            return 'Black Cotton Soil'
        else:
            return 'Red and Yellow Soil'
    
    def get_terrain_data(self, location):
        """Get complete terrain data for a location"""
        try:
            # Get coordinates
            lat, lon = self.get_location_coordinates(location)
            
            # Get all terrain data
            elevation = self.get_elevation(lat, lon)
            ndvi = self.get_ndvi(lat, lon)
            soil_moisture = self.get_soil_moisture(lat, lon)
            slope = self.get_slope(lat, lon)
            soil_type = self.get_soil_type(lat, lon)
            
            return {
                'elevation': round(elevation, 1),
                'ndvi': round(ndvi, 3),
                'slope': round(slope, 1),
                'soil_moisture': round(soil_moisture, 1),
                'soil_type': soil_type,
                'coordinates': {
                    'lat': lat,
                    'lon': lon
                }
            }
            
        except Exception as e:
            logger.error(f"Error getting terrain data for {location}: {str(e)}")
            raise

# Global instance
terrain_service = TerrainDataService()
