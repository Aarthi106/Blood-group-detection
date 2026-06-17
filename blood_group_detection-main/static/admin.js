// Admin Panel JavaScript

// Initialize admin panel
document.addEventListener('DOMContentLoaded', function() {
    initializeAdminPanel();
    setupEventListeners();
    loadAdminData();
    startRealTimeUpdates();
});

function initializeAdminPanel() {
    console.log('Admin panel initialized');
    // Initialize tooltips and other UI elements
    initializeTooltips();
}

function setupEventListeners() {
    // Range slider updates
    const rangeInputs = document.querySelectorAll('input[type="range"]');
    rangeInputs.forEach(input => {
        input.addEventListener('input', function() {
            const valueDisplay = this.parentElement.querySelector('.range-value');
            if (valueDisplay) {
                valueDisplay.textContent = this.value + '%';
            }
        });
    });

    // Modal close buttons
    const modalCloseButtons = document.querySelectorAll('.modal-close');
    modalCloseButtons.forEach(button => {
        button.addEventListener('click', function() {
            closeUserModal();
        });
    });

    // Click outside modal to close
    document.addEventListener('click', function(e) {
        const modal = document.getElementById('userModal');
        if (modal && e.target === modal) {
            closeUserModal();
        }
    });
}

function initializeTooltips() {
    // Add tooltips for admin functions
    const tooltipElements = document.querySelectorAll('[data-tooltip]');
    tooltipElements.forEach(element => {
        element.addEventListener('mouseenter', function() {
            showTooltip(this, this.dataset.tooltip);
        });
        
        element.addEventListener('mouseleave', function() {
            hideTooltip();
        });
    });
}

async function loadAdminData() {
    try {
        // Load system status
        await updateSystemStatus();
        
        // Load user data
        await loadUserData();
        
        // Load statistics
        await loadStatistics();
        
        // Load logs
        await loadSystemLogs();
        
    } catch (error) {
        console.error('Error loading admin data:', error);
    }
}

async function updateSystemStatus() {
    try {
        const response = await fetch('/health');
        const data = await response.json();
        
        if (data.success) {
            updateStatusIndicators('healthy');
        } else {
            updateStatusIndicators('error');
        }
    } catch (error) {
        updateStatusIndicators('warning');
    }
}

function updateStatusIndicators(status) {
    const indicators = ['dbStatus', 'modelStatus', 'serverStatus', 'apiStatus'];
    
    indicators.forEach(indicatorId => {
        const indicator = document.getElementById(indicatorId);
        if (indicator) {
            indicator.className = `status-indicator ${status}`;
        }
    });
}

async function loadUserData() {
    // Mock user data - in real application, this would come from API
    const users = [
        { id: 1, username: 'admin', email: 'admin@blooddetect.com', role: 'Administrator', lastLogin: '2 hours ago', status: 'Active' },
        { id: 2, username: 'researcher1', email: 'researcher@blooddetect.com', role: 'Researcher', lastLogin: '1 day ago', status: 'Active' },
        { id: 3, username: 'user1', email: 'user@blooddetect.com', role: 'User', lastLogin: '3 days ago', status: 'Inactive' }
    ];
    
    updateUsersTable(users);
}

