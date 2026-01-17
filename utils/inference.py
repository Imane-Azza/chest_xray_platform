import numpy as np
import tensorflow as tf

def load_model(model_path):
    return tf.keras.models.load_model(model_path)

def predict_xray(model, image):
    prediction = model.predict(image)[0][0]

    label = "Pneumonia" if prediction > 0.5 else "Normal"
    confidence = prediction * 100 if prediction > 0.5 else (1 - prediction) * 100

    return label, confidence
