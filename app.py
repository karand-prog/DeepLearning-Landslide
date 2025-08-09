from flask import Flask, render_template, jsonify, request
import requests
from datetime import datetime, timedelta
import os
from functools import lru_cache
from werkzeug.exceptions import HTTPException
import logging
import json
from difflib import get_close_matches
import numpy as np
import tensorflow as tf
import base64
from PIL import Image
import io
from flask_cors import CORS
from geopy.geocoders import Nominatim
from terrain_data_service import terrain_service
from model_service import model_service

app = Flask(__name__)
CORS(app)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# API Keys
WEATHER_API_KEY = os.environ.get('WEATHER_API_KEY', '8d148cc8420042a0ab484340250606')
OPENWEATHER_API_KEY = os.environ.get('OPENWEATHER_API_KEY', '')  # Add OpenWeatherMap API key
NEWS_API_KEY = '23c1da82cd194f478272b546307c7f1c'

# Load the QA data
try:
    with open('static/data/landslide_qa.json', 'r') as f:
        qa_data = json.load(f)
    logger.info("Successfully loaded QA data")
except Exception as e:
    logger.error(f"Error loading QA data: {str(e)}")
    qa_data = {"qa_pairs": [], "default_response": "I apologize, but I'm having trouble accessing my knowledge base."}


def find_best_match(user_question, qa_pairs):
    # Convert user question to lowercase for better matching
    user_question = user_question.lower().strip()

    # Create a list of all questions
    all_questions = []
    for qa in qa_pairs:
        all_questions.extend([(q, qa['answer']) for q in qa['questions']])

    # Find the closest matching question
    questions = [q[0] for q in all_questions]
    matches = get_close_matches(user_question, questions, n=1, cutoff=0.6)

    if matches:
        # Find the answer for the matched question
        for q, a in all_questions:
            if q == matches[0]:
                return a

    return qa_data['default_response']


# Weather API configuration
WEATHER_API_BASE_URL = 'https://api.weatherapi.com/v1'
CACHE_DURATION = 300  # Cache duration in seconds (5 minutes)

# Configure logging
logging.basicConfig(level=logging.INFO)

def get_real_weather_data(lat, lon, location_name):
    """Fetch real weather data from OpenWeatherMap API"""
    try:
        if not OPENWEATHER_API_KEY:
            logger.warning("OpenWeatherMap API key not configured")
            return None
            
        # Get current weather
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
        
        # Get 7-day forecast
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
        
        # Process forecast data to get daily forecasts
        daily_forecasts = {}
        for item in forecast_data['list']:
            date = datetime.fromtimestamp(item['dt']).strftime('%Y-%m-%d')
            if date not in daily_forecasts:
                daily_forecasts[date] = {
                    'date': date,
                    'day': {
                        'avgtemp_c': item['main']['temp'],
                        'maxtemp_c': item['main']['temp_max'],
                        'mintemp_c': item['main']['temp_min'],
                        'totalprecip_mm': item.get('rain', {}).get('3h', 0),
                        'avghumidity': item['main']['humidity'],
                        'condition': {
                            'text': item['weather'][0]['description'],
                            'icon': f"https://openweathermap.org/img/wn/{item['weather'][0]['icon']}@2x.png"
                        }
                    }
                }
        
        # Calculate 7-day rainfall
        rainfall_7d = sum(day['day']['totalprecip_mm'] for day in daily_forecasts.values())
        
        # Format response to match WeatherAPI.com structure
        weather_data = {
            'location': {
                'name': location_name,
                'region': current_data['sys']['country'],
                'country': current_data['sys']['country'],
                'lat': lat,
                'lon': lon,
                'localtime': datetime.now().strftime('%Y-%m-%d %H:%M')
            },
            'current': {
                'temp_c': current_data['main']['temp'],
                'feelslike_c': current_data['main']['feels_like'],
                'condition': {
                    'text': current_data['weather'][0]['description'],
                    'icon': f"https://openweathermap.org/img/wn/{current_data['weather'][0]['icon']}@2x.png"
                },
                'precip_mm': current_data.get('rain', {}).get('1h', 0),
                'humidity': current_data['main']['humidity'],
                'wind_kph': current_data['wind']['speed'] * 3.6,  # Convert m/s to km/h
                'uv': 5,  # Default UV index
                'last_updated': datetime.now().isoformat()
            },
            'forecast': {
                'forecastday': list(daily_forecasts.values())[:7]  # Limit to 7 days
            }
        }
        
        logger.info(f"Successfully fetched real weather data for {location_name}")
        return weather_data
        
    except Exception as e:
        logger.warning(f"Failed to fetch real weather data: {str(e)}")
        return None

