const express = require('express');
const router = express.Router();
const axios = require('axios');
require('dotenv').config();

// Debug: Check if API key is loaded
console.log('OpenWeatherMap API Key:', process.env.OPENWEATHERMAP_API_KEY ? 'Present' : 'Missing');

// GET request to fetch weather data
router.get('/', async (req, res) => {
  try {
    const { lat, lon, location } = req.query;
    console.log('Request params:', { lat, lon, location });
    
    // If location name is provided, first get coordinates
    let coordinates = { lat, lon };
    if (location && (!lat || !lon)) {
      try {
        console.log('Fetching coordinates for location:', location);
        const geoResponse = await axios.get(
          `https://api.openweathermap.org/geo/1.0/direct?q=${encodeURIComponent(location)}&limit=1&appid=${process.env.OPENWEATHERMAP_API_KEY}`
        );
        
        console.log('Geocoding response:', geoResponse.data);
        
        if (geoResponse.data && geoResponse.data.length > 0) {
          coordinates = {
            lat: geoResponse.data[0].lat,
            lon: geoResponse.data[0].lon
          };
        } else {
          return res.status(404).json({ error: 'Location not found' });
        }
      } catch (error) {
        console.error('Error fetching coordinates:', error.response ? error.response.data : error.message);
        return res.status(500).json({ error: 'Failed to get coordinates for location' });
      }
    }

    if (!coordinates.lat || !coordinates.lon) {
      return res.status(400).json({ error: 'Latitude and longitude are required' });
    }

    // Fallback data in case API is not available
    const fallbackData = {
      current: {
        temperature: 25,
        humidity: 65,
        wind_speed: 10,
        description: 'Partly Cloudy'
      },
      forecast: {
        rainfall_7d: 50,
        daily_forecast: [
          {
            date: new Date().toISOString().split('T')[0],
            min_temp: 22,
            max_temp: 28,
            humidity: 65,
            description: 'Partly Cloudy',
            rainfall: 5
          }
        ]
      }
    };

    try {
      // Try to fetch from OpenWeatherMap API
      const currentWeatherResponse = await axios.get(
        `https://api.openweathermap.org/data/2.5/weather?lat=${coordinates.lat}&lon=${coordinates.lon}&appid=${process.env.OPENWEATHERMAP_API_KEY}&units=metric`
      );

      const forecastResponse = await axios.get(
        `https://api.openweathermap.org/data/2.5/forecast?lat=${coordinates.lat}&lon=${coordinates.lon}&appid=${process.env.OPENWEATHERMAP_API_KEY}&units=metric`
      );

      const rainfall7d = calculateRainfall(forecastResponse.data.list);

      const weatherData = {
        location: {
          name: currentWeatherResponse.data.name,
          country: currentWeatherResponse.data.sys.country,
          lat: coordinates.lat,
          lon: coordinates.lon
        },
        current: {
          temperature: currentWeatherResponse.data.main.temp,
          humidity: currentWeatherResponse.data.main.humidity,
          wind_speed: currentWeatherResponse.data.wind.speed,
          description: currentWeatherResponse.data.weather[0].description,
          condition: {
            text: currentWeatherResponse.data.weather[0].main,
            icon: `https://openweathermap.org/img/wn/${currentWeatherResponse.data.weather[0].icon}@2x.png`
          },
          precip_mm: currentWeatherResponse.data.rain ? currentWeatherResponse.data.rain['1h'] || 0 : 0,
          last_updated: new Date().toISOString()
        },
        forecast: {
          rainfall_7d: rainfall7d,
          forecastday: processForecastData(forecastResponse.data.list)
        }
      };

      res.json(weatherData);
    } catch (apiError) {
      console.warn('Weather API not available, using fallback data:', apiError.message);
      res.json(fallbackData);
    }
  } catch (error) {
    console.error('Error in weather route:', error);
    res.status(500).json({ error: 'Failed to fetch weather data' });
  }
});

// Helper function to calculate 7-day rainfall
function calculateRainfall(forecastList) {
  let totalRainfall = 0;
  forecastList.forEach(item => {
    if (item.rain && item.rain['3h']) {
      totalRainfall += item.rain['3h'];
    }
  });
  return totalRainfall;
}

// Helper function to process forecast data
function processForecastData(forecastList) {
  const dailyForecast = {};
  
  forecastList.forEach(item => {
    const date = new Date(item.dt * 1000).toISOString().split('T')[0];
    if (!dailyForecast[date]) {
      dailyForecast[date] = {
        date: date,
        day: {
          avgtemp_c: item.main.temp,
          maxtemp_c: item.main.temp_max,
          mintemp_c: item.main.temp_min,
          avghumidity: item.main.humidity,
          condition: {
            text: item.weather[0].description,
            icon: `https://openweathermap.org/img/wn/${item.weather[0].icon}@2x.png`
          },
          totalprecip_mm: item.rain ? item.rain['3h'] || 0 : 0
        }
      };
    }
  });

  return Object.values(dailyForecast);
}

module.exports = router; 