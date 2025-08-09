import tensorflow as tf
import os

# Print TensorFlow version for debugging
print(f"TensorFlow version: {tf.__version__}")

# Model path
MODEL_PATH = 'model/landslide_model.h5'

try:
    # Check if model file exists
    if not os.path.exists(MODEL_PATH):
        print(f"Error: Model file not found at {MODEL_PATH}")
        exit(1)
        
    print(f"Loading model from: {os.path.abspath(MODEL_PATH)}")
    
    # Load the model
    model = tf.keras.models.load_model(MODEL_PATH)
    
    # Print model summary
    print("\nModel Summary:")
    model.summary()
    
    # Print input shapes
    print("\nModel Input Shapes:")
    for input_layer in model.inputs:
        print(f"- {input_layer.name}: {input_layer.shape}")
    
    print("\nModel successfully loaded and verified!")
    
except Exception as e:
    print(f"Error loading model: {str(e)}") 