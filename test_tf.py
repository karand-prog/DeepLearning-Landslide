import tensorflow as tf
print(f"TensorFlow version: {tf.__version__}")
print("TensorFlow is working!")

# Test basic operations
a = tf.constant([[1, 2], [3, 4]])
b = tf.constant([[5, 6], [7, 8]])
c = tf.matmul(a, b)
print("\nMatrix multiplication test:")
print(c.numpy()) 