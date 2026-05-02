/**
 * Real-Time Threat Detection Client
 * Handles Socket.IO communication for live threat analysis
 */

class RealTimeThreatDetector {
    constructor() {
        this.socket = null;
        this.isConnected = false;
        this.monitoringActive = false;
        this.currentResults = [];
        this.maxResults = 100;
        this.init();
    }

    init() {
        // Initialize Socket.IO connection
        if (typeof io !== 'undefined') {
            this.socket = io();
            this.setupEventListeners();
            this.setupUI();
        } else {
            console.warn('Socket.IO not available - real-time features disabled');
            this.showOfflineMessage();
        }
    }

    setupEventListeners() {
        // Connection events
        this.socket.on('connect', () => {
            console.log('Connected to real-time threat detection service');
            this.isConnected = true;
            this.updateConnectionStatus(true);
        });

        this.socket.on('disconnect', () => {
            console.log('Disconnected from real-time threat detection service');
            this.isConnected = false;
            this.updateConnectionStatus(false);
        });

        // Threat analysis events
        this.socket.on('threat_analysis_result', (data) => {
            this.handleAnalysisResult(data);
        });

        this.socket.on('connection_status', (data) => {
            console.log('Server features:', data.features);
            this.updateFeaturesList(data.features);
        });

        // Monitoring events
        this.socket.on('monitoring_started', (data) => {
            this.monitoringActive = true;
            this.updateMonitoringStatus(data);
            this.showNotification('Monitoring started', 'success');
        });

        this.socket.on('monitoring_stopped', (data) => {
            this.monitoringActive = false;
            this.updateMonitoringStatus(data);
            this.showNotification('Monitoring stopped', 'info');
        });

        this.socket.on('monitoring_error', (data) => {
            console.error('Monitoring error:', data.error);
            this.showNotification(`Monitoring error: ${data.error}`, 'error');
        });

        // Cache stats
        this.socket.on('cache_stats', (data) => {
            this.updateCacheStats(data);
        });

        // Extension detection events
        this.socket.on('extension_detection', (data) => {
            this.handleExtensionDetection(data);
        });

        // Alert events
        this.socket.on('threat_alert', (data) => {
            this.handleNewAlert(data.alert);
            this.updateAlertCount(data.total_active);
        });

        this.socket.on('alerts_update', (data) => {
            this.updateAlertsDisplay(data);
        });

        this.socket.on('alert_resolved', (data) => {
            this.handleAlertResolved(data.alert_id, data.resolved_at);
        });

        this.socket.on('alerts_cleared', (data) => {
            this.handleAlertsCleared(data);
        });

        this.socket.on('alert_action_result', (data) => {
            this.handleAlertActionResult(data);
        });
    }

    setupUI() {
        // Create real-time analysis section
        this.createRealtimeUI();

        // Setup form handlers
        this.setupFormHandlers();

        // Setup monitoring controls
        this.setupMonitoringControls();
    }

    createRealtimeUI() {
        const realtimeSection = document.createElement('div');
        realtimeSection.id = 'realtime-section';
        realtimeSection.className = 'realtime-container';
        realtimeSection.innerHTML = `
            <div class="realtime-header">
                <h3><i class="fa fa-bolt"></i> Real-Time Threat Detection</h3>
                <div class="connection-status" id="connection-status">
                    <span class="status-indicator" id="status-indicator"></span>
                    <span id="status-text">Connecting...</span>
                </div>
            </div>

            <div class="realtime-controls">
                <div class="control-group">
                    <input type="text" id="realtime-input" placeholder="Enter URL or email to analyze..." class="form-control">
                    <select id="analysis-type" class="form-control">
                        <option value="url">URL Analysis</option>
                        <option value="email">Email Analysis</option>
                    </select>
                    <button id="analyze-btn" class="btn btn-primary">
                        <i class="fa fa-search"></i> Analyze
                    </button>
                </div>

                <div class="monitoring-controls">
                    <button id="start-monitoring-btn" class="btn btn-success">
                        <i class="fa fa-play"></i> Start Monitoring
                    </button>
                    <button id="stop-monitoring-btn" class="btn btn-danger" disabled>
                        <i class="fa fa-stop"></i> Stop Monitoring
                    </button>
                    <button id="clear-cache-btn" class="btn btn-warning">
                        <i class="fa fa-trash"></i> Clear Cache
                    </button>
                </div>
            </div>

            <div class="realtime-stats">
                <div class="stat-item">
                    <span class="stat-label">Cache Entries:</span>
                    <span class="stat-value" id="cache-count">0</span>
                </div>
                <div class="stat-item">
                    <span class="stat-label">Active Threads:</span>
                    <span class="stat-value" id="thread-count">0</span>
                </div>
                <div class="stat-item">
                    <span class="stat-label">Monitoring:</span>
                    <span class="stat-value" id="monitoring-status">Inactive</span>
                </div>
            </div>

            <div class="results-container">
                <h4>Analysis Results</h4>
                <div id="results-list" class="results-list"></div>
            </div>
        `;

        // Insert after the main dashboard content
        const mainContent = document.querySelector('.custom-container');
        if (mainContent) {
            mainContent.appendChild(realtimeSection);
        }
    }

