const express = require('express');
const router = express.Router();
const axios = require('axios');

// GET request to fetch terrain data
router.get('/', async (req, res) => {
  try {
    const { lat, lon } = req.query;
    
    if (!lat || !lon) {
      return res.status(400).json({ error: 'Latitude and longitude are required' });
    }

    // Fallback data in case APIs are not available
    const fallbackData = {
      elevation: 1000,
      ndvi: 0.5,
      soil_moisture: 35,
      slope: 15,
      soil_type: 'Loam'
    };

    try {
      // Try to fetch from Python API
      const elevationResponse = await axios.get(`${process.env.PYTHON_API_URL}/api/elevation`, {
        params: { lat, lon }
      });

      const ndviResponse = await axios.get(`${process.env.PYTHON_API_URL}/api/ndvi`, {
        params: { lat, lon }
      });

      const soilMoistureResponse = await axios.get(`${process.env.PYTHON_API_URL}/api/soil-moisture`, {
        params: { lat, lon }
      });

      const slope = calculateSlope(elevationResponse.data.elevation);

      const terrainData = {
        elevation: elevationResponse.data.elevation,
        ndvi: ndviResponse.data.ndvi,
        soil_moisture: soilMoistureResponse.data.soil_moisture,
        slope: slope,
        soil_type: determineSoilType(lat, lon)
      };

      res.json(terrainData);
    } catch (apiError) {
      console.warn('Terrain APIs not available, using fallback data:', apiError.message);
      res.json(fallbackData);
    }
  } catch (error) {
    console.error('Error in terrain route:', error);
    res.status(500).json({ error: 'Failed to fetch terrain data' });
  }
});

// Helper function to calculate slope
function calculateSlope(elevation) {
  // This is a simplified slope calculation
  // In a real implementation, you would use elevation data from surrounding points
  return Math.min(90, Math.max(0, elevation / 100));
}

// Helper function to determine soil type
function determineSoilType(lat, lon) {
  // This would need to be implemented based on soil data
  // For now, return a default value
  return 'Loam';
}

module.exports = router; 