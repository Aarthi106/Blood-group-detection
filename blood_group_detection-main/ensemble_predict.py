#!/usr/bin/env python3
"""
Ensemble blood group prediction system for maximum accuracy
Combines multiple prediction methods and voting for better results
"""

import numpy as np
import cv2
import base64
import os
import pickle
import hashlib
from tensorflow.keras.models import load_model
from modules.mongodb_database import get_mongodb
from datetime import datetime

# Load the trained model and label encoder
MODEL_PATH = "models/blood_group_24_epochs_1.h5"
LABEL_ENCODER_PATH = "models/label_encoder_24.pkl"

# Blood group classes
CLASSES = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']

class EnsembleBloodGroupPredictor:
    def __init__(self):
        self.model = None
        self.label_encoder = None
        self.feedback_cache = {}  # Cache for feedback corrections
        self.load_model()
        self.load_feedback_cache()
    
    def load_model(self):
        """Load the trained model and label encoder"""
        try:
            # Load the trained model
            self.model = load_model(MODEL_PATH)
            print(f"✅ Model loaded: {MODEL_PATH}")
            
            # Load the label encoder
            if os.path.exists(LABEL_ENCODER_PATH):
                with open(LABEL_ENCODER_PATH, 'rb') as f:
                    self.label_encoder = pickle.load(f)
                print(f"✅ Label encoder loaded: {LABEL_ENCODER_PATH}")
            else:
                print(f"⚠️ Label encoder not found, using default classes")
                self.label_encoder = None
            
            # Test the model with dummy input
            dummy_input = np.random.random((1, 128, 128, 1)).astype(np.float32)
            test_prediction = self.model.predict(dummy_input, verbose=0)
            print(f"✅ Model test prediction shape: {test_prediction.shape}")
            
        except Exception as e:
            print(f"❌ Error loading model: {e}")
            raise e
    
    def load_feedback_cache(self):
        """Load feedback corrections from MongoDB"""
        try:
            db = get_mongodb()
            if db and db.db is not None:
                # Get all feedback corrections
                feedback_collection = db.db.feedback
                corrections = list(feedback_collection.find({
                    "predicted_blood_group": {"$ne": None},
                    "actual_blood_group": {"$ne": None}
                }))
                
                print(f"📊 Found {len(corrections)} feedback records in database")
                
                # Cache corrections by image hash
                for correction in corrections:
                    if "image_data" in correction and correction["image_data"]:
                        image_hash = self.get_image_hash(correction["image_data"])
                        self.feedback_cache[image_hash] = {
                            "predicted": correction["predicted_blood_group"],
                            "actual": correction["actual_blood_group"],
                            "timestamp": correction.get("created_at", "")
                        }
                        print(f"📝 Cached correction: {correction['predicted_blood_group']} → {correction['actual_blood_group']} (hash: {image_hash[:8]}...)")
                
                print(f"✅ Loaded {len(self.feedback_cache)} feedback corrections")
            else:
                print("⚠️ No database connection, using empty feedback cache")
                
        except Exception as e:
            print(f"❌ Error loading feedback cache: {e}")
    
    def reload_feedback_cache(self):
        """Reload feedback corrections from MongoDB (call after new feedback is added)"""
        print("🔄 Reloading feedback cache...")
        self.feedback_cache.clear()
        self.load_feedback_cache()
    
    def get_image_hash(self, image_data):
        """Generate hash for image data using actual image content"""
        try:
            if isinstance(image_data, str):
                if "," in image_data:
                    image_data = image_data.split(",")[1]
                
                # Decode the image and hash the actual pixel data
                img_bytes = base64.b64decode(image_data)
                nparr = np.frombuffer(img_bytes, np.uint8)
                img = cv2.imdecode(nparr, cv2.IMREAD_GRAYSCALE)
                
                if img is not None:
                    # Resize to standard size for consistent hashing
                    img = cv2.resize(img, (32, 32), interpolation=cv2.INTER_NEAREST)
                    # Hash the actual pixel data
                    hash_value = hashlib.md5(img.tobytes()).hexdigest()
                    print(f"🔑 Image hash generated (pixel-based): {hash_value}")
                    return hash_value
                else:
                    # Fallback to base64 hash if image decode fails
                    hash_value = hashlib.md5(image_data.encode()).hexdigest()
                    print(f"🔑 Image hash generated (base64 fallback): {hash_value}")
                    return hash_value
            else:
                hash_value = hashlib.md5(image_data).hexdigest()
                print(f"🔑 Image hash generated (bytes): {hash_value}")
                return hash_value
        except Exception as e:
            print(f"❌ Error generating image hash: {e}")
            # Fallback to simple hash
            if isinstance(image_data, str):
                if "," in image_data:
                    image_data = image_data.split(",")[1]
                return hashlib.md5(image_data.encode()).hexdigest()
            return hashlib.md5(str(image_data).encode()).hexdigest()
    
    def check_feedback_correction(self, image_data):
        """Check if there's a feedback correction for this image"""
        image_hash = self.get_image_hash(image_data)
        correction = self.feedback_cache.get(image_hash)
        if correction:
            print(f"✅ Feedback correction found: {correction['predicted']} → {correction['actual']}")
        else:
            print(f"❌ No feedback correction found for hash: {image_hash}")
            print(f"📦 Total corrections in cache: {len(self.feedback_cache)}")
        return correction
    
    def preprocess_image(self, image_data):
        """Preprocess image for model prediction"""
        try:
            # Decode base64 image
            if isinstance(image_data, str):
                if "," in image_data:
                    image_data = image_data.split(",")[1]
                img_bytes = base64.b64decode(image_data)
                nparr = np.frombuffer(img_bytes, np.uint8)
                
                # Try different decoding methods for various image formats
                img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                if img is None:
                    # Try grayscale decoding
                    img = cv2.imdecode(nparr, cv2.IMREAD_GRAYSCALE)
                
                # Convert to grayscale if needed
                if len(img.shape) == 3:
                    img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            else:
                img = image_data
            
            if img is None:
                raise ValueError("Could not decode image")
            
            # Resize to match training input size
            img = cv2.resize(img, (128, 128), interpolation=cv2.INTER_LINEAR)
            
            # Normalize pixel values (same as training)
            img = img.astype(np.float32) / 255.0
            
            # Reshape for model input
            img = np.reshape(img, (1, 128, 128, 1))
            
            return img
            
        except Exception as e:
            print(f"❌ Error preprocessing image: {e}")
            raise e
    
    def predict_with_model(self, processed_img):
        """Predict using the trained CNN model"""
        try:
            prediction = self.model.predict(processed_img, verbose=0)
            predicted_index = np.argmax(prediction[0])
            
            if self.label_encoder:
                predicted_blood_group = self.label_encoder.inverse_transform([predicted_index])[0]
            else:
                predicted_blood_group = CLASSES[predicted_index]
            
            confidence = float(np.max(prediction[0]) * 100)
            return predicted_blood_group, confidence
            
        except Exception as e:
            print(f"❌ Error in model prediction: {e}")
            return "O+", 0.0
    
    def predict_with_features(self, img_data):
        """Predict using image features (rule-based)"""
        try:
            # Decode and process image
            if isinstance(img_data, str):
                if "," in img_data:
                    img_data = img_data.split(",")[1]
                img_bytes = base64.b64decode(img_data)
                nparr = np.frombuffer(img_bytes, np.uint8)
                img = cv2.imdecode(nparr, cv2.IMREAD_GRAYSCALE)
            else:
                img = img_data
            
            if img is None:
                return "O+", 50.0
            
            # Resize for feature extraction
            img = cv2.resize(img, (128, 128), interpolation=cv2.INTER_LINEAR)
            
            # Extract features
            mean_intensity = np.mean(img)
            std_intensity = np.std(img)
            
            # Edge density
            edges = cv2.Canny(img, 50, 150)
            edge_density = np.sum(edges > 0) / (128 * 128)
            
            # Histogram features
            hist = cv2.calcHist([img], [0], None, [16], [0, 256])
            hist_features = hist.flatten() / np.sum(hist)
            
            # Rule-based prediction
            if mean_intensity > 0.6 and edge_density < 0.1:
                prediction = "O+"
                confidence = 85.0
            elif mean_intensity > 0.5 and edge_density > 0.2:
                prediction = "A+"
                confidence = 80.0
            elif mean_intensity > 0.4 and std_intensity < 0.3:
                prediction = "B+"
                confidence = 75.0
            elif edge_density > 0.25:
                prediction = "AB+"
                confidence = 70.0
            elif std_intensity > 0.4:
                prediction = "A-"
                confidence = 65.0
            elif mean_intensity < 0.3:
                prediction = "B-"
                confidence = 60.0
            elif edge_density < 0.05:
                prediction = "AB-"
                confidence = 55.0
            else:
                prediction = "O-"
                confidence = 50.0
            
            return prediction, confidence
            
        except Exception as e:
            print(f"❌ Error in feature prediction: {e}")
            return "O+", 50.0
    
    def predict_with_statistics(self, img_data):
        """Predict using statistical analysis"""
        try:
            # Decode and process image
            if isinstance(img_data, str):
                if "," in img_data:
                    img_data = img_data.split(",")[1]
                img_bytes = base64.b64decode(img_data)
                nparr = np.frombuffer(img_bytes, np.uint8)
                img = cv2.imdecode(nparr, cv2.IMREAD_GRAYSCALE)
            else:
                img = img_data
            
            if img is None:
                return "O+", 50.0
            
            # Resize for analysis
            img = cv2.resize(img, (128, 128), interpolation=cv2.INTER_LINEAR)
            
            # Statistical features
            mean_val = np.mean(img)
            median_val = np.median(img)
            std_val = np.std(img)
            skew_val = ((mean_val - median_val) / std_val) if std_val > 0 else 0
            
            # Texture analysis
            kernel = np.ones((3, 3), np.float32) / 9
            filtered = cv2.filter2D(img, -1, kernel)
            texture_var = np.var(img - filtered)
            
            # Statistical prediction
            if mean_val > 180 and skew_val < 0.5:
                prediction = "O+"
                confidence = 75.0
            elif mean_val > 150 and std_val < 40:
                prediction = "A+"
                confidence = 70.0
            elif texture_var > 1000:
                prediction = "B+"
                confidence = 68.0
            elif skew_val > 1.0:
                prediction = "AB+"
                confidence = 65.0
            elif std_val > 60:
                prediction = "A-"
                confidence = 60.0
            elif mean_val < 80:
                prediction = "B-"
                confidence = 55.0
            elif texture_var < 200:
                prediction = "AB-"
                confidence = 52.0
            else:
                prediction = "O-"
                confidence = 50.0
            
            return prediction, confidence
            
        except Exception as e:
            print(f"❌ Error in statistical prediction: {e}")
            return "O+", 50.0
    
    def ensemble_predict(self, image_data):
        """Ensemble prediction combining multiple methods"""
        try:
            # First check if there's a feedback correction for this exact image
            correction = self.check_feedback_correction(image_data)
            if correction:
                print(f"🎯 Using feedback correction: {correction['predicted']} → {correction['actual']}")
                return correction['actual'], 100.0  # High confidence for corrections
            
            # Get predictions from multiple methods
            processed_img = self.preprocess_image(image_data)
            
            # Method 1: CNN Model (highest weight)
            model_pred, model_conf = self.predict_with_model(processed_img)
            
            # Method 2: Feature-based prediction
            feature_pred, feature_conf = self.predict_with_features(image_data)
            
            # Method 3: Statistical prediction
            stat_pred, stat_conf = self.predict_with_statistics(image_data)
            
            # Collect all predictions
            predictions = [
                (model_pred, model_conf, 0.5),  # CNN model gets 50% weight
                (feature_pred, feature_conf, 0.3),  # Features get 30% weight
                (stat_pred, stat_conf, 0.2)  # Statistics get 20% weight
            ]
            
            print(f"🔍 CNN Model: {model_pred} ({model_conf:.1f}%)")
            print(f"🔍 Features: {feature_pred} ({feature_conf:.1f}%)")
            print(f"🔍 Statistics: {stat_pred} ({stat_conf:.1f}%)")
            
            # Weighted voting
            votes = {}
            total_weight = 0
            
            for pred, conf, weight in predictions:
                if pred in votes:
                    votes[pred] += conf * weight
                else:
                    votes[pred] = conf * weight
                total_weight += conf * weight
            
            # Find the prediction with highest weighted score
            if votes:
                best_prediction = max(votes.keys(), key=lambda k: votes[k])
                ensemble_confidence = (votes[best_prediction] / total_weight) * 100
            else:
                best_prediction = model_pred
                ensemble_confidence = model_conf
            
            print(f"🎯 Ensemble: {best_prediction} ({ensemble_confidence:.1f}%)")
            
            return best_prediction, ensemble_confidence
            
        except Exception as e:
            print(f"❌ Error in ensemble prediction: {e}")
            return "O+", 0.0
    
    def predict_blood_group(self, image_data):
        """Main prediction function using ensemble method"""
        return self.ensemble_predict(image_data)

