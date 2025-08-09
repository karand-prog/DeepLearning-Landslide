const express = require('express');
const router = express.Router();
const axios = require('axios');

// POST request to make predictions
router.post('/', async (req, res) => {
  try {
    const {
      rainfall_7d,
      soil_moisture,
      slope,
      ndvi,
      elevation,
      soil_type,
      satellite_image
    } = req.body;

    // Validate required fields
    if (!rainfall_7d || !soil_moisture || !slope || !ndvi || !elevation || !soil_type) {
      return res.status(400).json({ error: 'Missing required fields' });
    }

    // Make prediction request to Python API
    const predictionResponse = await axios.post(
      `${process.env.PYTHON_API_URL}/api/predict`,
      {
        rainfall_7d,
        soil_moisture,
        slope,
        ndvi,
        elevation,
        soil_type,
        satellite_image
      }
    );

    // Process the prediction response
    const { probability, risk_level, recommendations } = predictionResponse.data;

    // Prepare the response
    const predictionData = {
      probability,
      risk_level,
      recommendations,
      timestamp: new Date().toISOString(),
      input_data: {
        rainfall_7d,
        soil_moisture,
        slope,
        ndvi,
        elevation,
        soil_type
      }
    };

    res.json(predictionData);
  } catch (error) {
    console.error('Error making prediction:', error);
    res.status(500).json({ error: 'Failed to make prediction' });
  }
});

module.exports = router; 