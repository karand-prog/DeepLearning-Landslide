const express = require('express');
const router = express.Router();

// GET request to fetch all users
router.get('/', (req, res) => {
  // Logic to fetch all users
  res.send('Get all users');
});

// POST request to create a new user
router.post('/', (req, res) => {
  // Logic to create a new user
  res.send('Create a new user');
});

// GET request to fetch a specific user by ID
router.get('/:id', (req, res) => {
  // Logic to fetch a specific user
  res.send(`Get user with ID: ${req.params.id}`);
});

// PUT request to update a user by ID
router.put('/:id', (req, res) => {
  // Logic to update a user
  res.send(`Update user with ID: ${req.params.id}`);
});

// DELETE request to delete a user by ID
router.delete('/:id', (req, res) => {
  // Logic to delete a user
  res.send(`Delete user with ID: ${req.params.id}`);
});

module.exports = router; 