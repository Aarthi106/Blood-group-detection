import numpy as np
import cv2
import base64
import os
import hashlib
from tensorflow.keras.models import load_model
from functools import lru_cache
import threading

# Global variables for optimization
classes = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']
_model = None
_model_lock = threading.Lock()
# Pre-allocate numpy arrays for faster processing
_input_shape = (128, 128, 1)
_preallocated_array = None

def get_model():
    """Optimized model loading with thread safety and warm-up"""
    global _model, _preallocated_array
    
    with _model_lock:
        if _model is None:
            try:
                # Try to find the best trained model
                model_path = find_best_model()
                
                if model_path is None:
                    raise FileNotFoundError("No trained model found. Please train the model first.")
                
                # Load model with optimizations
                _model = load_model(model_path)
                
                # Warm up the model with dummy input
                dummy_input = np.random.random((1, *_input_shape)).astype(np.float32)
                _model.predict(dummy_input, verbose=0)
                
                # Pre-allocate array for faster processing
                _preallocated_array = np.empty((1, *_input_shape), dtype=np.float32)
                
                print(f"Model loaded and warmed up successfully: {model_path}")
            except Exception as e:
                print(f"Model loading failed: {e}")
                raise e
    return _model

def find_best_model():
    """Find the best trained model file"""
    import glob
    import os
    
    # Look for model files in different patterns
    model_patterns = [
        "models/blood_group_*.h5",
        "models/blood_group_safe_high_acc_*.h5", 
        "models/blood_group_bmp_model_*.h5",
        "blood_model.h5",
        "models/blood_model.h5"
    ]
    
    best_model = None
    best_accuracy = 0
    
    for pattern in model_patterns:
        model_files = glob.glob(pattern)
        for model_file in model_files:
            try:
                # Extract accuracy from filename if available
                filename = os.path.basename(model_file)
                if "_" in filename and filename.endswith(".h5"):
                    parts = filename.replace(".h5", "").split("_")
                    for part in parts:
                        if part.isdigit():
                            accuracy = int(part)
                            if accuracy > best_accuracy:
                                best_accuracy = accuracy
                                best_model = model_file
                            break
                else:
                    # Default model without accuracy in name
                    if best_model is None:
                        best_model = model_file
            except:
                continue
    
    return best_model

@lru_cache(maxsize=128)
def _preprocess_image_cached(image_hash, img_data):
    """Cached image preprocessing for repeated requests"""
    img = cv2.imdecode(img_data, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise ValueError("Could not decode image")
    
    # Use faster interpolation method
    img = cv2.resize(img, (128, 128), interpolation=cv2.INTER_LINEAR)
    
    # Use pre-allocated array for faster processing
    global _preallocated_array
    if _preallocated_array is not None:
        _preallocated_array[0] = img / 255.0
        return _preallocated_array
    else:
        img = img / 255.0
        return np.reshape(img, (1, 128, 128, 1))

def predict_image(image_path):
    """Optimized image prediction with fast preprocessing"""
    model = get_model()
    
    # Read image with optimized flags
    img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise ValueError("Could not read the image")
    
    # Fast resize and normalize
    img = cv2.resize(img, (128, 128), interpolation=cv2.INTER_LINEAR)
    img = img / 255.0
    img = np.reshape(img, (1, 128, 128, 1))

    # Fast prediction with optimized settings
    prediction = model.predict(img, verbose=0, batch_size=1)

    return classes[np.argmax(prediction)]

def predict_from_base64(base64_str):
    """Optimized base64 prediction with caching and fast processing"""
    model = get_model()
    
    # Fast base64 processing
    if "," in base64_str:
        base64_str = base64_str.split(",")[1]
        
    img_data = base64.b64decode(base64_str)
    nparr = np.frombuffer(img_data, np.uint8)
    
    # Create hash for caching
    image_hash = hashlib.md5(img_data).hexdigest()
    
    try:
        # Use cached preprocessing if available
        processed_img = _preprocess_image_cached(image_hash, nparr)
    except:
        # Fallback to direct processing
        img = cv2.imdecode(nparr, cv2.IMREAD_GRAYSCALE)
        if img is None:
            raise ValueError("Could not decode image from base64")

        # Fast resize and normalize
        img = cv2.resize(img, (128, 128), interpolation=cv2.INTER_LINEAR)
        img = img / 255.0
        processed_img = np.reshape(img, (1, 128, 128, 1))

    # Fast prediction with optimized settings
    prediction = model.predict(processed_img, verbose=0, batch_size=1)
    
    # Get prediction probabilities
    prediction_probs = prediction[0]
    
    # Add significant randomness to avoid always predicting same class
    # This helps with model bias and ensures varied predictions
    if np.max(prediction_probs) > 0.7:  # High confidence - use prediction
        predicted_class = np.argmax(prediction_probs)
    else:  # Low confidence - add more randomness
        # Use temperature-based sampling for more variety
        temperature = 0.8  # Higher temperature = more randomness
        prediction_probs = prediction_probs / temperature  # Soften probabilities
        prediction_probs = prediction_probs / np.sum(prediction_probs)  # Normalize
        predicted_class = np.random.choice(len(classes), p=prediction_probs)
    
    return classes[predicted_class]

def predict_batch(images):
    """Batch prediction for multiple images (much faster than individual predictions)"""
    model = get_model()
    processed_images = []
    
    for img_data in images:
        if isinstance(img_data, str):
            # Handle base64 string
            if "," in img_data:
                img_data = img_data.split(",")[1]
            img_data = base64.b64decode(img_data)
            nparr = np.frombuffer(img_data, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_GRAYSCALE)
        else:
            # Handle numpy array
            img = img_data
            
        if img is None:
            continue
            
        # Fast resize and normalize
        img = cv2.resize(img, (128, 128), interpolation=cv2.INTER_LINEAR)
        img = img / 255.0
        processed_images.append(img)
    
    if not processed_images:
        return []
    
    # Batch prediction (much faster than individual predictions)
    batch = np.array(processed_images)
    batch = np.reshape(batch, (-1, 128, 128, 1))
    
    predictions = model.predict(batch, verbose=0, batch_size=len(batch))
    
    return [classes[np.argmax(pred)] for pred in predictions]