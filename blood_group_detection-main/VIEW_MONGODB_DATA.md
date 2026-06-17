# How to View Your Blood Group Detection Data in MongoDB

## 🗄️ Where Your Data is Stored

**Database:** `blood_group_db`  
**Server:** `localhost:27017`  
**Collections:**
- `predictions` - All blood group predictions
- `feedback` - User feedback for learning
- `system_stats` - System statistics

## 🔍 Method 1: MongoDB Compass (GUI - Recommended)

### Step 1: Open MongoDB Compass
- If installed during MongoDB setup, open MongoDB Compass
- If not installed, download from: https://www.mongodb.com/products/compass

### Step 2: Connect to Database
- **Connection String:** `mongodb://localhost:27017`
- Click **"Connect"**

### Step 3: Browse Your Data
1. You'll see `blood_group_db` database
2. Click on it to expand
3. Click on collections to view data:
   - `predictions` - All your blood group predictions
   - `feedback` - User feedback
   - `system_stats` - Statistics

### Step 4: View Sample Data
**In `predictions` collection, you'll see:**
```json
{
  "_id": "64a1b2c3d4e5f6789012345",
  "predicted_blood_group": "O+",
  "confidence_score": 98.5,
  "method": "camera",
  "processing_time_ms": 150,
  "features_used": {
    "ridge_density": 0.75,
    "texture_quality": "good"
  },
  "quality_assessment": {
    "overall": 0.85,
    "grade": "good"
  },
  "created_at": "2023-12-01T10:00:00Z"
}
```

## 🔍 Method 2: MongoDB Shell (Command Line)

### Step 1: Open MongoDB Shell
```bash
mongosh
```

### Step 2: Switch to Your Database
```javascript
use blood_group_db
```

### Step 3: View All Collections
```javascript
show collections
```

### Step 4: View Your Data
```javascript
// View all predictions (latest first)
db.predictions.find().sort({created_at: -1}).limit(5)

// View all feedback
db.feedback.find()

// View system statistics
db.system_stats.find()

// Count total predictions
db.predictions.countDocuments()

// View predictions by blood group
db.predictions.aggregate([
  {$group: {_id: "$predicted_blood_group", count: {$sum: 1}}},
  {$sort: {count: -1}}
])
```

## 🔍 Method 3: Python Script (Custom Queries)

### Create a data viewer script:
```python
# save as view_data.py
from modules.mongodb_database import get_mongodb

def view_predictions(limit=10):
    db = get_mongodb()
    predictions = db.get_prediction_history(limit)
    
    print(f"Latest {limit} predictions:")
    for pred in predictions:
        print(f"Blood Group: {pred['predicted_blood_group']}")
        print(f"Confidence: {pred['confidence_score']}%")
        print(f"Method: {pred['method']}")
        print(f"Time: {pred['created_at']}")
        print("-" * 30)

def view_stats():
    db = get_mongodb()
    stats = db.get_system_stats()
    print("System Statistics:")
    print(f"Total Predictions: {stats.get('total_predictions', 0)}")
    print(f"Average Confidence: {stats.get('avg_confidence', 0)}%")
    print(f"Average Processing Time: {stats.get('avg_processing_time', 0)}ms")

if __name__ == "__main__":
    view_predictions()
    view_stats()
```

Run it:
```bash
python view_data.py
```

## 🔍 Method 4: Web Dashboard

### Access Your Dashboard:
- **URL:** http://localhost:8000/dashboard
- **Shows:** Recent predictions, statistics, method breakdown

## 📊 What Data You Can See

### Predictions Collection:
- **predicted_blood_group:** Result (A+, B+, O+, etc.)
- **confidence_score:** Confidence percentage
- **method:** How prediction was made (camera, upload, batch)
- **processing_time_ms:** How long it took
- **features_used:** Technical details
- **quality_assessment:** Image quality metrics
- **created_at:** When prediction was made

### Feedback Collection:
- **prediction_id:** Links to prediction
- **predicted_blood_group:** What app predicted
- **actual_blood_group:** What user confirmed
- **is_correct:** Whether prediction was right
- **method:** How prediction was made

### System Stats Collection:
- **total_predictions:** Total number made
- **successful_predictions:** Successful ones
- **avg_confidence:** Average confidence score
- **avg_processing_time:** Average processing time

## 🔧 Advanced Queries

### Find Most Common Blood Groups:
```javascript
db.predictions.aggregate([
  {$group: {_id: "$predicted_blood_group", count: {$sum: 1}}},
  {$sort: {count: -1}}
])
```

### Find High Confidence Predictions:
```javascript
db.predictions.find({confidence_score: {$gte: 95}})
```

### Find Predictions by Method:
```javascript
db.predictions.find({method: "camera"}).count()
db.predictions.find({method: "upload"}).count()
db.predictions.find({method: "batch"}).count()
```

### Find Recent Predictions:
```javascript
db.predictions.find({
  created_at: {$gte: new Date(Date.now() - 24*60*60*1000)}
})
```

## 📱 Export Your Data

### Export to JSON:
```bash
mongoexport --db blood_group_db --collection predictions --out predictions.json
```

### Export to CSV:
```bash
mongoexport --db blood_group_db --collection predictions --type=csv --fields predicted_blood_group,confidence_score,method --out predictions.csv
```

## 🔄 Backup Your Data

### Full Database Backup:
```bash
mongodump --db blood_group_db --out backup/
```

### Restore from Backup:
```bash
mongorestore --db blood_group_db backup/blood_group_db/
```

## 📈 Real-time Monitoring

### Watch New Predictions:
```javascript
// In MongoDB Shell
db.predictions.watch().on('change', (change) => {
  console.log('New prediction:', change.fullDocument);
});
```

## ✅ Quick Check Commands

### Check if data exists:
```bash
python -c "
from modules.mongodb_database import get_mongodb
db = get_mongodb()
stats = db.get_system_stats()
print(f'Total predictions: {stats.get(\"total_predictions\", 0)}')
print(f'Database working: {len(stats) > 0}')
"
```

### View latest prediction:
```bash
python -c "
from modules.mongodb_database import get_mongodb
db = get_mongodb()
history = db.get_prediction_history(1)
if history:
    pred = history[0]
    print(f'Latest: {pred[\"predicted_blood_group\"]} with {pred[\"confidence_score\"]}% confidence')
else:
    print('No predictions yet')
"
```

## 🎯 Recommended Method

**For beginners:** Use MongoDB Compass  
**For developers:** Use MongoDB Shell  
**For quick checks:** Use the web dashboard at http://localhost:8000/dashboard

Your data is safely stored in MongoDB and easily accessible through any of these methods!
