const express = require('express');
const cors = require('cors');
const dotenv = require('dotenv');
const mongoose = require('mongoose');

// Load environment variables
dotenv.config();

// Import routes
const userRoutes = require('./routes/userRoutes');
const newsRoutes = require('./routes/newsRoutes');
const notificationRoutes = require('./routes/notificationRoutes');
const feedbackRoutes = require('./routes/feedbackRoutes');
const analyticsRoutes = require('./routes/analyticsRoutes');
const emergencyRoutes = require('./routes/emergencyRoutes');
const educationRoutes = require('./routes/educationRoutes');
const communityRoutes = require('./routes/communityRoutes');
const weatherRoutes = require('./routes/weatherRoutes');
const terrainRoutes = require('./routes/terrainRoutes');
const predictionRoutes = require('./routes/predictionRoutes');

// Initialize Express app
const app = express();

// Middleware
app.use(cors());
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

// Connect to MongoDB if URI is available
if (process.env.MONGODB_URI) {
  mongoose.connect(process.env.MONGODB_URI, {
    useNewUrlParser: true,
    useUnifiedTopology: true
  })
  .then(() => console.log('Connected to MongoDB'))
  .catch(err => console.warn('MongoDB connection warning:', err.message));
} else {
  console.warn('MongoDB URI not found. Some features may be limited.');
}

// Root route with API documentation
app.get('/', (req, res) => {
  res.json({
    message: 'Landslide Risk Assessment API',
    version: '1.0.0',
    endpoints: {
      weather: {
        url: '/api/weather',
        method: 'GET',
        params: [
          {
            name: 'lat',
            type: 'number',
            description: 'Latitude (required if location not provided)'
          },
          {
            name: 'lon',
            type: 'number',
            description: 'Longitude (required if location not provided)'
          },
          {
            name: 'location',
            type: 'string',
            description: 'City name or location (required if lat/lon not provided)'
          }
        ],
        description: 'Get weather data for a location. Can use either coordinates (lat/lon) or location name.',
        response: {
          location: {
            name: 'string',
            country: 'string',
            lat: 'number',
            lon: 'number'
          },
          current: {
            temperature: 'number',
            humidity: 'number',
            wind_speed: 'number',
            description: 'string',
            condition: {
              text: 'string',
              icon: 'string'
            },
            precip_mm: 'number',
            last_updated: 'string'
          },
          forecast: {
            rainfall_7d: 'number',
            forecastday: 'array'
          }
        }
      },
      terrain: {
        url: '/api/terrain',
        method: 'GET',
        params: [
          {
            name: 'lat',
            type: 'number',
            description: 'Latitude'
          },
          {
            name: 'lon',
            type: 'number',
            description: 'Longitude'
          }
        ],
        description: 'Get terrain data for a location'
      },
      predict: {
        url: '/api/predict',
        method: 'POST',
        body: {
          rainfall_7d: 'number',
          soil_moisture: 'number',
          slope: 'number',
          ndvi: 'number',
          elevation: 'number',
          soil_type: 'string'
        },
        description: 'Make landslide risk prediction'
      },
      users: {
        url: '/api/users',
        methods: ['GET', 'POST', 'PUT', 'DELETE'],
        description: 'User management endpoints'
      },
      news: {
        url: '/api/news',
        method: 'GET',
        description: 'Get news related to landslides'
      }
    }
  });
});

// Routes
app.use('/api/users', userRoutes);
app.use('/api/news', newsRoutes);
app.use('/api/notifications', notificationRoutes);
app.use('/api/feedback', feedbackRoutes);
app.use('/api/analytics', analyticsRoutes);
app.use('/api/emergency', emergencyRoutes);
app.use('/api/education', educationRoutes);
app.use('/api/community', communityRoutes);
app.use('/api/weather', weatherRoutes);
app.use('/api/terrain', terrainRoutes);
app.use('/api/predict', predictionRoutes);

// Error handling middleware
app.use((err, req, res, next) => {
  console.error(err.stack);
  res.status(500).json({ error: 'Something went wrong!' });
});

// Start server
const PORT = process.env.PORT || 3000;
app.listen(PORT, () => {
  console.log(`Server is running on port ${PORT}`);
});

module.exports = app; 