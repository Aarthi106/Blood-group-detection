# MongoDB Setup Guide for Blood Group Detection App

## 🚀 Why MongoDB is Better for Your App

✅ **Easier Setup** - No complex authentication  
✅ **No Password Required** - Works out of the box  
✅ **Flexible Schema** - Perfect for storing prediction data  
✅ **Fast Performance** - Great for real-time applications  
✅ **Simple Maintenance** - Easy to backup and scale  

## 📦 Installation Options

### Option 1: MongoDB Community Server (Recommended)
**Windows:**
1. Download from: https://www.mongodb.com/try/download/community
2. Select Windows version
3. Run the installer
4. Choose "Complete" installation
5. Install MongoDB Compass (GUI tool)

### Option 2: MongoDB Atlas (Cloud - Easiest)
1. Go to: https://www.mongodb.com/cloud/atlas
2. Sign up for free account
3. Create free cluster
4. Get connection string
5. Update your .env file with cloud connection

### Option 3: Use Docker (Advanced)
```bash
docker run --name mongodb -p 27017:27017 -d mongo:latest
```

## 🔧 Local Setup (Option 1)

### Step 1: Install MongoDB
1. Download MongoDB Community Server
2. Run the installer
3. Choose "Complete" setup
4. Install MongoDB Compass (optional but helpful)

### Step 2: Start MongoDB Service
**Windows:**
- MongoDB should start automatically
- Check Services: `services.msc`
- Look for "MongoDB" service

**If not running:**
```bash
net start MongoDB
```

### Step 3: Verify Installation
Open Command Prompt:
```bash
mongosh
```
Should show MongoDB shell.

### Step 4: Create Database (Optional - App does this automatically)
```javascript
use blood_group_db
db.createCollection("predictions")
db.createCollection("feedback")
db.createCollection("system_stats")
exit
```

## ☁️ Cloud Setup (Option 2)

### Step 1: Create MongoDB Atlas Account
1. Go to https://www.mongodb.com/cloud/atlas
2. Sign up for free
3. Create new cluster (free tier)

### Step 2: Get Connection String
1. In Atlas, click "Connect"
2. Choose "Connect your application"
3. Copy connection string
4. Update your .env file:

```env
MONGODB_HOST=your-cluster.mongodb.net
MONGODB_PORT=27017
MONGODB_DATABASE=blood_group_db
MONGODB_USER=your_username
MONGODB_PASSWORD=your_password
```

## ⚙️ Configuration

### Update .env file for MongoDB:
```env
# MongoDB Configuration
MONGODB_HOST=localhost
MONGODB_PORT=27017
MONGODB_DATABASE=blood_group_db

# For MongoDB Atlas (cloud)
# MONGODB_HOST=cluster.mongodb.net
# MONGODB_USER=your_username
# MONGODB_PASSWORD=your_password
```

## 🧪 Test Connection

### Test Script:
```bash
python -c "
from modules.mongodb_database import init_mongodb_database
if init_mongodb_database():
    print('✅ MongoDB connection successful!')
else:
    print('❌ MongoDB connection failed')
"
```

### Manual Test with MongoDB Shell:
```bash
mongosh
use blood_group_db
db.test.insertOne({test: 'MongoDB is working!'})
db.test.find()
exit
```

## 🚀 Start Your App

After MongoDB is running:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Expected Output:**
```
MongoDB database initialized and ready
INFO: Uvicorn running on http://0.0.0.0:8000
```

## 📊 MongoDB Collections Created Automatically

### `predictions`
```javascript
{
  "image_data": "base64_image_data",
  "predicted_blood_group": "O+",
  "confidence_score": 98.5,
  "method": "camera",
  "processing_time_ms": 150,
  "features_used": {...},
  "quality_assessment": {...},
  "created_at": "2023-12-01T10:00:00Z"
}
```

### `feedback`
```javascript
{
  "prediction_id": "object_id",
  "predicted_blood_group": "O+",
  "actual_blood_group": "A+",
  "is_correct": false,
  "method": "camera",
  "created_at": "2023-12-01T10:05:00Z"
}
```

### `system_stats`
```javascript
{
  "total_predictions": 100,
  "successful_predictions": 95,
  "avg_confidence": 96.2,
  "avg_processing_time": 145,
  "last_updated": "2023-12-01T10:00:00Z"
}
```

## 🔍 View Your Data

### Using MongoDB Compass:
1. Open MongoDB Compass
2. Connect to: `mongodb://localhost:27017`
3. Browse `blood_group_db` database
4. View collections and documents

### Using MongoDB Shell:
```bash
mongosh
use blood_group_db
db.predictions.find().sort({created_at: -1}).limit(5)
db.feedback.find()
db.system_stats.find()
```

## 🛠 Troubleshooting

### Issue: "MongoDB not running"
**Solution:**
```bash
# Windows
net start MongoDB

# Check service
services.msc
```

### Issue: "Connection refused"
**Solution:**
- Check if MongoDB is running
- Verify port 27017 is available
- Check firewall settings

### Issue: "Authentication failed"
**Solution:**
- For local MongoDB, no authentication needed
- For Atlas, check username/password
- Update .env file with correct credentials

### Issue: "Database not found"
**Solution:**
- App creates database automatically
- Manual creation: `use blood_group_db`

## 📈 Performance Tips

### Indexes Created Automatically:
- `predictions.created_at` (for time-based queries)
- `predictions.method` (for method statistics)
- `predictions.predicted_blood_group` (for blood group filtering)
- `feedback.created_at` (for feedback queries)

### Monitor Performance:
```javascript
// MongoDB Shell
db.predictions.getIndexes()
db.predictions.explain("executionStats").find()
```

## 🔄 Backup and Restore

### Backup Database:
```bash
mongodump --db blood_group_db --out backup/
```

### Restore Database:
```bash
mongorestore --db blood_group_db backup/blood_group_db/
```

### Export to JSON:
```bash
mongoexport --db blood_group_db --collection predictions --out predictions.json
```

## 🌐 Access from Other Devices

### Allow Remote Connections:
1. Edit MongoDB config file (`mongod.conf`)
2. Set `bind_ip: 0.0.0.0`
3. Restart MongoDB service
4. Update firewall to allow port 27017

### Connect from Mobile:
```env
MONGODB_HOST=YOUR_COMPUTER_IP
```

## ✅ Success Checklist

- [ ] MongoDB installed and running
- [ ] Connection test passes
- [ ] App starts with "MongoDB database initialized and ready"
- [ ] Web interface loads at http://localhost:8000
- [ ] Predictions save to MongoDB
- [ ] Can view data in MongoDB Compass

## 🎯 Quick Start Commands

```bash
# 1. Install MongoDB (download from mongodb.com)

# 2. Start MongoDB
net start MongoDB

# 3. Test connection
python -c "from modules.mongodb_database import init_mongodb_database; print('✅ Connected!' if init_mongodb_database() else '❌ Failed')"

# 4. Start app
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# 5. Access app
# http://localhost:8000/detect
```

**MongoDB is much simpler than MySQL - no authentication hassles!** 🚀
