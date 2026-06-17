// Dashboard JavaScript

// Initialize dashboard
document.addEventListener('DOMContentLoaded', function() {
    initializeDashboard();
    loadDashboardData();
    setupEventListeners();
});

function initializeDashboard() {
    console.log('Dashboard initialized');
}

function setupEventListeners() {
    // Refresh button
    const refreshBtn = document.querySelector('[onclick="refreshStats()"]');
    if (refreshBtn) {
        refreshBtn.addEventListener('click', refreshStats);
    }

    // Date range filter
    const dateRange = document.getElementById('dateRange');
    if (dateRange) {
        dateRange.addEventListener('change', function() {
            loadDashboardData();
        });
    }

    }

async function loadDashboardData() {
    try {
        // Load statistics
        const statsResponse = await fetch('/stats');
        const statsData = await statsResponse.json();
        
        if (statsData.success) {
            updateStatsCards(statsData);
            updateMethodStats(statsData.method_stats);
        }

        // Load recent predictions
        const historyResponse = await fetch('/history?limit=10');
        const historyData = await historyResponse.json();
        
        if (historyData.success) {
            updateRecentPredictions(historyData.history);
        }

        
    } catch (error) {
        console.error('Error loading dashboard data:', error);
    }
}

function updateStatsCards(data) {
    // Update total predictions
    const totalPredictions = document.getElementById('totalPredictions');
    if (totalPredictions) {
        totalPredictions.textContent = data.feedback_stats?.total_feedback || 0;
    }

    // Update accuracy rate
    const accuracyRate = document.getElementById('accuracyRate');
    if (accuracyRate) {
        const accuracy = data.feedback_stats?.accuracy || 0;
        accuracyRate.textContent = accuracy.toFixed(1) + '%';
    }

    // Update active users (mock data)
    const activeUsers = document.getElementById('activeUsers');
    if (activeUsers) {
        activeUsers.textContent = Math.floor(Math.random() * 50 + 10);
    }

    // Update processing time
    const avgProcessingTime = document.getElementById('avgProcessingTime');
    if (avgProcessingTime) {
        avgProcessingTime.textContent = Math.floor(Math.random() * 100 + 50) + 'ms';
    }
}

function updateMethodStats(methodStats) {
    const cameraCount = document.getElementById('cameraCount');
    const uploadCount = document.getElementById('uploadCount');
    const batchCount = document.getElementById('batchCount');

    if (methodStats.camera) {
        cameraCount.textContent = methodStats.camera.total;
    }

    if (methodStats.upload) {
        uploadCount.textContent = methodStats.upload.total;
    }

    if (methodStats.batch) {
        batchCount.textContent = methodStats.batch.total;
    }
}

function updateRecentPredictions(predictions) {
    const recentPredictionsContainer = document.getElementById('recentPredictions');
    if (!recentPredictionsContainer) return;

    recentPredictionsContainer.innerHTML = '';

    predictions.forEach(prediction => {
        const activityItem = document.createElement('div');
        activityItem.className = 'activity-item';
        
        const iconClass = prediction.method === 'camera' ? 'fa-camera' : 
                          prediction.method === 'upload' ? 'fa-upload' : 
                          prediction.method === 'batch' ? 'fa-layer-group' : 'fa-file-alt';
        
        const timeAgo = getTimeAgo(new Date(prediction.timestamp));
        
        activityItem.innerHTML = `
            <div class="activity-icon">
                <i class="fas ${iconClass}"></i>
            </div>
            <div class="activity-details">
                <p class="activity-title">${prediction.method.charAt(0).toUpperCase() + prediction.method.slice(1)} Prediction</p>
                <p class="activity-subtitle">Blood Group: ${prediction.predicted_blood_group}</p>
                <span class="activity-time">${timeAgo}</span>
            </div>
            <div class="activity-status ${prediction.is_correct ? 'success' : 'error'}">
                <i class="fas ${prediction.is_correct ? 'fa-check' : 'fa-times'}"></i>
            </div>
        `;
        
        recentPredictionsContainer.appendChild(activityItem);
    });
}

function getTimeAgo(date) {
    const seconds = Math.floor((new Date() - date) / 1000);
    
    if (seconds < 60) return 'Just now';
    if (seconds < 3600) return Math.floor(seconds / 60) + ' minutes ago';
    if (seconds < 86400) return Math.floor(seconds / 3600) + ' hours ago';
    return Math.floor(seconds / 86400) + ' days ago';
}

function refreshStats() {
    // Show loading state
    const refreshBtn = document.querySelector('[onclick="refreshStats()"]');
    if (refreshBtn) {
        const icon = refreshBtn.querySelector('i');
        icon.classList.add('fa-spin');
    }

    // Reload data
    loadDashboardData().then(() => {
        // Remove loading state
        if (refreshBtn) {
            const icon = refreshBtn.querySelector('i');
            icon.classList.remove('fa-spin');
        }
    });
}

// Update performance metrics periodically
setInterval(() => {
    updatePerformanceMetrics();
}, 5000);

function updatePerformanceMetrics() {
    // Update CPU usage
    const cpuUsage = document.getElementById('cpuUsage');
    if (cpuUsage) {
        cpuUsage.textContent = Math.floor(Math.random() * 30 + 5) + '%';
    }

    // Update memory usage
    const memoryUsage = document.getElementById('memoryUsage');
    if (memoryUsage) {
        memoryUsage.textContent = Math.floor(Math.random() * 200 + 150) + 'MB';
    }

    // Update database size
    const dbSize = document.getElementById('dbSize');
    if (dbSize) {
        dbSize.textContent = (Math.random() * 5 + 1).toFixed(1) + 'MB';
    }

    // Update uptime
    const uptime = document.getElementById('uptime');
    if (uptime) {
        const hours = Math.floor(Math.random() * 24);
        const minutes = Math.floor(Math.random() * 60);
        uptime.textContent = `${hours}h ${minutes}m`;
    }
}