def get_location_coordinates(location, city_name):
    """Get coordinates for any location using geocoding or predefined data"""
    try:
        # First try to use geopy for geocoding
        from geopy.geocoders import Nominatim
        geolocator = Nominatim(user_agent="landslide_prediction_app")
        
        # Try with the full location first
        try:
            loc = geolocator.geocode(location + ", India", timeout=10)
            if loc:
                logger.info(f"Geocoded {location} to coordinates: {loc.latitude}, {loc.longitude}")
                return loc.latitude, loc.longitude
        except Exception as e:
            logger.warning(f"Geocoding failed for {location}: {str(e)}")
        
        # If that fails, try with just the city name
        try:
            loc = geolocator.geocode(city_name + ", India", timeout=10)
            if loc:
                logger.info(f"Geocoded {city_name} to coordinates: {loc.latitude}, {loc.longitude}")
                return loc.latitude, loc.longitude
        except Exception as e:
            logger.warning(f"Geocoding failed for {city_name}: {str(e)}")
            
    except Exception as e:
        logger.warning(f"Geocoding service unavailable: {str(e)}")
    
    # Fallback to predefined coordinates for major cities
    city_coords = {
        "mumbai": (19.0760, 72.8777),
        "delhi": (28.6139, 77.2090),
        "bangalore": (12.9716, 77.5946),
        "chennai": (13.0827, 80.2707),
        "kolkata": (22.5726, 88.3639),
        "hyderabad": (17.3850, 78.4867),
        "pune": (18.5204, 73.8567),
        "ahmedabad": (23.0225, 72.5714),
        "jaipur": (26.9124, 75.7873),
        "lucknow": (26.8467, 80.9462),
        "guwahati": (26.1445, 91.7362),
        "thiruvananthapuram": (8.5241, 76.9366),
        "bhopal": (23.2599, 77.4126),
        "dehradun": (30.3165, 78.0322),
        "shillong": (25.5788, 91.8933),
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
        "vidarbha": (21.1458, 79.0882),  # Nagpur region
        "marathwada": (19.8762, 75.3433),  # Aurangabad region
        "konkan": (19.2183, 72.9781),  # Thane region
        "western maharashtra": (18.5204, 73.8567),  # Pune region
        "khandesh": (21.0077, 75.5626),  # Jalgaon region
    }
    
    # Check for exact matches first
    for city, coords in city_coords.items():
        if city_name.lower() == city:
            logger.info(f"Using predefined coordinates for {city_name}: {coords}")
            return coords
    
    # Check for partial matches
    for city, coords in city_coords.items():
        if city in city_name.lower() or city_name.lower() in city:
            logger.info(f"Using predefined coordinates for {city_name} (partial match with {city}): {coords}")
            return coords
    
    # If no match found, return default India coordinates
    logger.warning(f"No coordinates found for location: {location}, using default India coordinates")
    return (20.5937, 78.9629)  # Default India coordinates


