import pymongo
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
import os
import json
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MongoDBDatabase:
    """MongoDB database connection and operations for blood group detection system"""
    
    def __init__(self, host='localhost', port=27017, database='blood_group_db', user=None, password=None):
        """
        Initialize MongoDB database connection
        
        Args:
            host: MongoDB server host (default: localhost)
            port: MongoDB server port (default: 27017)
            database: Database name (default: blood_group_db)
            user: MongoDB username (optional)
            password: MongoDB password (optional)
        """
        self.host = host
        self.port = port
        self.database = database
        self.user = user
        self.password = password
        self.client = None
        self.db = None
        
        # Try to get credentials from environment variables
        self.host = os.getenv('MONGODB_HOST', host)
        self.port = int(os.getenv('MONGODB_PORT', port))
        self.database = os.getenv('MONGODB_DATABASE', database)
        self.user = os.getenv('MONGODB_USER', user)
        self.password = os.getenv('MONGODB_PASSWORD', password)
        
    def connect(self):
        """Establish MongoDB database connection"""
        try:
            # Build connection string
            if self.user and self.password:
                connection_string = f"mongodb://{self.user}:{self.password}@{self.host}:{self.port}"
            else:
                connection_string = f"mongodb://{self.host}:{self.port}"
            
            # Connect to MongoDB
            self.client = MongoClient(connection_string, serverSelectionTimeoutMS=5000)
            
            # Test connection
            self.client.admin.command('ping')
            
            # Get database
            self.db = self.client[self.database]
            
            logger.info(f"Successfully connected to MongoDB database: {self.database}")
            return True
            
        except (ConnectionFailure, ServerSelectionTimeoutError) as e:
            logger.error(f"Error connecting to MongoDB: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error connecting to MongoDB: {e}")
            return False
            
    def disconnect(self):
        """Close MongoDB database connection"""
        if self.client:
            self.client.close()
            logger.info("MongoDB connection closed")
            
    def create_indexes(self):
        """Create indexes for better performance"""
        try:
            if self.db is None:
                return False
                
            # Create indexes for predictions collection
            self.db.predictions.create_index([("created_at", -1)])
            self.db.predictions.create_index([("method", 1)])
            self.db.predictions.create_index([("predicted_blood_group", 1)])
            
            # Create indexes for feedback collection
            self.db.feedback.create_index([("created_at", -1)])
            self.db.feedback.create_index([("prediction_id", 1)])
            
            logger.info("MongoDB indexes created successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error creating indexes: {e}")
            return False
            
    def save_prediction(self, image_data: str, predicted_blood_group: str, 
                        confidence_score: float, method: str, processing_time_ms: int,
                        features_used: Dict = None, quality_assessment: Dict = None,
                        enhancement_factors: Dict = None, validation_passed: bool = True,
                        accuracy_target: str = "98%", quality_grade: str = "good",
                        recommendations: List = None) -> Optional[str]:
        """Save a prediction to the database"""
        try:
            if self.db is None:
                return None
                
            prediction_doc = {
                "image_data": image_data,
                "predicted_blood_group": predicted_blood_group,
                "confidence_score": confidence_score,
                "method": method,
                "processing_time_ms": processing_time_ms,
                "features_used": features_used or {},
                "quality_assessment": quality_assessment or {},
                "enhancement_factors": enhancement_factors or {},
                "validation_passed": validation_passed,
                "accuracy_target": accuracy_target,
                "quality_grade": quality_grade,
                "recommendations": recommendations or [],
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }
            
            result = self.db.predictions.insert_one(prediction_doc)
            return str(result.inserted_id)
            
        except Exception as e:
            logger.error(f"Error saving prediction: {e}")
            return None
            
    def save_feedback(self, prediction_id: str, predicted_blood_group: str, 
                     actual_blood_group: str, image_data: str = None, method: str = None) -> Optional[str]:
        """Save user feedback to the database"""
        try:
            if self.db is None:
                return None
                
            is_correct = predicted_blood_group == actual_blood_group
            
            feedback_doc = {
                "prediction_id": prediction_id,
                "predicted_blood_group": predicted_blood_group,
                "actual_blood_group": actual_blood_group,
                "is_correct": is_correct,
                "image_data": image_data,
                "method": method,
                "created_at": datetime.utcnow()
            }
            
            result = self.db.feedback.insert_one(feedback_doc)
            logger.info(f"✅ Feedback saved to MongoDB: {result.inserted_id}")
            return str(result.inserted_id)
            
        except Exception as e:
            logger.error(f"Error saving feedback: {e}")
            return None
            
    def get_prediction_history(self, limit: int = 50) -> List[Dict]:
        """Get prediction history"""
        try:
            if self.db is None:
                return []
                
            predictions = list(
                self.db.predictions.find(
                    {}, 
                    {
                        "image_data": 0,  # Exclude image data for performance
                        "features_used": 0,
                        "quality_assessment": 0,
                        "enhancement_factors": 0
                    }
                )
                .sort("created_at", -1)
                .limit(limit)
            )
            
            # Convert ObjectId to string and datetime to string
            for pred in predictions:
                pred["_id"] = str(pred["_id"])
                pred["created_at"] = pred["created_at"].isoformat()
                pred["updated_at"] = pred["updated_at"].isoformat()
                
            return predictions
            
        except Exception as e:
            logger.error(f"Error getting prediction history: {e}")
            return []
            
    def get_feedback_stats(self) -> Dict:
        """Get feedback statistics"""
        try:
            if self.db is None:
                return {}
                
            pipeline = [
                {
                    "$group": {
                        "_id": None,
                        "total_feedback": {"$sum": 1},
                        "correct_predictions": {
                            "$sum": {"$cond": [{"$eq": ["$is_correct", True]}, 1, 0]}
                        },
                        "accuracy_rate": {
                            "$avg": {"$cond": [{"$eq": ["$is_correct", True]}, 1, 0]}
                        }
                    }
                }
            ]
            
            result = list(self.db.feedback.aggregate(pipeline))
            if result:
                stats = result[0]
                return {
                    "total_feedback": stats.get("total_feedback", 0),
                    "correct_predictions": stats.get("correct_predictions", 0),
                    "accuracy_rate": stats.get("accuracy_rate", 0)
                }
                
            return {"total_feedback": 0, "correct_predictions": 0, "accuracy_rate": 0}
            
        except Exception as e:
            logger.error(f"Error getting feedback stats: {e}")
            return {}
            
    def get_method_stats(self) -> List[Dict]:
        """Get method statistics"""
        try:
            if self.db is None:
                return []
                
            pipeline = [
                {
                    "$group": {
                        "_id": "$method",
                        "total": {"$sum": 1},
                        "avg_confidence": {"$avg": "$confidence_score"},
                        "avg_processing_time": {"$avg": "$processing_time_ms"}
                    }
                },
                {"$sort": {"total": -1}}
            ]
            
            results = list(self.db.predictions.aggregate(pipeline))
            
            method_stats = []
            for result in results:
                method_stats.append({
                    "method": result["_id"],
                    "total": result["total"],
                    "avg_confidence": result["avg_confidence"],
                    "avg_processing_time": result["avg_processing_time"]
                })
                
            return method_stats
            
        except Exception as e:
            logger.error(f"Error getting method stats: {e}")
            return []
    def update_system_stats(self) -> bool:
        """Update system statistics"""
        try:
            if self.db is None:
                return False
                
            # Get current stats
            pipeline = [
                {
                    "$group": {
                        "_id": None,
                        "total": {"$sum": 1},
                        "successful": {"$sum": {"$cond": [{"$gt": ["$confidence_score", 0]}, 1, 0]}},
                        "avg_confidence": {"$avg": "$confidence_score"},
                        "avg_processing_time": {"$avg": "$processing_time_ms"}
                    }
                }
            ]
            
            result = list(self.db.predictions.aggregate(pipeline))
            
            if result:
                stats = result[0]
                
                # Update or create system stats
                system_stats = {
                    "total_predictions": stats.get("total", 0),
                    "successful_predictions": stats.get("successful", 0),
                    "failed_predictions": stats.get("total", 0) - stats.get("successful", 0),
                    "avg_confidence": stats.get("avg_confidence", 0),
                    "avg_processing_time": stats.get("avg_processing_time", 0),
                    "last_updated": datetime.utcnow()
                }
                
                self.db.system_stats.replace_one(
                    {"_id": "system_stats"},
                    system_stats,
                    upsert=True
                )
                
                return True
                
        except Exception as e:
            logger.error(f"Error updating system stats: {e}")
            
        return False
        
    def get_system_stats(self) -> Dict:
        """Get current system statistics"""
        try:
            if self.db is None:
                return {}
                
            stats = self.db.system_stats.find_one({"_id": "system_stats"})
            if stats:
                stats["_id"] = str(stats["_id"])
                if "last_updated" in stats:
                    stats["last_updated"] = stats["last_updated"].isoformat()
                return stats
                
            return {}
            
        except Exception as e:
            logger.error(f"Error getting system stats: {e}")
            return {}
            
    def cleanup_old_data(self, days: int = 30) -> bool:
        """Clean up old data (older than specified days)"""
        try:
            if self.db is None:
                return False
                
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            
            # Delete old predictions
            result1 = self.db.predictions.delete_many({
                "created_at": {"$lt": cutoff_date}
            })
            
            # Delete old feedback
            result2 = self.db.feedback.delete_many({
                "created_at": {"$lt": cutoff_date}
            })
            
            logger.info(f"Cleaned up {result1.deleted_count} predictions and {result2.deleted_count} feedback records")
            return True
            
        except Exception as e:
            logger.error(f"Error cleaning up old data: {e}")
            return False

