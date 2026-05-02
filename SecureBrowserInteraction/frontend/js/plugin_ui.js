class DevOpsSecurityTester {
    constructor() {
        this.currentTab = null;
        this.isAnalyzing = false;
        this.lastAnalysis = null;
        this.init();
    }

    async init() {
        try {
            // Get current tab
            const tabs = await chrome.tabs.query({ currentWindow: true, active: true });
            this.currentTab = tabs[0];

            if (this.currentTab && this.currentTab.url) {
                // Skip chrome:// and extension URLs
                if (this.currentTab.url.startsWith('chrome://') ||
                    this.currentTab.url.startsWith('chrome-extension://') ||
                    this.currentTab.url.startsWith('file://')) {
                    this.showError("Cannot analyze Chrome system pages");
                    return;
                }

                this.startAnalysis();
            } else {
                this.showError("No active tab found");
            }

            // Setup refresh button
            document.getElementById('refresh-btn').addEventListener('click', () => {
                this.startAnalysis();
            });

        } catch (error) {
            console.error('Initialization error:', error);
            this.showError("Failed to initialize extension");
        }
    }

    async startAnalysis() {
        if (this.isAnalyzing) return;

        this.isAnalyzing = true;
        this.showLoading();

        try {
            // Update connection status
            this.updateConnectionStatus('loading');

            // Make API call to Flask backend
            const response = await this.analyzeUrl(this.currentTab.url);

            if (response.success) {
                this.lastAnalysis = response.data;
                this.displayResults(response.data);
                this.updateConnectionStatus('online');
            } else {
                throw new Error(response.error || 'Analysis failed');
            }

        } catch (error) {
            console.error('Analysis error:', error);
            this.showError("Failed to analyze website. Make sure the backend server is running.");
            this.updateConnectionStatus('offline');
        } finally {
            this.isAnalyzing = false;
        }
    }

    async analyzeUrl(url) {
        try {
            const response = await fetch('http://127.0.0.1:5002/api/scan-url', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ url: url })
            });

            if (!response.ok) {
                throw new Error(`HTTP ${response.status}`);
            }

            const data = await response.json();
            return { success: true, data: data };

        } catch (error) {
            console.error('API call failed:', error);
            return { success: false, error: error.message };
        }
    }

    showLoading() {
        // Update circle
        const circle = document.getElementById('risk-circle');
        circle.className = 'risk-circle loading';

        // Update percentage with animation
        const percentage = document.getElementById('risk-percentage');
        percentage.textContent = '--';

        // Update label and message
        document.getElementById('risk-label').textContent = 'Analyzing...';
        document.getElementById('risk-message').className = 'risk-message loading';
        document.getElementById('risk-message').innerHTML = '<i class="fas fa-shield-alt"></i> Scanning website for threats...';

        // Clear features
        document.getElementById('features-list').innerHTML = `
            <div style="text-align: center; color: #666; padding: 20px;">
                <i class="fas fa-search"></i><br>
                Analyzing security features...
            </div>
        `;
    }

    displayResults(data) {
        const risk = data.risk || 'LOW';
        const action = data.action || 'ALLOW';

        // Calculate risk score (inverse of typical scoring - higher is safer)
        let riskScore = 85; // Default safe score
        if (risk === 'MEDIUM') riskScore = 65;
        if (risk === 'HIGH') riskScore = 25;
        if (action === 'BLOCK') riskScore = 10;

        // Animate percentage counter
        this.animatePercentage(riskScore);

        // Update circle color and remove loading animation
        const circle = document.getElementById('risk-circle');
        if (riskScore >= 70) {
            circle.className = 'risk-circle safe';
        } else if (riskScore >= 40) {
            circle.className = 'risk-circle warning';
        } else {
            circle.className = 'risk-circle danger';
        }

        // Update label
        let label = 'Safe';
        if (riskScore < 40) label = 'High Risk';
        else if (riskScore < 70) label = 'Medium Risk';
        document.getElementById('risk-label').textContent = label;

        // Update message
        const messageEl = document.getElementById('risk-message');
        let messageClass = 'safe';
        let messageText = '<i class="fas fa-check-circle"></i> This website appears safe';
        let icon = 'check-circle';

        if (riskScore < 40) {
            messageClass = 'danger';
            messageText = '<i class="fas fa-exclamation-triangle"></i> High security risk detected!';
            icon = 'exclamation-triangle';
        } else if (riskScore < 70) {
            messageClass = 'warning';
            messageText = '<i class="fas fa-exclamation-circle"></i> Medium security risk detected';
            icon = 'exclamation-circle';
        }

        messageEl.className = `risk-message ${messageClass}`;
        messageEl.innerHTML = messageText;

        // Display security features
        this.displaySecurityFeatures(risk, riskScore);
    }

    animatePercentage(targetScore) {
        const percentageEl = document.getElementById('risk-percentage');
        let currentScore = 0;
        const increment = targetScore / 20; // 20 steps for smooth animation
        let step = 0;

        const animate = () => {
            step++;
            currentScore += increment;
            if (currentScore >= targetScore) {
                currentScore = targetScore;
                percentageEl.textContent = Math.round(currentScore);
                return;
            }

            percentageEl.textContent = Math.round(currentScore);

            // Color transition during animation
            const progress = currentScore / 100;
            if (progress >= 0.7) {
                percentageEl.style.color = '#00ff88';
            } else if (progress >= 0.4) {
                percentageEl.style.color = '#ffaa00';
            } else {
                percentageEl.style.color = '#ff4444';
            }

            setTimeout(animate, 50);
        };

        animate();
    }

    displaySecurityFeatures(risk, riskScore) {
        const featuresList = document.getElementById('features-list');

        // Mock security features based on risk level (in real implementation, this would come from API)
        const features = [
            { name: 'HTTPS Encryption', value: riskScore > 30 ? 'SECURE' : 'INSECURE', safe: riskScore > 30 },
            { name: 'Domain Reputation', value: riskScore > 50 ? 'GOOD' : 'POOR', safe: riskScore > 50 },
            { name: 'URL Structure', value: riskScore > 40 ? 'NORMAL' : 'SUSPICIOUS', safe: riskScore > 40 },
            { name: 'Content Analysis', value: riskScore > 60 ? 'SAFE' : 'RISKY', safe: riskScore > 60 },
            { name: 'IP Address Check', value: risk === 'HIGH' && riskScore < 30 ? 'DETECTED' : 'CLEAN', safe: !(risk === 'HIGH' && riskScore < 30) },
            { name: 'Malware Patterns', value: riskScore > 45 ? 'NONE' : 'DETECTED', safe: riskScore > 45 }
        ];

        featuresList.innerHTML = features.map(feature => `
            <div class="feature-item ${feature.safe ? 'safe' : riskScore < 40 ? 'danger' : 'warning'}">
                <span class="feature-name">${feature.name}</span>
                <span class="feature-value ${feature.safe ? 'safe' : riskScore < 40 ? 'danger' : 'warning'}">${feature.value}</span>
            </div>
        `).join('');
    }

    updateConnectionStatus(status) {
        const indicator = document.getElementById('connection-status');
        indicator.className = 'status-indicator';

        if (status === 'online') {
            indicator.classList.add('status-online');
        } else if (status === 'loading') {
            indicator.classList.add('status-loading');
        } else {
            indicator.classList.add('status-offline');
        }
    }

    showError(message) {
        const circle = document.getElementById('risk-circle');
        const percentage = document.getElementById('risk-percentage');
        const label = document.getElementById('risk-label');
        const messageEl = document.getElementById('risk-message');

        circle.className = 'risk-circle danger';
        percentage.textContent = 'ERR';
        percentage.style.color = '#ff4444';
        label.textContent = 'Error';
        messageEl.className = 'risk-message danger';
        messageEl.innerHTML = `<i class="fas fa-exclamation-triangle"></i> ${message}`;

        document.getElementById('features-list').innerHTML = `
            <div style="text-align: center; color: #666; padding: 20px;">
                <i class="fas fa-times-circle"></i><br>
                Unable to analyze website
            </div>
        `;
    }
}

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new DevOpsSecurityTester();
});

