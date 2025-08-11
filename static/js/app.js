// Chat Monitoring System - Frontend Application
class ChatMonitor {
    constructor() {
        this.socket = null;
        this.charts = {};
        this.currentTab = 'dashboard';
        this.refreshInterval = null;
        
        this.init();
    }
    
    init() {
        this.initializeSocket();
        this.setupEventListeners();
        this.setupCharts();
        this.loadInitialData();
        this.startAutoRefresh();
    }
    
    initializeSocket() {
        this.socket = io();
        
        this.socket.on('connect', () => {
            console.log('Connected to server');
            this.updateConnectionStatus(true);
            this.socket.emit('join_admin'); // Join admin room for alerts
        });
        
        this.socket.on('disconnect', () => {
            console.log('Disconnected from server');
            this.updateConnectionStatus(false);
        });
        
        this.socket.on('new_message', (data) => {
            this.handleNewMessage(data);
        });
        
        this.socket.on('new_alert', (data) => {
            this.handleNewAlert(data);
        });
        
        this.socket.on('connected', (data) => {
            console.log('Server response:', data);
        });
    }
    
    setupEventListeners() {
        // Tab navigation
        document.querySelectorAll('[data-tab]').forEach(tab => {
            tab.addEventListener('click', (e) => {
                e.preventDefault();
                const tabName = e.target.getAttribute('data-tab');
                this.switchTab(tabName);
            });
        });
        
        // Range sliders
        document.getElementById('highRiskThreshold').addEventListener('input', (e) => {
            document.getElementById('highRiskValue').textContent = e.target.value;
        });
        
        document.getElementById('mediumRiskThreshold').addEventListener('input', (e) => {
            document.getElementById('mediumRiskValue').textContent = e.target.value;
        });
        
        // Auto-refresh messages when filters change
        ['channelFilter', 'riskFilter', 'limitFilter'].forEach(id => {
            const element = document.getElementById(id);
            if (element) {
                element.addEventListener('change', () => {
                    if (this.currentTab === 'messages') {
                        this.loadMessages();
                    }
                });
            }
        });
        
        // Auto-refresh alerts when filters change
        ['alertStatusFilter', 'alertLimitFilter'].forEach(id => {
            const element = document.getElementById(id);
            if (element) {
                element.addEventListener('change', () => {
                    if (this.currentTab === 'alerts') {
                        this.loadAlerts();
                    }
                });
            }
        });
    }
    
