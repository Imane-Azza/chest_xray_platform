from PIL import Image
import numpy as np
import cv2

def preprocess_xray(uploaded_file):
    # Load image as numpy array
    file_bytes = np.frombuffer(uploaded_file.read(), np.uint8)
    img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
    
    # Convert to grayscale
    img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # Resize
    img = cv2.resize(img, (224, 224))
    
    # Normalize
    img = img / 255.0
    
    # CLAHE enhancement
    clahe = cv2.createCLAHE(clipLimit=2.0)
    img_clahe = clahe.apply((img * 255).astype(np.uint8))
    img = img_clahe / 255.0
    
    # Denoising - commented out due to missing skimage
    # img = denoise_nl_means(img, h=0.1, fast_mode=True)
    
    # Lung segmentation
    _, thresh = cv2.threshold(img, 0.2, 1.0, cv2.THRESH_BINARY)
    kernel = np.ones((5,5), np.uint8)
    mask = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
    img = img * mask
    
    # Stack to 3 channels
    img = np.stack([img]*3, axis=-1)
    
    # Add batch dimension
    img = np.expand_dims(img, axis=0).astype("float32")
    
    return img