# Cache for weather data
@lru_cache(maxsize=100)
def get_cached_weather(location, timestamp):
    """Cache weather data for each location with a timestamp to ensure freshness"""
    try:
        # First try the real WeatherAPI.com
        response = requests.get(
            f'{WEATHER_API_BASE_URL}/forecast.json',
            params={
                'key': WEATHER_API_KEY,
                'q': location,
                'days': 7,  # Increased to 7 days for better forecast
                'aqi': 'yes'  # Include air quality data
            },
            timeout=10  # Add timeout
        )
        response.raise_for_status()  # Raise exception for bad status codes
        data = response.json()
        
        # Validate that we got proper data
        if 'location' in data and 'current' in data and 'forecast' in data:
            logger.info(f"Successfully fetched weather data for {location} from WeatherAPI.com")
            return data
        else:
            raise Exception("Invalid data structure received from WeatherAPI.com")
            
    except requests.exceptions.RequestException as e:
        logger.warning(f"WeatherAPI.com error: {str(e)}. Trying OpenWeatherMap...")
        
        # Try OpenWeatherMap as backup
        try:
            # Get coordinates for the location
            location_parts = location.split(',')
            city_name = location_parts[0].strip()
            lat, lon = get_location_coordinates(location, city_name)
            
            # Try to get real weather data from OpenWeatherMap
            real_data = get_real_weather_data(lat, lon, city_name)
            if real_data:
                logger.info(f"Successfully fetched weather data for {location} from OpenWeatherMap")
                return real_data
            else:
                raise Exception("OpenWeatherMap data fetch failed")
                
        except Exception as owm_error:
            logger.warning(f"OpenWeatherMap error: {str(owm_error)}. Using fallback data.")
            return get_fallback_weather_data(location)
            
    except Exception as e:
        logger.warning(f"Unexpected error with WeatherAPI.com: {str(e)}. Using fallback data.")
        return get_fallback_weather_data(location)

def get_fallback_weather_data(location):
    """Provide realistic fallback weather data when API is unavailable"""
    import random
    from datetime import datetime, timedelta
    
    # Parse location to get city and state
    location_parts = location.split(',')
    city_name = location_parts[0].strip()
    state_name = location_parts[1].strip() if len(location_parts) > 1 else "India"
    
    # Try to get coordinates using geocoding
    lat, lon = get_location_coordinates(location, city_name)
    
    # Generate realistic weather data based on location and season
    current_month = datetime.now().month
    
    # Seasonal adjustments based on latitude (north/south India)
    if lat > 25:  # North India
        if current_month in [12, 1, 2]:  # Winter
            base_temp = random.uniform(10, 20)
            base_rainfall = random.uniform(0, 3)
        elif current_month in [3, 4, 5]:  # Spring/Summer
            base_temp = random.uniform(25, 40)
            base_rainfall = random.uniform(0, 5)
        elif current_month in [6, 7, 8, 9]:  # Monsoon
            base_temp = random.uniform(25, 35)
            base_rainfall = random.uniform(15, 60)
        else:  # Autumn
            base_temp = random.uniform(20, 30)
            base_rainfall = random.uniform(0, 10)
    else:  # South India
        if current_month in [12, 1, 2]:  # Winter
            base_temp = random.uniform(20, 30)
            base_rainfall = random.uniform(0, 10)
        elif current_month in [3, 4, 5]:  # Spring/Summer
            base_temp = random.uniform(25, 35)
            base_rainfall = random.uniform(0, 15)
        elif current_month in [6, 7, 8, 9]:  # Monsoon
            base_temp = random.uniform(25, 30)
            base_rainfall = random.uniform(20, 80)
        else:  # Autumn
            base_temp = random.uniform(20, 30)
            base_rainfall = random.uniform(5, 25)
    
    # Generate 7-day forecast
    forecast_days = []
    for i in range(7):
        date = datetime.now() + timedelta(days=i)
        temp = base_temp + random.uniform(-5, 5)
        rainfall = max(0, base_rainfall + random.uniform(-5, 10))
        
        forecast_days.append({
            "date": date.strftime("%Y-%m-%d"),
            "day": {
                "avgtemp_c": round(temp, 1),
                "maxtemp_c": round(temp + 5, 1),
                "mintemp_c": round(temp - 5, 1),
                "totalprecip_mm": round(rainfall, 1),
                "avghumidity": random.randint(60, 85),
                "condition": {
                    "text": "Partly cloudy" if rainfall < 5 else "Light rain" if rainfall < 15 else "Heavy rain",
                    "icon": "//cdn.weatherapi.com/weather/64x64/day/116.png"
                }
            }
        })
    
    return {
        "location": {
            "name": city_name,
            "region": state_name,
            "country": "India",
            "lat": lat,
            "lon": lon,
            "localtime": datetime.now().strftime("%Y-%m-%d %H:%M")
        },
        "current": {
            "temp_c": round(base_temp, 1),
            "feelslike_c": round(base_temp + random.uniform(-2, 2), 1),
            "condition": {
                "text": "Partly cloudy",
                "icon": "//cdn.weatherapi.com/weather/64x64/day/116.png"
            },
            "precip_mm": round(base_rainfall, 1),
            "humidity": random.randint(60, 85),
            "wind_kph": random.uniform(5, 15),
            "uv": round(random.uniform(1, 10), 1),
            "last_updated": datetime.now().isoformat()
        },
        "forecast": {
            "forecastday": forecast_days
        }
    }