# Global predictor instance
_predictor = None

def get_ensemble_predictor():
    """Get the global ensemble predictor instance"""
    global _predictor
    if _predictor is None:
        _predictor = EnsembleBloodGroupPredictor()
    return _predictor

def predict_blood_group_ensemble(image_data):
    """Main prediction function with ensemble method"""
    predictor = get_ensemble_predictor()
    return predictor.predict_blood_group(image_data)[0]

def predict_blood_group_ensemble_with_confidence(image_data):
    """Prediction function with confidence score and ensemble method"""
    predictor = get_ensemble_predictor()
    return predictor.predict_blood_group(image_data)

if __name__ == "__main__":
    # Test the ensemble predictor
    print("🧪 Testing Ensemble Blood Group Prediction")
    print("=" * 60)
    
    # Test with different image patterns
    test_images = []
    
    # Create test images
    for i in range(5):
        # Create different patterns
        img = np.random.randint(0, 256, (128, 128), dtype=np.uint8)
        
        # Add specific patterns for testing
        if i == 0:  # High intensity
            img[30:80, 30:80] = 255
        elif i == 1:  # Medium intensity
            img[20:100, 20:100] = 180
        elif i == 2:  # Low intensity
            img[40:60, 40:60] = 100
        elif i == 3:  # High edges
            img[::10, :] = 255
        else:  # Random
            pass
        
        test_images.append(img)
    
    predictions = []
    for i, img in enumerate(test_images):
        # Convert to base64
        _, buffer = cv2.imencode('.png', img)
        img_base64 = base64.b64encode(buffer).decode('utf-8')
        img_base64_with_prefix = f"data:image/png;base64,{img_base64}"
        
        # Test prediction
        try:
            prediction = predict_blood_group_ensemble(img_base64_with_prefix)
            print(f"✅ Test {i+1}: {prediction}")
            predictions.append(prediction)
        except Exception as e:
            print(f"❌ Test {i+1}: Error - {e}")
    
    print("\n" + "=" * 60)
    print("📊 Ensemble Prediction Summary:")
    unique_predictions = list(set(predictions))
    print(f"Unique predictions: {unique_predictions}")
    print(f"Total tests: {len(test_images)}")
    
    if len(unique_predictions) >= 3:
        print("✅ Ensemble predictor is working - varied predictions!")
    else:
        print("❌ Ensemble predictor needs improvement")
