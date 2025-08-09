import tensorflow as tf
import numpy as np
import os
import logging

logger = logging.getLogger(__name__)

class LandslideModelService:
    def __init__(self, model_path='model/landslide_model.h5'):
        self.model_path = model_path
        self.model = None
        self.load_model()

    def load_model(self):
        """Load the trained model with custom objects."""
        try:
            logger.info(f"Loading model from: {os.path.abspath(self.model_path)}")
            
            # Check if model file exists
            if not os.path.exists(self.model_path):
                logger.error(f"Model file not found: {self.model_path}")
                self.model = None
                return
            
            # Define custom objects for model loading with batch_shape handling
            def custom_input_layer(*args, **kwargs):
                # Remove batch_shape if present and replace with batch_input_shape
                if 'batch_shape' in kwargs:
                    batch_shape = kwargs.pop('batch_shape')
                    if batch_shape and len(batch_shape) > 1:
                        kwargs['batch_input_shape'] = batch_shape
                return tf.keras.layers.InputLayer(*args, **kwargs)
            
            custom_objects = {
                'InputLayer': custom_input_layer,
                'Dense': tf.keras.layers.Dense,
                'LSTM': tf.keras.layers.LSTM,
                'Dropout': tf.keras.layers.Dropout,
                'Sequential': tf.keras.Sequential,
                'Model': tf.keras.Model,
                'Functional': tf.keras.Model,
                'keras': tf.keras,
                'Conv2D': tf.keras.layers.Conv2D,
                'MaxPooling2D': tf.keras.layers.MaxPooling2D,
                'Flatten': tf.keras.layers.Flatten,
                'Conv2DTranspose': tf.keras.layers.Conv2DTranspose,
                'Concatenate': tf.keras.layers.Concatenate
            }
            
            # Try different loading approaches
            try:
                # First attempt: Load with custom objects
                self.model = tf.keras.models.load_model(
                    self.model_path,
                    custom_objects=custom_objects,
                    compile=False
                )
            except Exception as e1:
                logger.warning(f"First loading attempt failed: {str(e1)}")
                try:
                    # Second attempt: Load without custom objects
                    self.model = tf.keras.models.load_model(
                        self.model_path,
                        compile=False
                    )
                except Exception as e2:
                    logger.warning(f"Second loading attempt failed: {str(e2)}")
                    # Third attempt: Load with safe mode
                    with tf.keras.utils.custom_object_scope(custom_objects):
                        self.model = tf.keras.models.load_model(
                            self.model_path,
                            compile=False
                        )
            
            if self.model is not None:
                logger.info("Model loaded successfully")
                try:
                    logger.info(f"Model summary:\n{self.model.summary()}")
                except Exception as e:
                    logger.warning(f"Could not display model summary: {str(e)}")
            else:
                raise Exception("Model loading failed")
            
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            self.model = None
            # Don't raise exception - allow app to continue without model
            logger.warning("Continuing without model - predictions will use fallback logic")

    def preprocess_inputs(self, rainfall_7d, soil_moisture, slope, ndvi, elevation, satellite_image=None):
        """Preprocess input features and satellite image."""
        # Normalize input values based on their typical ranges
        rainfall_norm = np.clip((rainfall_7d - 100) / (370 - 100), 0, 1)  # Range: 100-370 mm
        soil_moisture_norm = np.clip((soil_moisture - 45) / (95 - 45), 0, 1)  # Range: 45-95%
        slope_norm = np.clip((slope - 45) / (80 - 45), 0, 1)  # Range: 45-80 degrees
        ndvi_norm = np.clip((ndvi - 0.5) / (2.0 - 0.5), 0, 1)  # Range: 0.5-2.0
        elevation_norm = np.clip((elevation - 280) / (690 - 280), 0, 1)  # Range: 280-690 meters
        
        # Create normalized input array
        input_features = np.array([
            [rainfall_norm, soil_moisture_norm, slope_norm, ndvi_norm, elevation_norm]
        ], dtype=np.float32)
        
        # Process satellite image if provided
        if satellite_image is not None:
            image_array = satellite_image
        else:
            # Create synthetic image based on input features
            base_image = np.random.normal(0.5, 0.1, (1, 256, 256, 3)).astype(np.float32)
            x, y = np.meshgrid(np.linspace(0, 1, 256), np.linspace(0, 1, 256))
            
            # Add patterns based on input features
            slope_pattern = slope * np.sin(10 * (x + y))
            rain_pattern = rainfall_7d * np.cos(8 * (x - y))
            
            # Apply patterns to image channels
            base_image[0, :, :, 0] += slope_pattern
            base_image[0, :, :, 1] += rain_pattern
            base_image[0, :, :, 2] += (ndvi * np.ones((256, 256)))
            
            # Normalize to [0, 1] range
            image_array = np.clip(base_image, 0, 1)
        
        return image_array, input_features

    def predict(self, rainfall_7d, soil_moisture, slope, ndvi, elevation, satellite_image=None):
        """Make prediction using the loaded model or fallback logic."""
        
        if self.model is None:
            logger.warning("Model not loaded, using fallback prediction logic")
            return self._fallback_prediction(rainfall_7d, soil_moisture, slope, ndvi, elevation)
        
        try:
            # Preprocess inputs
            image_array, input_features = self.preprocess_inputs(
                rainfall_7d, soil_moisture, slope, ndvi, elevation, satellite_image
            )
            
            # Make prediction
            prediction_output = self.model.predict([image_array, input_features], verbose=0)
            
            # Extract probability
            if isinstance(prediction_output, list):
                probability = float(prediction_output[1].ravel()[0])
            else:
                probability = float(prediction_output.ravel()[0])
            
            return probability
            
        except Exception as e:
            logger.error(f"Error making prediction with model: {str(e)}")
            logger.warning("Falling back to rule-based prediction")
            return self._fallback_prediction(rainfall_7d, soil_moisture, slope, ndvi, elevation)
    
    def _fallback_prediction(self, rainfall_7d, soil_moisture, slope, ndvi, elevation):
        """Fallback prediction using rule-based logic when model is unavailable."""
        logger.info("Using rule-based fallback prediction")
        
        # Initialize base risk score
        risk_score = 0.0
        
        # Rainfall factor (highest weight - 40%)
        if rainfall_7d > 200:
            risk_score += 0.40
        elif rainfall_7d > 150:
            risk_score += 0.35
        elif rainfall_7d > 100:
            risk_score += 0.25
        elif rainfall_7d > 50:
            risk_score += 0.15
        elif rainfall_7d > 20:
            risk_score += 0.05
        
        # Slope factor (second highest weight - 25%)
        if slope > 45:
            risk_score += 0.25
        elif slope > 35:
            risk_score += 0.20
        elif slope > 25:
            risk_score += 0.15
        elif slope > 15:
            risk_score += 0.10
        elif slope > 8:
            risk_score += 0.05
        
        # Soil moisture factor (weight - 20%)
        if soil_moisture > 90:
            risk_score += 0.20
        elif soil_moisture > 80:
            risk_score += 0.16
        elif soil_moisture > 70:
            risk_score += 0.12
        elif soil_moisture > 60:
            risk_score += 0.08
        elif soil_moisture > 50:
            risk_score += 0.04
        
        # Vegetation factor (weight - 10%) - lower NDVI = higher risk
        if ndvi < 0.2:
            risk_score += 0.10
        elif ndvi < 0.3:
            risk_score += 0.08
        elif ndvi < 0.4:
            risk_score += 0.06
        elif ndvi < 0.5:
            risk_score += 0.04
        elif ndvi < 0.6:
            risk_score += 0.02
        
        # Elevation factor (weight - 5%) - vulnerable ranges
        if 200 <= elevation <= 800:
            risk_score += 0.05
        elif 100 <= elevation < 200 or 800 < elevation <= 1200:
            risk_score += 0.03
        
        # Ensure score is between 0 and 1
        risk_score = max(0.0, min(1.0, risk_score))
        
        logger.info(f"Fallback prediction: rainfall={rainfall_7d}, slope={slope}, soil_moisture={soil_moisture}, ndvi={ndvi}, elevation={elevation} -> risk_score={risk_score}")
        
        return risk_score

# Create a singleton instance
model_service = LandslideModelService() 