    setupFormHandlers() {
        const analyzeBtn = document.getElementById('analyze-btn');
        const inputField = document.getElementById('realtime-input');

        if (analyzeBtn && inputField) {
            analyzeBtn.addEventListener('click', () => {
                this.analyzeInput();
            });

            inputField.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') {
                    this.analyzeInput();
                }
            });
        }
    }

    setupMonitoringControls() {
        const startBtn = document.getElementById('start-monitoring-btn');
        const stopBtn = document.getElementById('stop-monitoring-btn');
        const clearCacheBtn = document.getElementById('clear-cache-btn');

        if (startBtn) {
            startBtn.addEventListener('click', () => {
                this.startMonitoring();
            });
        }

        if (stopBtn) {
            stopBtn.addEventListener('click', () => {
                this.stopMonitoring();
            });
        }

        if (clearCacheBtn) {
            clearCacheBtn.addEventListener('click', () => {
                this.clearCache();
            });
        }
    }

    analyzeInput() {
        const input = document.getElementById('realtime-input').value.trim();
        const type = document.getElementById('analysis-type').value;

        if (!input) {
            this.showNotification('Please enter a URL or email to analyze', 'warning');
            return;
        }

        if (!this.isConnected) {
            this.showNotification('Not connected to real-time service', 'error');
            return;
        }

        // Send analysis request
        this.socket.emit('analyze_threat', {
            input: input,
            type: type
        });

        // Add loading indicator
        this.addResult({
            input: input,
            input_type: type,
            prediction: 'Analyzing...',
            confidence: 0,
            timestamp: new Date().toISOString(),
            loading: true
        });
    }

    startMonitoring() {
        const input = document.getElementById('realtime-input').value.trim();
        if (!input) {
            this.showNotification('Please enter URLs to monitor (one per line)', 'warning');
            return;
        }

        const urls = input.split('\n').map(url => url.trim()).filter(url => url);
        if (urls.length === 0) {
            this.showNotification('No valid URLs provided', 'warning');
            return;
        }

        this.socket.emit('start_monitoring', { urls: urls });
    }

    stopMonitoring() {
        this.socket.emit('stop_monitoring');
    }

    clearCache() {
        fetch('/api/realtime/cache/clear', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        })
        .then(response => response.json())
        .then(data => {
            if (data.status === 'success') {
                this.showNotification(data.message, 'success');
                this.updateCacheStats({ cache_entries: 0 });
            }
        })
        .catch(error => {
            console.error('Error clearing cache:', error);
        });
    }

    handleAnalysisResult(data) {
        if (data.type === 'error') {
            this.showNotification(`Analysis error: ${data.data.error}`, 'error');
            return;
        }

        this.addResult(data.data);

        // Remove loading indicator for this input
        if (data.data.loading) {
            setTimeout(() => {
                this.removeLoadingIndicator(data.data.input);
            }, 100);
        }
    }

    addResult(result) {
        this.currentResults.unshift(result);

        // Limit results
        if (this.currentResults.length > this.maxResults) {
            this.currentResults = this.currentResults.slice(0, this.maxResults);
        }

        this.updateResultsDisplay();
    }

    updateResultsDisplay() {
        const resultsList = document.getElementById('results-list');
        if (!resultsList) return;

        resultsList.innerHTML = '';

        this.currentResults.forEach(result => {
            const resultItem = this.createResultItem(result);
            resultsList.appendChild(resultItem);
        });
    }

    createResultItem(result) {
        const item = document.createElement('div');
        item.className = `result-item ${result.loading ? 'loading' : ''}`;

        const predictionClass = result.prediction === 'Phishing' ? 'danger' :
                               result.prediction === 'Safe' ? 'success' : 'warning';

        const confidencePercent = (result.confidence * 100).toFixed(1);

        item.innerHTML = `
            <div class="result-header">
                <span class="result-type">${result.input_type.toUpperCase()}</span>
                <span class="result-prediction status-${predictionClass}">${result.prediction}</span>
                <span class="result-time">${new Date(result.timestamp).toLocaleTimeString()}</span>
            </div>
            <div class="result-content">
                <div class="result-input">${result.input}</div>
                <div class="result-details">
                    <span class="confidence">Confidence: ${confidencePercent}%</span>
                    ${result.risk_score !== undefined ? `<span class="risk-score">Risk Score: ${(result.risk_score * 100).toFixed(1)}%</span>` : ''}
                </div>
            </div>
        `;

        return item;
    }

    removeLoadingIndicator(input) {
        this.currentResults = this.currentResults.filter(result =>
            !(result.loading && result.input === input)
        );
        this.updateResultsDisplay();
    }

    updateConnectionStatus(connected) {
        const indicator = document.getElementById('status-indicator');
        const text = document.getElementById('status-text');

        if (indicator && text) {
            indicator.className = `status-indicator ${connected ? 'connected' : 'disconnected'}`;
            text.textContent = connected ? 'Connected' : 'Disconnected';
        }
    }

    updateFeaturesList(features) {
        // Could add feature indicators here
        console.log('Available features:', features);
    }

    updateMonitoringStatus(data) {
        const statusElement = document.getElementById('monitoring-status');
        const startBtn = document.getElementById('start-monitoring-btn');
        const stopBtn = document.getElementById('stop-monitoring-btn');

        if (statusElement) {
            statusElement.textContent = data.status === 'active' ? 'Active' : 'Inactive';
            statusElement.className = `stat-value ${data.status === 'active' ? 'active' : ''}`;
        }

        if (startBtn && stopBtn) {
            startBtn.disabled = data.status === 'active';
            stopBtn.disabled = data.status !== 'active';
        }
    }

    updateCacheStats(data) {
        const cacheCount = document.getElementById('cache-count');
        const threadCount = document.getElementById('thread-count');

        if (cacheCount) cacheCount.textContent = data.cache_entries || 0;
        if (threadCount) threadCount.textContent = data.active_monitoring_threads || 0;
    }

    showNotification(message, type = 'info') {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;
        notification.innerHTML = `
            <i class="fa fa-${type === 'success' ? 'check' : type === 'error' ? 'exclamation' : 'info'}"></i>
            ${message}
        `;

        // Add to page
        document.body.appendChild(notification);

        // Auto-remove after 3 seconds
        setTimeout(() => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        }, 3000);
    }

    handleNewAlert(alert) {
        // Create alert notification
        this.showAlertNotification(alert);

        // Update alerts panel if it exists
        this.addAlertToPanel(alert);
    }

    showAlertNotification(alert) {
        const severity = alert.severity || 'medium';
        const severityClass = {
            'critical': 'alert-danger',
            'high': 'alert-danger',
            'medium': 'alert-warning',
            'low': 'alert-info'
        }[severity] || 'alert-warning';

        const icon = {
            'critical': 'fa-exclamation-triangle',
            'high': 'fa-exclamation-triangle',
            'medium': 'fa-exclamation-circle',
            'low': 'fa-info-circle'
        }[severity] || 'fa-info-circle';

        const notification = document.createElement('div');
        notification.className = `alert ${severityClass} alert-dismissible fade show alert-notification`;
        notification.innerHTML = `
            <i class="fa ${icon}"></i>
            <strong>${alert.title}</strong><br>
            <small>${alert.message}</small>
            <button type="button" class="close" data-dismiss="alert" aria-label="Close">
                <span aria-hidden="true">&times;</span>
            </button>
        `;

        // Add to alerts container or create one
        let alertsContainer = document.getElementById('alerts-container');
        if (!alertsContainer) {
            alertsContainer = document.createElement('div');
            alertsContainer.id = 'alerts-container';
            alertsContainer.className = 'alerts-container';

            const mainContent = document.querySelector('.custom-container');
            if (mainContent) {
                mainContent.insertBefore(alertsContainer, mainContent.firstChild);
            }
        }

        alertsContainer.insertBefore(notification, alertsContainer.firstChild);

        // Auto-dismiss after 10 seconds for non-critical alerts
        if (severity !== 'critical') {
            setTimeout(() => {
                if (notification.parentNode) {
                    $(notification).alert('close');
                }
            }, 10000);
        }
    }

    addAlertToPanel(alert) {
        // This would integrate with an alerts panel if implemented
        console.log('New alert:', alert);
    }

    updateAlertCount(count) {
        // Update any alert count badges
        const badges = document.querySelectorAll('.alert-count');
        badges.forEach(badge => {
            badge.textContent = count;
            badge.style.display = count > 0 ? 'inline' : 'none';
        });
    }

    updateAlertsDisplay(data) {
        // Update alerts panel with full data
        console.log('Alerts update:', data);
    }

    handleAlertResolved(alertId, resolvedAt) {
        this.showNotification(`Alert resolved`, 'success');

        // Update UI to reflect resolved alert
        const alertElement = document.querySelector(`[data-alert-id="${alertId}"]`);
        if (alertElement) {
            alertElement.classList.add('alert-resolved');
        }
    }

    handleAlertsCleared(data) {
        this.showNotification(`Cleared ${data.cleared_count} resolved alerts`, 'info');
        this.updateAlertCount(data.remaining_active);
    }

    handleExtensionDetection(data) {
        console.log('Extension detection received:', data);

        // Show notification for high-risk detections
        if (data.risk === 'high') {
            this.showNotification(`🚫 High-risk URL blocked: ${data.url}`, 'error');
        } else if (data.risk === 'medium') {
            this.showNotification(`⚠️ Suspicious URL detected: ${data.url}`, 'warning');
        }

        // Refresh the extension detections table
        if (typeof fetchExtensionDetections === 'function') {
            fetchExtensionDetections();
        }
    }

    handleAlertActionResult(data) {
        if (data.success) {
            this.showNotification(`Alert ${data.action} successful`, 'success');
        } else {
            this.showNotification(`Alert ${data.action} failed: ${data.error || 'Unknown error'}`, 'error');
        }
    }

    // Alert management methods
    getAlerts() {
        if (this.socket && this.socket.connected) {
            this.socket.emit('get_alerts');
        }
    }

    resolveAlert(alertId) {
        if (this.socket && this.socket.connected) {
            this.socket.emit('resolve_alert', { alert_id: alertId });
        }
    }

    clearResolvedAlerts() {
        if (this.socket && this.socket.connected) {
            this.socket.emit('clear_resolved_alerts');
        }
    }

    showOfflineMessage() {
        const offlineMessage = document.createElement('div');
        offlineMessage.className = 'offline-message';
        offlineMessage.innerHTML = `
            <div class="alert alert-warning">
                <i class="fa fa-exclamation-triangle"></i>
                Real-time threat detection is not available. Please install Socket.IO to enable live analysis.
            </div>
        `;

        const mainContent = document.querySelector('.custom-container');
        if (mainContent) {
            mainContent.insertBefore(offlineMessage, mainContent.firstChild);
        }
    }
}

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.realtimeDetector = new RealTimeThreatDetector();
});

// Export for global use
if (typeof module !== 'undefined' && module.exports) {
    module.exports = RealTimeThreatDetector;
}