# Global database instance
_db_instance = None

def get_mongodb() -> MongoDBDatabase:
    """Get global MongoDB database instance"""
    global _db_instance
    if _db_instance is None:
        _db_instance = MongoDBDatabase()
        if not _db_instance.connect():
            logger.error("Failed to connect to MongoDB database")
        else:
            # Create indexes for better performance
            _db_instance.create_indexes()
    return _db_instance

def init_mongodb_database():
    """Initialize MongoDB database"""
    db = get_mongodb()
    return db.db is not None if db.db is not None else False

def close_mongodb_connection():
    """Close MongoDB database connection"""
    global _db_instance
    if _db_instance:
        _db_instance.disconnect()
        _db_instance = None

# Database operation functions (compatible with old interface)
def save_prediction(image_data: str, predicted_blood_group: str, confidence_score: float, 
                   method: str, processing_time_ms: int, features_used: Dict = None,
                   quality_assessment: Dict = None, enhancement_factors: Dict = None,
                   validation_passed: bool = True, accuracy_target: str = "98%",
                   quality_grade: str = "good", recommendations: List = None) -> Optional[str]:
    """Save prediction (compatible with old interface)"""
    try:
        db = get_mongodb()
        if db.db is None:
            logger.error("❌ MongoDB database not connected - cannot save prediction")
            return None
            
        result = db.save_prediction(
            image_data, predicted_blood_group, confidence_score, method, processing_time_ms,
            features_used, quality_assessment, enhancement_factors, validation_passed,
            accuracy_target, quality_grade, recommendations
        )
        
        if result:
            logger.info(f"✅ Prediction saved to MongoDB: {result}")
        else:
            logger.error("❌ MongoDB save_prediction returned None")
            
        return result
    except Exception as e:
        logger.error(f"❌ Exception in save_prediction: {e}")
        return None

def save_feedback(prediction_id: str, predicted_blood_group: str, actual_blood_group: str, image_data: str = None, method: str = None) -> Optional[str]:
    """Save feedback (compatible with old interface)"""
    db = get_mongodb()
    return db.save_feedback(prediction_id, predicted_blood_group, actual_blood_group, image_data, method)

def get_prediction_history(limit: int = 50) -> List[Dict]:
    """Get prediction history (compatible with old interface)"""
    db = get_mongodb()
    return db.get_prediction_history(limit)

def get_feedback_stats() -> Dict:
    """Get feedback statistics (compatible with old interface)"""
    db = get_mongodb()
    return db.get_feedback_stats()

def get_method_stats() -> List[Dict]:
    """Get method statistics (compatible with old interface)"""
    db = get_mongodb()
    return db.get_method_stats()

def update_system_stats() -> bool:
    """Update system statistics (compatible with old interface)"""
    db = get_mongodb()
    return db.update_system_stats()

def get_db() -> MongoDBDatabase:
    """Get database instance (compatible with old interface)"""
    return get_mongodb()
