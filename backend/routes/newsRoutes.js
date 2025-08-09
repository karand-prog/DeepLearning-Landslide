const express = require('express');
const router = express.Router();

// GET request to fetch news related to landslides and disaster management
router.get('/', (req, res) => {
  // Logic to fetch news
  res.send('Fetch news related to landslides and disaster management');
});

module.exports = router; 