# Cache for news data
@lru_cache(maxsize=1)
def get_cached_news(timestamp):
    """Cache news data with a timestamp to ensure freshness"""
    try:
        # First try recent news (last 7 days)
        week_ago = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')

        response = requests.get(
            'https://newsapi.org/v2/everything',
            params={
                'apiKey': NEWS_API_KEY,
                'q': '(landslide OR landslides) AND (disaster OR warning OR prevention OR monitoring) OR (disaster OR warning OR prevention OR monitoring) OR (rain OR flood OR rain OR flood)',
                'language': 'en',
                'from': week_ago,
                'sortBy': 'publishedAt',
                'pageSize': 6
            },
            timeout=10
        )
        response.raise_for_status()
        data = response.json()

        # If no recent news, try with a broader date range and more specific search
        if not data.get('articles') or len(data['articles']) < 2:
            three_months_ago = (datetime.now() - timedelta(days=90)).strftime('%Y-%m-%d')

            response = requests.get(
                'https://newsapi.org/v2/everything',
                params={
                    'apiKey': NEWS_API_KEY,
                    'q': ('(landslide OR landslides OR mudslide OR "land slip" OR "ground movement") AND '
                          '(India OR Maharashtra OR Kerala OR Uttarakhand OR Himachal OR Sikkim) AND '
                          '(disaster OR casualties OR damage OR rescue OR warning OR alert)'),
                    'language': 'en',
                    'from': three_months_ago,
                    'sortBy': 'relevancy',  # Change to relevancy for better historical results
                    'pageSize': 6
                },
                timeout=10
            )
            response.raise_for_status()
            data = response.json()

            # If still no news, try with an even broader search
            if not data.get('articles') or len(data['articles']) < 2:
                response = requests.get(
                    'https://newsapi.org/v2/everything',
                    params={
                        'apiKey': NEWS_API_KEY,
                        'q': ('(landslide OR landslides) AND India AND '
                              '(disaster OR warning OR prevention OR monitoring)'),
                        'language': 'en',
                        'sortBy': 'relevancy',
                        'pageSize': 6
                    },
                    timeout=10
                )
                response.raise_for_status()
                data = response.json()

        # Add source for time context
        if data.get('articles'):
            for article in data['articles']:
                # Add a flag to indicate if this is recent or historical news
                article['is_recent'] = (
                        datetime.strptime(article['publishedAt'], '%Y-%m-%dT%H:%M:%SZ') >
                        datetime.now() - timedelta(days=7)
                )

        return data
    except requests.exceptions.RequestException as e:
        raise Exception(f"News API error: {str(e)}")


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/api/weather')
def get_weather():
    try:
        location = request.args.get('location', 'Purna,Maharashtra')
        # Create timestamp rounded to CACHE_DURATION
        timestamp = int(datetime.now().timestamp() / CACHE_DURATION) * CACHE_DURATION

        # Get weather data from cache or API
        weather_data = get_cached_weather(location, timestamp)

        # Add metadata
        weather_data['metadata'] = {
            'cached': True,
            'timestamp': datetime.now().isoformat(),
            'cache_expires_in': CACHE_DURATION - (int(datetime.now().timestamp()) % CACHE_DURATION)
        }

        return jsonify(weather_data)
    except Exception as e:
        return jsonify({
            'error': {
                'message': str(e),
                'type': type(e).__name__
            }
        }), 500