    setupCharts() {
        // Risk Trend Chart
        const riskTrendCtx = document.getElementById('riskTrendChart').getContext('2d');
        this.charts.riskTrend = new Chart(riskTrendCtx, {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'Average Risk Score',
                    data: [],
                    borderColor: '#e74c3c',
                    backgroundColor: 'rgba(231, 76, 60, 0.1)',
                    tension: 0.4,
                    fill: true
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 1
                    }
                },
                plugins: {
                    legend: {
                        display: false
                    }
                }
            }
        });
        
        // Alert Distribution Chart
        const alertDistCtx = document.getElementById('alertDistributionChart').getContext('2d');
        this.charts.alertDistribution = new Chart(alertDistCtx, {
            type: 'doughnut',
            data: {
                labels: ['Low', 'Medium', 'High', 'Critical'],
                datasets: [{
                    data: [0, 0, 0, 0],
                    backgroundColor: [
                        '#27ae60',
                        '#f39c12',
                        '#e74c3c',
                        '#8e44ad'
                    ]
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom'
                    }
                }
            }
        });
    }
    
    switchTab(tabName) {
        // Hide all tabs
        document.querySelectorAll('.tab-content').forEach(tab => {
            tab.classList.remove('active');
        });
        
        // Remove active class from all nav links
        document.querySelectorAll('[data-tab]').forEach(link => {
            link.classList.remove('active');
        });
        
        // Show selected tab
        document.getElementById(tabName).classList.add('active');
        document.querySelector(`[data-tab="${tabName}"]`).classList.add('active');
        
        this.currentTab = tabName;
        
        // Load tab-specific data
        switch (tabName) {
            case 'dashboard':
                this.loadDashboardData();
                break;
            case 'messages':
                this.loadMessages();
                break;
            case 'alerts':
                this.loadAlerts();
                break;
        }
    }
    
    loadInitialData() {
        this.loadDashboardData();
    }
    
    async loadDashboardData() {
        try {
            // Load statistics
            const statsResponse = await fetch('/api/stats');
            const stats = await statsResponse.json();
            
            this.updateStatistics(stats);
            
            // Load recent activity
            this.loadRecentActivity();
            
        } catch (error) {
            console.error('Error loading dashboard data:', error);
        }
    }
    
    updateStatistics(stats) {
        document.getElementById('totalMessages').textContent = stats.total_messages || 0;
        document.getElementById('highRiskMessages').textContent = stats.high_risk_messages || 0;
        document.getElementById('activeAlerts').textContent = stats.active_alerts || 0;
        document.getElementById('avgSentiment').textContent = (stats.average_sentiment || 0).toFixed(2);
    }
    
    async loadRecentActivity() {
        try {
            const response = await fetch('/api/messages?limit=10&risk_threshold=0.3');
            const messages = await response.json();
            
            const activityHtml = messages.map(msg => `
                <div class="d-flex justify-content-between align-items-center border-bottom py-2">
                    <div>
                        <strong>${this.escapeHtml(msg.username)}</strong>
                        <small class="text-muted">${this.formatTime(msg.timestamp)}</small>
                        <br>
                        <span class="text-truncate" style="max-width: 300px; display: inline-block;">
                            ${this.escapeHtml(msg.message)}
                        </span>
                    </div>
                    <div>
                        ${this.getRiskBadge(msg.risk_score)}
                    </div>
                </div>
            `).join('');
            
            document.getElementById('recentActivity').innerHTML = activityHtml || 
                '<p class="text-muted text-center">No recent activity</p>';
                
        } catch (error) {
            console.error('Error loading recent activity:', error);
            document.getElementById('recentActivity').innerHTML = 
                '<p class="text-danger text-center">Error loading activity</p>';
        }
    }
    
    async loadMessages() {
        try {
            const channel = document.getElementById('channelFilter').value;
            const riskThreshold = document.getElementById('riskFilter').value;
            const limit = document.getElementById('limitFilter').value;
            
            const params = new URLSearchParams({
                limit: limit,
                risk_threshold: riskThreshold
            });
            
            if (channel) {
                params.append('channel', channel);
            }
            
            const response = await fetch(`/api/messages?${params}`);
            const messages = await response.json();
            
            this.displayMessages(messages);
            
        } catch (error) {
            console.error('Error loading messages:', error);
            document.getElementById('messagesList').innerHTML = 
                '<p class="text-danger text-center">Error loading messages</p>';
        }
    }
    
    displayMessages(messages) {
        if (!messages || messages.length === 0) {
            document.getElementById('messagesList').innerHTML = 
                '<p class="text-muted text-center">No messages found</p>';
            return;
        }
        
        const messagesHtml = messages.map(msg => {
            const riskClass = this.getRiskClass(msg.risk_score);
            const sentimentClass = this.getSentimentClass(msg.sentiment_score);
            const keywords = msg.keywords_detected || [];
            
            return `
                <div class="message-item ${riskClass} p-3 mb-3 border rounded">
                    <div class="d-flex justify-content-between align-items-start mb-2">
                        <div>
                            <strong>${this.escapeHtml(msg.username)}</strong>
                            <small class="text-muted ms-2">${this.formatTime(msg.timestamp)}</small>
                            <span class="badge bg-secondary ms-2">${msg.channel}</span>
                        </div>
                        <div>
                            ${this.getRiskBadge(msg.risk_score)}
                            <span class="sentiment-indicator ${sentimentClass}" title="Sentiment: ${msg.sentiment_score.toFixed(2)}"></span>
                        </div>
                    </div>
                    
                    <div class="message-content mb-2">
                        ${this.escapeHtml(msg.message)}
                    </div>
                    
                    ${keywords.length > 0 ? `
                        <div class="keywords mb-2">
                            <small class="text-muted">Keywords detected:</small>
                            ${keywords.map(kw => `<span class="keyword-tag">${this.escapeHtml(kw.keyword)}</span>`).join('')}
                        </div>
                    ` : ''}
                    
                    <div class="message-stats">
                        <small class="text-muted">
                            Risk: ${(msg.risk_score * 100).toFixed(1)}% | 
                            Sentiment: ${msg.sentiment_score.toFixed(2)} | 
                            Toxicity: ${(msg.toxicity_score * 100).toFixed(1)}%
                        </small>
                    </div>
                </div>
            `;
        }).join('');
        
        document.getElementById('messagesList').innerHTML = messagesHtml;
    }
    
    async loadAlerts() {
        try {
            const status = document.getElementById('alertStatusFilter').value;
            const limit = document.getElementById('alertLimitFilter').value;
            
            const params = new URLSearchParams({ limit });
            
            if (status) {
                params.append('status', status);
            }
            
            const response = await fetch(`/api/alerts?${params}`);
            const alerts = await response.json();
            
            this.displayAlerts(alerts);
            
        } catch (error) {
            console.error('Error loading alerts:', error);
            document.getElementById('alertsList').innerHTML = 
                '<p class="text-danger text-center">Error loading alerts</p>';
        }
    }
    
    displayAlerts(alerts) {
        if (!alerts || alerts.length === 0) {
            document.getElementById('alertsList').innerHTML = 
                '<p class="text-muted text-center">No alerts found</p>';
            return;
        }
        
        const alertsHtml = alerts.map(alert => {
            const severityClass = this.getSeverityClass(alert.severity);
            const statusBadge = alert.status === 'active' ? 
                '<span class="badge bg-danger">Active</span>' : 
                '<span class="badge bg-success">Resolved</span>';
            
            return `
                <div class="alert-item alert alert-${severityClass} d-flex justify-content-between align-items-start">
                    <div class="flex-grow-1">
                        <div class="d-flex align-items-center mb-2">
                            <h6 class="mb-0 me-2">${alert.type.replace('_', ' ').toUpperCase()}</h6>
                            ${statusBadge}
                            <span class="badge bg-${severityClass} ms-2">${alert.severity.toUpperCase()}</span>
                        </div>
                        
                        <p class="mb-2">${this.escapeHtml(alert.message)}</p>
                        
                        <small class="text-muted">
                            ${alert.username ? `User: ${this.escapeHtml(alert.username)} | ` : ''}
                            Created: ${this.formatTime(alert.created_at)}
                            ${alert.resolved_at ? ` | Resolved: ${this.formatTime(alert.resolved_at)}` : ''}
                        </small>
                    </div>
                    
                    ${alert.status === 'active' ? `
                        <button class="btn btn-sm btn-outline-success ms-3" onclick="chatMonitor.resolveAlert(${alert.id})">
                            <i class="fas fa-check"></i> Resolve
                        </button>
                    ` : ''}
                </div>
            `;
        }).join('');
        
        document.getElementById('alertsList').innerHTML = alertsHtml;
    }
    
    async resolveAlert(alertId) {
        try {
            const response = await fetch(`/api/alerts/${alertId}/resolve`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            });
            
            if (response.ok) {
                this.showNotification('Alert resolved successfully', 'success');
                this.loadAlerts(); // Refresh alerts list
            } else {
                this.showNotification('Error resolving alert', 'error');
            }
            
        } catch (error) {
            console.error('Error resolving alert:', error);
            this.showNotification('Error resolving alert', 'error');
        }
    }
    
    async sendTestMessage() {
        const username = document.getElementById('testUsername').value;
        const channel = document.getElementById('testChannel').value;
        const message = document.getElementById('testMessage').value;
        
        if (!username || !message) {
            this.showNotification('Please enter username and message', 'error');
            return;
        }
        
        try {
            const response = await fetch('/api/chat/send', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    user_id: Math.floor(Math.random() * 1000),
                    username: username,
                    message: message,
                    channel: channel
                })
            });
            
            const result = await response.json();
            
            if (result.success) {
                this.showNotification(`Message sent! Risk Score: ${(result.risk_score * 100).toFixed(1)}%`, 'success');
                document.getElementById('testMessage').value = '';
                
                // Show analysis result
                document.getElementById('simulatorResult').innerHTML = `
                    <div class="alert alert-info">
                        <h6>Analysis Result:</h6>
                        <p><strong>Risk Score:</strong> ${(result.risk_score * 100).toFixed(1)}%</p>
                        <p><strong>Message ID:</strong> ${result.message_id}</p>
                    </div>
                `;
            } else {
                this.showNotification('Error sending message', 'error');
            }
            
        } catch (error) {
            console.error('Error sending test message:', error);
            this.showNotification('Error sending message', 'error');
        }
    }
    
    setTestMessage(message) {
        document.getElementById('testMessage').value = message;
    }
    
    loadPresetMessages() {
        // Preset messages are already loaded in the HTML
        this.showNotification('Click on any preset message to load it', 'info');
    }
    
    handleNewMessage(data) {
        // Update statistics if on dashboard
        if (this.currentTab === 'dashboard') {
            this.loadDashboardData();
        }
        
        // Refresh messages if on messages tab
        if (this.currentTab === 'messages') {
            this.loadMessages();
        }
        
        // Show notification for high-risk messages
        if (data.risk_score > 0.7) {
            this.showNotification(`High-risk message from ${data.username}`, 'warning');
        }
    }
    
    handleNewAlert(data) {
        // Show alert notification
        this.showNotification(`New ${data.severity} alert: ${data.type}`, 'error');
        
        // Refresh alerts if on alerts tab
        if (this.currentTab === 'alerts') {
            this.loadAlerts();
        }
        
        // Update dashboard statistics
        if (this.currentTab === 'dashboard') {
            this.loadDashboardData();
        }
        
        // Play sound if enabled
        if (document.getElementById('soundAlerts').checked) {
            this.playAlertSound();
        }
        
        // Show desktop notification if enabled
        if (document.getElementById('desktopNotifications').checked) {
            this.showDesktopNotification(data);
        }
    }
    
    updateConnectionStatus(connected) {
        const statusIndicator = document.getElementById('connectionStatus');
        const statusText = document.getElementById('connectionText');
        
        if (connected) {
            statusIndicator.className = 'status-indicator status-online';
            statusText.textContent = 'Connected';
        } else {
            statusIndicator.className = 'status-indicator status-offline';
            statusText.textContent = 'Disconnected';
        }
    }
    
    startAutoRefresh() {
        // Refresh data every 30 seconds
        this.refreshInterval = setInterval(() => {
            if (this.currentTab === 'dashboard') {
                this.loadDashboardData();
            }
        }, 30000);
    }
    
    // Utility functions
    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
    
    formatTime(timestamp) {
        const date = new Date(timestamp);
        return date.toLocaleString();
    }
    
    getRiskClass(riskScore) {
        if (riskScore >= 0.7) return 'high-risk';
        if (riskScore >= 0.4) return 'medium-risk';
        return 'low-risk';
    }
    
    getRiskBadge(riskScore) {
        const percentage = (riskScore * 100).toFixed(1);
        let badgeClass = 'bg-success';
        
        if (riskScore >= 0.7) badgeClass = 'bg-danger';
        else if (riskScore >= 0.4) badgeClass = 'bg-warning';
        
        return `<span class="badge ${badgeClass}">${percentage}%</span>`;
    }
    
    getSentimentClass(sentimentScore) {
        if (sentimentScore > 0.1) return 'sentiment-positive';
        if (sentimentScore < -0.1) return 'sentiment-negative';
        return 'sentiment-neutral';
    }
    
    getSeverityClass(severity) {
        const severityMap = {
            'low': 'success',
            'medium': 'warning',
            'high': 'danger',
            'critical': 'dark'
        };
        return severityMap[severity] || 'secondary';
    }
    
    showNotification(message, type = 'info') {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = `alert alert-${type === 'error' ? 'danger' : type} alert-dismissible fade show position-fixed`;
        notification.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
        notification.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        
        document.body.appendChild(notification);
        
        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (notification.parentNode) {
                notification.remove();
            }
        }, 5000);
    }
    
    playAlertSound() {
        // Create and play alert sound
        const audio = new Audio('data:audio/wav;base64,UklGRnoGAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQoGAACBhYqFbF1fdJivrJBhNjVgodDbq2EcBj+a2/LDciUFLIHO8tiJNwgZaLvt559NEAxQp+PwtmMcBjiR1/LMeSwFJHfH8N2QQAoUXrTp66hVFApGn+DyvmwhBSuBzvLZiTYIG2m98OScTgwOUarm7blmGgU7k9n1unEiBC13yO/eizEIHWq+8+OWT');
        audio.play().catch(() => {
            // Ignore errors if audio can't play
        });
    }
    
    showDesktopNotification(alertData) {
        if ('Notification' in window) {
            if (Notification.permission === 'granted') {
                new Notification(`Chat Monitor Alert`, {
                    body: `${alertData.severity.toUpperCase()}: ${alertData.message}`,
                    icon: '/static/favicon.ico'
                });
            } else if (Notification.permission !== 'denied') {
                Notification.requestPermission().then(permission => {
                    if (permission === 'granted') {
                        new Notification(`Chat Monitor Alert`, {
                            body: `${alertData.severity.toUpperCase()}: ${alertData.message}`,
                            icon: '/static/favicon.ico'
                        });
                    }
                });
            }
        }
    }
}

// Global functions for HTML onclick handlers
function sendTestMessage() {
    chatMonitor.sendTestMessage();
}

function setTestMessage(message) {
    chatMonitor.setTestMessage(message);
}

function loadPresetMessages() {
    chatMonitor.loadPresetMessages();
}

function loadMessages() {
    chatMonitor.loadMessages();
}

function loadAlerts() {
    chatMonitor.loadAlerts();
}

// Initialize the application when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.chatMonitor = new ChatMonitor();
    
    // Request notification permission on load
    if ('Notification' in window && Notification.permission === 'default') {
        Notification.requestPermission();
    }
});