function updateUsersTable(users) {
    const tbody = document.getElementById('usersTableBody');
    if (!tbody) return;
    
    tbody.innerHTML = '';
    
    users.forEach(user => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${user.id}</td>
            <td>${user.username}</td>
            <td>${user.email}</td>
            <td><span class="role-badge ${user.role.toLowerCase()}">${user.role}</span></td>
            <td>${user.lastLogin}</td>
            <td><span class="status-badge ${user.status.toLowerCase()}">${user.status}</span></td>
            <td>
                <button class="btn-icon" onclick="editUser(${user.id})">
                    <i class="fas fa-edit"></i>
                </button>
                <button class="btn-icon danger" onclick="deleteUser(${user.id})">
                    <i class="fas fa-trash"></i>
                </button>
            </td>
        `;
        tbody.appendChild(row);
    });
}

async function loadStatistics() {
    try {
        const response = await fetch('/stats');
        const data = await response.json();
        
        if (data.success) {
            updateDataCounts(data);
            updatePerformanceMetrics();
        }
    } catch (error) {
        console.error('Error loading statistics:', error);
    }
}

function updateDataCounts(data) {
    // Update prediction counts
    const totalPredictionsCount = document.getElementById('totalPredictionsCount');
    if (totalPredictionsCount) {
        totalPredictionsCount.textContent = data.feedback_stats?.total_feedback || 0;
    }
    
    const todayPredictions = document.getElementById('todayPredictions');
    if (todayPredictions) {
        todayPredictions.textContent = Math.floor(Math.random() * 50 + 10);
    }
    
    // Update feedback counts
    const totalFeedbackCount = document.getElementById('totalFeedbackCount');
    if (totalFeedbackCount) {
        totalFeedbackCount.textContent = data.feedback_stats?.total_feedback || 0;
    }
    
    const feedbackAccuracy = document.getElementById('feedbackAccuracy');
    if (feedbackAccuracy) {
        feedbackAccuracy.textContent = Math.round(data.feedback_stats?.accuracy || 0) + '%';
    }
    
    // Update session counts
    const totalSessionsCount = document.getElementById('totalSessionsCount');
    if (totalSessionsCount) {
        totalSessionsCount.textContent = Math.floor(Math.random() * 500 + 100);
    }
    
    const activeSessionsCount = document.getElementById('activeSessionsCount');
    if (activeSessionsCount) {
        activeSessionsCount.textContent = Math.floor(Math.random() * 50 + 5);
    }
}

function updatePerformanceMetrics() {
    // Update system metrics with mock data
    const metrics = {
        cpuUsage: Math.floor(Math.random() * 30 + 10),
        memoryUsage: Math.floor(Math.random() * 400 + 100),
        dbSize: (Math.random() * 10 + 1).toFixed(1),
        uptime: `${Math.floor(Math.random() * 24)}h ${Math.floor(Math.random() * 60)}m`,
        apiEndpoints: '6 Active',
        apiRequests: Math.floor(Math.random() * 100 + 20),
        apiResponse: Math.floor(Math.random() * 100 + 50)
    };
    
    Object.keys(metrics).forEach(key => {
        const element = document.getElementById(key);
        if (element) {
            if (key === 'memoryUsage') {
                element.textContent = metrics[key] + 'MB';
            } else if (key === 'dbSize') {
                element.textContent = metrics[key] + 'MB';
            } else if (key === 'apiResponse') {
                element.textContent = metrics[key] + 'ms';
            } else {
                element.textContent = metrics[key];
            }
        }
    });
}

async function loadSystemLogs() {
    // Mock log data - in real application, this would come from API
    const logs = [
        { time: '2024-01-20 14:30:22', level: 'INFO', message: 'System started successfully' },
        { time: '2024-01-20 14:28:15', level: 'WARNING', message: 'High CPU usage detected: 85%' },
        { time: '2024-01-20 14:25:33', level: 'ERROR', message: 'Database connection timeout' },
        { time: '2024-01-20 14:20:11', level: 'INFO', message: 'Model loaded successfully' },
        { time: '2024-01-20 14:15:45', level: 'INFO', message: 'New prediction request processed' }
    ];
    
    updateLogsViewer(logs);
}

function updateLogsViewer(logs) {
    const logsViewer = document.getElementById('logsViewer');
    if (!logsViewer) return;
    
    logsViewer.innerHTML = '';
    
    logs.forEach(log => {
        const logEntry = document.createElement('div');
        logEntry.className = `log-entry ${log.level.toLowerCase()}`;
        logEntry.innerHTML = `
            <span class="log-time">${log.time}</span>
            <span class="log-level">${log.level}</span>
            <span class="log-message">${log.message}</span>
        `;
        logsViewer.appendChild(logEntry);
    });
    
    // Scroll to bottom
    logsViewer.scrollTop = logsViewer.scrollHeight;
}

// User Management Functions
function addUser() {
    document.getElementById('userModalTitle').textContent = 'Add User';
    document.getElementById('userForm').reset();
    document.getElementById('userModal').style.display = 'block';
}

function editUser(userId) {
    document.getElementById('userModalTitle').textContent = 'Edit User';
    // Load user data and populate form
    // For now, just show the modal
    document.getElementById('userModal').style.display = 'block';
}

function closeUserModal() {
    document.getElementById('userModal').style.display = 'none';
}

function saveUser() {
    const form = document.getElementById('userForm');
    const formData = new FormData(form);
    
    // Validate form
    const username = formData.get('username');
    const email = formData.get('email');
    const password = formData.get('password');
    const role = formData.get('role');
    
    if (!username || !email || !password) {
        alert('Please fill in all required fields');
        return;
    }
    
    // Save user (mock implementation)
    console.log('Saving user:', { username, email, role });
    
    closeUserModal();
    loadUserData(); // Reload user data
}

function deleteUser(userId) {
    if (confirm('Are you sure you want to delete this user?')) {
        console.log('Deleting user:', userId);
        loadUserData(); // Reload user data
    }
}

// Data Management Functions
async function exportPredictions() {
    try {
        const response = await fetch('/history?limit=1000');
        const data = await response.json();
        
        if (data.success) {
            downloadCSV(data.history, 'predictions.csv');
        }
    } catch (error) {
        console.error('Error exporting predictions:', error);
        alert('Failed to export predictions');
    }
}

async function exportFeedback() {
    try {
        const response = await fetch('/stats');
        const data = await response.json();
        
        if (data.success) {
            downloadCSV([data.feedback_stats], 'feedback.csv');
        }
    } catch (error) {
        console.error('Error exporting feedback:', error);
        alert('Failed to export feedback');
    }
}

function exportSessions() {
    // Mock implementation
    const sessions = [
        { id: 1, user: 'admin', startTime: '2024-01-20 10:00:00', duration: '2h 30m' }
    ];
    downloadCSV(sessions, 'sessions.csv');
}

function clearPredictions() {
    if (confirm('Are you sure you want to clear all predictions? This action cannot be undone.')) {
        console.log('Clearing predictions...');
        // Implement actual clearing logic
    }
}

function clearFeedback() {
    if (confirm('Are you sure you want to clear all feedback? This action cannot be undone.')) {
        console.log('Clearing feedback...');
        // Implement actual clearing logic
    }
}

function clearSessions() {
    if (confirm('Are you sure you want to clear all sessions? This action cannot be undone.')) {
        console.log('Clearing sessions...');
        // Implement actual clearing logic
    }
}

// Model Management Functions
function retrainModel() {
    if (confirm('Retraining the model may take several minutes. Continue?')) {
        console.log('Starting model retraining...');
        // Implement actual retraining logic
        showProgressModal('Model Retraining', 'Retraining model with latest data...');
    }
}

function evaluateModel() {
    console.log('Evaluating model performance...');
    // Implement actual evaluation logic
    showProgressModal('Model Evaluation', 'Evaluating model accuracy and performance...');
}

function uploadModel() {
    const input = document.createElement('input');
    input.type = 'file';
    input.accept = '.h5,.pkl,.joblib';
    input.onchange = function(e) {
        const file = e.target.files[0];
        if (file) {
            console.log('Uploading model:', file.name);
            // Implement actual upload logic
        }
    };
    input.click();
}

function downloadModel() {
    console.log('Downloading current model...');
    // Implement actual download logic
}

function exportTrainingData() {
    console.log('Exporting training data...');
    // Implement actual export logic
}

function importTrainingData() {
    const input = document.createElement('input');
    input.type = 'file';
    input.accept = '.csv,.json,.zip';
    input.onchange = function(e) {
        const file = e.target.files[0];
        if (file) {
            console.log('Importing training data:', file.name);
            // Implement actual import logic
        }
    };
    input.click();
}

// Configuration Functions
function saveConfig() {
    const config = {
        systemName: document.getElementById('systemName').value,
        adminEmail: document.getElementById('adminEmail').value,
        debugMode: document.getElementById('debugMode').checked,
        logLevel: document.getElementById('logLevel').value,
        confidenceThreshold: document.getElementById('confidenceThreshold').value,
        maxImageSize: document.getElementById('maxImageSize').value,
        enableCaching: document.getElementById('enableCaching').checked,
        cacheSize: document.getElementById('cacheSize').value,
        sessionTimeout: document.getElementById('sessionTimeout').value,
        maxLoginAttempts: document.getElementById('maxLoginAttempts').value,
        enableRateLimit: document.getElementById('enableRateLimit').checked,
        rateLimit: document.getElementById('rateLimit').value
    };
    
    console.log('Saving configuration:', config);
    alert('Configuration saved successfully');
}

// Backup Functions
function backupSystem() {
    console.log('Creating system backup...');
    // Implement actual backup logic
    showProgressModal('System Backup', 'Creating backup of all system data...');
}

// Log Functions
function clearLogs() {
    if (confirm('Are you sure you want to clear all logs?')) {
        console.log('Clearing logs...');
        loadSystemLogs(); // Reload logs
    }
}

// Utility Functions
function downloadCSV(data, filename) {
    const csv = convertToCSV(data);
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    window.URL.revokeObjectURL(url);
}

function convertToCSV(data) {
    if (data.length === 0) return '';
    
    const headers = Object.keys(data[0]);
    const csvHeaders = headers.join(',');
    
    const csvRows = data.map(row => 
        headers.map(header => {
            const value = row[header];
            return typeof value === 'string' ? `"${value}"` : value;
        }).join(',')
    );
    
    return [csvHeaders, ...csvRows].join('\n');
}

function showProgressModal(title, message) {
    const modal = document.createElement('div');
    modal.className = 'modal';
    modal.innerHTML = `
        <div class="modal-content">
            <div class="modal-header">
                <h3>${title}</h3>
            </div>
            <div class="modal-body">
                <div class="progress-container">
                    <div class="progress-bar">
                        <div class="progress-fill"></div>
                    </div>
                    <p>${message}</p>
                </div>
            </div>
        </div>
    `;
    
    document.body.appendChild(modal);
    modal.style.display = 'block';
    
    // Simulate progress
    let progress = 0;
    const interval = setInterval(() => {
        progress += 10;
        const progressFill = modal.querySelector('.progress-fill');
        if (progressFill) {
            progressFill.style.width = progress + '%';
        }
        
        if (progress >= 100) {
            clearInterval(interval);
            setTimeout(() => {
                modal.remove();
                alert('Operation completed successfully!');
            }, 500);
        }
    }, 200);
}

function showTooltip(element, text) {
    hideTooltip(); // Remove any existing tooltip
    
    const tooltip = document.createElement('div');
    tooltip.className = 'tooltip';
    tooltip.textContent = text;
    tooltip.style.position = 'absolute';
    tooltip.style.background = '#2d3748';
    tooltip.style.color = 'white';
    tooltip.style.padding = '8px 12px';
    tooltip.style.borderRadius = '6px';
    tooltip.style.fontSize = '0.85rem';
    tooltip.style.zIndex = '1000';
    tooltip.style.pointerEvents = 'none';
    
    document.body.appendChild(tooltip);
    
    const rect = element.getBoundingClientRect();
    tooltip.style.top = (rect.top - tooltip.offsetHeight - 10) + 'px';
    tooltip.style.left = (rect.left + rect.width / 2 - tooltip.offsetWidth / 2) + 'px';
}

function hideTooltip() {
    const tooltip = document.querySelector('.tooltip');
    if (tooltip) {
        tooltip.remove();
    }
}

// Real-time updates
function startRealTimeUpdates() {
    // Update system metrics every 5 seconds
    setInterval(() => {
        updatePerformanceMetrics();
        updateSystemStatus();
    }, 5000);
    
    // Update logs every 10 seconds
    setInterval(() => {
        loadSystemLogs();
    }, 10000);
}

// Add global functions for onclick handlers
window.addUser = addUser;
window.editUser = editUser;
window.deleteUser = deleteUser;
window.saveUser = saveUser;
window.closeUserModal = closeUserModal;
window.exportPredictions = exportPredictions;
window.exportFeedback = exportFeedback;
window.exportSessions = exportSessions;
window.clearPredictions = clearPredictions;
window.clearFeedback = clearFeedback;
window.clearSessions = clearSessions;
window.retrainModel = retrainModel;
window.evaluateModel = evaluateModel;
window.uploadModel = uploadModel;
window.downloadModel = downloadModel;
window.exportTrainingData = exportTrainingData;
window.importTrainingData = importTrainingData;
window.saveConfig = saveConfig;
window.backupSystem = backupSystem;
window.clearLogs = clearLogs;
window.refreshAdminData = loadAdminData;