@app.route('/api/weather/bulk')
def get_bulk_weather():
    """Endpoint for fetching weather data for multiple locations"""
    try:
        locations = request.args.getlist('locations[]')
        if not locations:
            return jsonify({'error': 'No locations provided'}), 400

        timestamp = int(datetime.now().timestamp() / CACHE_DURATION) * CACHE_DURATION
        results = {}

        for location in locations:
            try:
                results[location] = get_cached_weather(location, timestamp)
            except Exception as e:
                results[location] = {'error': str(e)}

        return jsonify({
            'data': results,
            'metadata': {
                'timestamp': datetime.now().isoformat(),
                'locations_processed': len(locations)
            }
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/news')
def get_news():
    try:
        timestamp = int(datetime.now().timestamp() / CACHE_DURATION) * CACHE_DURATION
        news_data = get_cached_news(timestamp)

        # Add metadata
        news_data['metadata'] = {
            'cached': True,
            'timestamp': datetime.now().isoformat(),
            'cache_expires_in': CACHE_DURATION - (int(datetime.now().timestamp()) % CACHE_DURATION),
            'has_recent_news': any(article.get('is_recent', False) for article in news_data.get('articles', []))
        }

        return jsonify(news_data)
    except Exception as e:
        return jsonify({
            'error': {
                'message': str(e),
                'type': type(e).__name__
            }
        }), 500


@app.route('/weather')
def weather():
    return render_template('weather.html')


@app.route('/predict')
def predict_page():
    return render_template('predict.html')


@app.route('/more-info')
def more_info():
    return render_template('more_info.html')


@app.route('/contact')
def contact():
    return render_template('contact.html')


@app.route('/chatbot')
def chatbot():
    return render_template('chatbot.html')


@app.route('/documentation')
def documentation():
    return render_template('resources/documentation.html')


@app.route('/research-papers')
def research_papers():
    return render_template('resources/research_papers.html')


@app.route('/data-analysis')
def data_analysis():
    return render_template('resources/data_analysis.html')


@app.route('/open-data')
def open_data():
    return render_template('resources/open_data.html')


@app.route('/api/chat', methods=['POST'])
def chat():
    try:
        data = request.json
        user_message = data.get('message')

        if not user_message:
            return jsonify({'error': 'No message provided'}), 400

        # Find the best matching response from our knowledge base
        response = find_best_match(user_message, qa_data['qa_pairs'])

        return jsonify({
            'response': response,
            'success': True
        })

    except Exception as e:
        app.logger.error(f'Chat error: {str(e)}')
        return jsonify({
            'error': str(e),
            'success': False
        }), 500


@app.route('/api/predict', methods=['POST'])
def predict_landslide():
    try:
        data = request.get_json()
        
        # Extract and validate input values
        rainfall_7d = float(data.get('rainfall_7d', 0))
        soil_moisture = float(data.get('soil_moisture', 0))
        slope = float(data.get('slope', 0))
        ndvi = float(data.get('ndvi', 0))
        elevation = float(data.get('elevation', 0))
        
        # Get satellite image if provided
        satellite_image = data.get('satellite_image')
        if satellite_image:
            # Convert base64 to image
            try:
                image_data = base64.b64decode(satellite_image.split(',')[1])
                image = Image.open(io.BytesIO(image_data))
                # Resize to expected dimensions
                image = image.resize((256, 256))
                # Convert to numpy array and normalize
                image_array = np.array(image) / 255.0
                # Add batch dimension
                image_array = np.expand_dims(image_array, axis=0)
            except Exception as e:
                app.logger.error(f"Error processing satellite image: {str(e)}")
                image_array = None
        else:
            image_array = None
        
        # Get prediction from model service
        probability = model_service.predict(
            rainfall_7d, soil_moisture, slope, ndvi, elevation, image_array
        )

        # Determine risk level based solely on model probability
        if probability > 0.7:
            risk_level = "High"
            recommendations = [
                "Evacuate immediately if conditions worsen",
                "Monitor local weather updates continuously",
                "Contact local authorities for assistance"
            ]
        elif probability > 0.4:
            risk_level = "Medium"
            recommendations = [
                "Stay alert and monitor conditions",
                "Prepare an emergency kit",
                "Keep communication channels open"
            ]
        else:
            risk_level = "Low"
            recommendations = [
                "Continue monitoring weather conditions",
                "No immediate action required"
            ]

        # Generate risk factors based on input values
        risk_factors = []
        
        # Add rainfall information
        if rainfall_7d > 0:
            risk_factors.append(f"Recent rainfall: {rainfall_7d:.2f} mm")
        
        # Add soil moisture information
        risk_factors.append(f"Current soil moisture: {soil_moisture:.2f}%")
        
        # Add slope information
        risk_factors.append(f"Slope angle: {slope:.2f}°")
        
        # Add NDVI information
        risk_factors.append(f"Vegetation index (NDVI): {ndvi:.2f}")
        
        # Add elevation information
        risk_factors.append(f"Elevation: {elevation:.2f}m")
        
        return jsonify({
            'success': True,
            'probability': probability * 100,  # Convert to percentage
                'risk_level': risk_level,
                'risk_factors': risk_factors,
            'recommendations': recommendations,
            'debug_info': {
                'model_probability': probability
            }
        })

    except Exception as e:
        app.logger.error(f"Error in prediction: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': f"Error making prediction: {str(e)}"
        }), 500


def get_soil_type(lat, lon):
    """
    Get soil type based on latitude and longitude in India.
    Uses regional mapping based on geographical coordinates.
    """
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
            'bounds': {'min_lat': 20.0, 'max_lat': 24.0, 'min_lon': 68.0, 'max_lon': 74.0},
            'soil_type': 'Medium Black to Coastal Alluvial Soil'
        },

        # Maharashtra Regions (More detailed)
        'Konkan Coast': {
            'bounds': {'min_lat': 15.6, 'max_lat': 20.0, 'min_lon': 72.0, 'max_lon': 73.5},
            'soil_type': 'Coastal Lateritic and Alluvial Soil'
        },
        'Vidarbha East': {
            'bounds': {'min_lat': 19.5, 'max_lat': 21.8, 'min_lon': 78.5, 'max_lon': 80.5},
            'soil_type': 'Medium to Deep Black Soil'
        },
        'Vidarbha West': {
            'bounds': {'min_lat': 19.5, 'max_lat': 21.8, 'min_lon': 76.5, 'max_lon': 78.5},
            'soil_type': 'Shallow to Medium Black Soil'
        },
        'Marathwada North': {
            'bounds': {'min_lat': 19.0, 'max_lat': 20.5, 'min_lon': 75.0, 'max_lon': 77.5},
            'soil_type': 'Deep Black Soil'
        },
        'Marathwada South': {
            'bounds': {'min_lat': 17.5, 'max_lat': 19.0, 'min_lon': 75.0, 'max_lon': 77.5},
            'soil_type': 'Medium Black Soil'
        },

        # Southern India
        'Karnataka Plateau': {
            'bounds': {'min_lat': 12.0, 'max_lat': 17.0, 'min_lon': 74.0, 'max_lon': 78.0},
            'soil_type': 'Red Loamy Soil'
        },
        'Tamil Nadu Plains': {
            'bounds': {'min_lat': 8.0, 'max_lat': 13.0, 'min_lon': 77.0, 'max_lon': 80.0},
            'soil_type': 'Red and Lateritic Soil'
        },
        'Kerala Coast': {
            'bounds': {'min_lat': 8.0, 'max_lat': 13.0, 'min_lon': 74.0, 'max_lon': 77.0},
            'soil_type': 'Coastal Alluvial and Lateritic Soil'
        },

        # North-Eastern India
        'Assam Valley': {
            'bounds': {'min_lat': 24.0, 'max_lat': 28.0, 'min_lon': 89.0, 'max_lon': 96.0},
            'soil_type': 'Alluvial and Forest Soil'
        },
        'Meghalaya Plateau': {
            'bounds': {'min_lat': 25.0, 'max_lat': 26.5, 'min_lon': 89.0, 'max_lon': 93.0},
            'soil_type': 'Lateritic and Red Soil'
        },

        # Specific City Regions
        'Mumbai Metro': {
            'bounds': {'min_lat': 18.8, 'max_lat': 19.3, 'min_lon': 72.8, 'max_lon': 73.0},
            'soil_type': 'Coastal Alluvial and Urban Soil'
        },
        'Delhi NCR': {
            'bounds': {'min_lat': 28.4, 'max_lat': 28.9, 'min_lon': 76.8, 'max_lon': 77.4},
            'soil_type': 'Yamuna Alluvial Soil'
        },
        'Bangalore Region': {
            'bounds': {'min_lat': 12.8, 'max_lat': 13.2, 'min_lon': 77.4, 'max_lon': 77.8},
            'soil_type': 'Red Loamy Soil'
        },
        'Chennai Region': {
            'bounds': {'min_lat': 12.8, 'max_lat': 13.2, 'min_lon': 80.1, 'max_lon': 80.4},
            'soil_type': 'Coastal Alluvial Soil'
        },
        'Kolkata Region': {
            'bounds': {'min_lat': 22.4, 'max_lat': 22.7, 'min_lon': 88.2, 'max_lon': 88.5},
            'soil_type': 'Gangetic Alluvial Soil'
        }
    }

    # Find the region that contains these coordinates
    for region, data in india_regions.items():
        bounds = data['bounds']
        if (bounds['min_lat'] <= lat <= bounds['max_lat'] and 
            bounds['min_lon'] <= lon <= bounds['max_lon']):
            return data['soil_type']

    # If no specific region matches, determine general region based on coordinates
    # North India
    if lat >= 28.0:
        if lon <= 77.0:
            return 'Indo-Gangetic Alluvial Soil'
        else:
            return 'Mountain and Forest Soil'
    # South India
    elif lat <= 15.0:
        if lon <= 77.0:
            return 'Lateritic Soil'
        else:
            return 'Red and Lateritic Soil'
    # Central India
    elif 21.0 <= lat <= 28.0:
        if lon <= 77.0:
            return 'Black Cotton Soil'
        else:
            return 'Red and Yellow Soil'
    # Deccan Region
    else:
        if lon <= 77.0:
            return 'Black Cotton Soil'
        else:
            return 'Red Loamy Soil'

@app.route('/api/terrain', methods=['GET'])
def get_terrain_data():
    try:
        location = request.args.get('location')
        if not location:
            return jsonify({'error': 'Location parameter is required'}), 400

        # Use the new terrain data service
        terrain_data = terrain_service.get_terrain_data(location)
        
        app.logger.info(f"Terrain data fetched for {location}: {terrain_data}")
        
        return jsonify(terrain_data)
        
    except Exception as e:
        app.logger.error(f"Error in terrain data: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404


# Add a general error handler for other errors
@app.errorhandler(Exception)
def handle_error(e):
    if isinstance(e, HTTPException):
        return render_template('404.html',
                               error_code=e.code,
                               error_name=e.name,
                               error_description=e.description
                               ), e.code

    # Log the error for debugging
    app.logger.error(f'An error occurred: {str(e)}')

    return render_template('404.html',
                           error_code=500,
                           error_name='Internal Server Error',
                           error_description='Something went wrong on our end. Please try again later.'
                           ), 500


if __name__ == '__main__':
    # Get port from environment variable for deployment
    port = int(os.environ.get('PORT', 5000))
    # Run on all interfaces for deployment
    app.run(host='0.0.0.0', port=port, debug=False) 