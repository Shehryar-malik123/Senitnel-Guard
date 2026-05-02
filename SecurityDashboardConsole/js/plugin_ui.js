/**
 * Security Dashboard Console Controller
 * Manages all dashboard interactions, navigation, and notifications
 */

class DashboardController {
    constructor() {
        this.currentSection = 'dashboard';
        this.threats = [];
        this.filters = {
            type: 'all',
            dateFrom: null,
            dateTo: null
        };
        this.settings = {
            realtimeScanning: true,
            emailProtection: true,
            malwareDetection: true,
            phishingProtection: true,
            alertLevel: 'all',
            desktopNotifications: true,
            emailAlerts: false
        };
        this.initializeEventListeners();
        this.loadSettings();
        // Fetch combined logs for dashboard summary and recent activity
        this.fetchDashboardLogs();
    }

    // Persist dashboard filter checkboxes to localStorage
    saveDashboardFilters() {
        try {
            const obj = {
                filterEmail: document.getElementById('filterEmail')?.checked,
                filterURL: document.getElementById('filterURL')?.checked,
                filterMalware: document.getElementById('filterMalware')?.checked,
                filterFrom: document.getElementById('filterFrom')?.value || '',
                filterTo: document.getElementById('filterTo')?.value || ''
            };
            localStorage.setItem('dashboardFilters_v1', JSON.stringify(obj));
        } catch (e) { console.warn('Failed to save dashboard filters', e); }
    }

    loadDashboardFilters() {
        try {
            const raw = localStorage.getItem('dashboardFilters_v1');
            if (!raw) return;
            const obj = JSON.parse(raw);
            if (obj.filterEmail !== undefined) document.getElementById('filterEmail').checked = !!obj.filterEmail;
            if (obj.filterURL !== undefined) document.getElementById('filterURL').checked = !!obj.filterURL;
            if (obj.filterMalware !== undefined) document.getElementById('filterMalware').checked = !!obj.filterMalware;
            if (obj.filterFrom !== undefined) document.getElementById('filterFrom').value = obj.filterFrom || '';
            if (obj.filterTo !== undefined) document.getElementById('filterTo').value = obj.filterTo || '';
        } catch (e) { console.warn('Failed to load dashboard filters', e); }
    }

    /**
     * Initialize all event listeners for dashboard interactions
     */
    initializeEventListeners() {
        // Navigation links
        document.querySelectorAll('.nav-link').forEach(link => {
            link.addEventListener('click', (e) => this.handleNavigation(e));
        });

        // Filter buttons
        document.querySelectorAll('.filter-btn').forEach(btn => {
            btn.addEventListener('click', (e) => this.handleFilter(e));
        });
        
        // New: Apply / Clear filter controls
        const applyBtn = document.getElementById('applyFiltersBtn');
        const clearBtn = document.getElementById('clearFiltersBtn');
        if (applyBtn) applyBtn.addEventListener('click', () => this.applyFilters());
        if (clearBtn) clearBtn.addEventListener('click', () => this.clearFilters());
        // Action buttons in threat list
        document.querySelectorAll('.btn-quarantine').forEach(btn => {
            btn.addEventListener('click', (e) => this.handleQuarantine(e));
        });

        document.querySelectorAll('.btn-block').forEach(btn => {
            btn.addEventListener('click', (e) => this.handleBlock(e));
        });

        document.querySelectorAll('.btn-review').forEach(btn => {
            btn.addEventListener('click', (e) => this.handleReview(e));
        });

        document.querySelectorAll('.btn-whitelist').forEach(btn => {
            btn.addEventListener('click', (e) => this.handleWhitelist(e));
        });

        // Settings toggles
        document.querySelectorAll('.settings-group input[type="checkbox"]').forEach(checkbox => {
            checkbox.addEventListener('change', (e) => this.handleSettingChange(e));
        });

        document.querySelectorAll('.settings-group select').forEach(select => {
            select.addEventListener('change', (e) => this.handleSettingChange(e));
        });

        // Settings buttons
        document.querySelector('.btn-logout').addEventListener('click', () => this.handleLogout());
        
        const saveBtn = document.querySelector('.settings-actions .btn-primary');
        const resetBtn = document.querySelector('.settings-actions .btn-secondary');
        
        if (saveBtn) saveBtn.addEventListener('click', () => this.saveSettings());
        if (resetBtn) resetBtn.addEventListener('click', () => this.resetSettings());

        // Menu toggle for mobile
        const menuToggle = document.getElementById('menuToggle');
        if (menuToggle) {
            menuToggle.addEventListener('click', () => this.toggleSidebar());
        }

        // Close sidebar on link click in mobile
        document.querySelectorAll('.nav-link').forEach(link => {
            link.addEventListener('click', () => {
                const sidebar = document.querySelector('.sidebar');
                if (window.innerWidth <= 768 && sidebar.classList.contains('active')) {
                    this.toggleSidebar();
                }
            });
        });
    }

    /**
     * Handle navigation between sections
     */
    handleNavigation(event) {
        event.preventDefault();
        const target = event.currentTarget;
        const sectionId = target.getAttribute('data-section');

        // Remove active class from all links and sections
        document.querySelectorAll('.nav-link').forEach(link => link.classList.remove('active'));
        document.querySelectorAll('.content-section').forEach(section => section.classList.remove('active'));

        // Add active class to clicked link and corresponding section
        target.classList.add('active');
        document.getElementById(sectionId).classList.add('active');

        // Update page title
        const titles = {
            'dashboard': 'Dashboard',
            'threats': 'Threats Management',
            'analysis': 'Analysis & Reports',
            'settings': 'Security Settings'
        };
        document.getElementById('pageTitle').textContent = titles[sectionId] || 'Dashboard';

        this.currentSection = sectionId;
        this.showNotification(`Navigated to ${titles[sectionId]}`, 'info');
    }

    /**
     * Handle threat filtering
     */
    handleFilter(event) {
        const filterType = event.currentTarget.textContent.toLowerCase();
        
        // Update active filter button
        document.querySelectorAll('.filter-btn').forEach(btn => btn.classList.remove('active'));
        event.currentTarget.classList.add('active');

        // Apply filter logic
        const rows = document.querySelectorAll('.threats-table tbody tr');
        rows.forEach(row => {
            let show = true;
            if (filterType !== 'all') {
                const riskBadge = row.querySelector('.risk-badge');
                if (riskBadge) {
                    const riskLevel = riskBadge.textContent.toLowerCase();
                    if (filterType === 'critical') {
                        show = riskLevel === 'critical';
                    } else if (filterType === 'warnings') {
                        show = riskLevel === 'high' || riskLevel === 'medium';
                    } else if (filterType === 'safe') {
                        show = riskLevel === 'low' || riskLevel === 'safe';
                    }
                }
            }
            row.style.display = show ? '' : 'none';
        });

        this.showNotification(`Filter applied: ${filterType}`, 'info');
    }

    /**
     * Apply composite filters (type checkboxes + date range + severity)
     */
    applyFilters() {
        // Build query params
        const types = [];
        if (document.getElementById('filterEmail')?.checked) types.push('email');
        if (document.getElementById('filterURL')?.checked) types.push('url');
        if (document.getElementById('filterMalware')?.checked) types.push('malware');

        const fromVal = document.getElementById('filterFrom')?.value;
        const toVal = document.getElementById('filterTo')?.value;
        const activeSeverityBtn = document.querySelector('.filters-severity .filter-btn.active');
        const severityFilter = activeSeverityBtn ? activeSeverityBtn.textContent.toLowerCase() : 'all';

        const params = new URLSearchParams();
        if (types.length) params.set('types', types.join(','));
        if (fromVal) params.set('from', fromVal);
        if (toVal) params.set('to', toVal);
        if (severityFilter) params.set('severity', severityFilter);

        // Fetch filtered logs from server and render
        fetch(`/api/logs?${params.toString()}`, {credentials: 'same-origin'})
            .then(resp => resp.json())
            .then(data => {
                if (data && data.logs) {
                    this.renderLogs(data.logs);
                    this.showNotification(`Filters applied (${data.count} results)`, 'info');
                } else {
                    this.showNotification('No logs returned', 'warning');
                }
            })
            .catch(err => {
                console.error('Error fetching logs:', err);
                this.showNotification('Error fetching logs (check console)', 'error');
            });
    }

    /**
     * Render logs into the threats table
     */
    renderLogs(logs) {
        const tbody = document.querySelector('.threats-table tbody');
        if (!tbody) return;
        tbody.innerHTML = '';
        logs.forEach(item => {
            const tr = document.createElement('tr');
            const typeBadge = `<span class="badge ${item.type}">${item.type.charAt(0).toUpperCase() + item.type.slice(1)}</span>`;
            const riskClass = item.risk === 'critical' ? 'critical' : (item.risk === 'high' || item.risk === 'medium' ? 'warning' : 'info');
            const riskLabel = item.risk.charAt(0).toUpperCase() + item.risk.slice(1);
            tr.innerHTML = `
                <td>${typeBadge}</td>
                <td>${item.source}</td>
                <td>${item.timestamp.replace('T', ' ')}</td>
                <td><span class="risk-badge ${riskClass}">${riskLabel}</span></td>
                <td>
                    <button class="btn-action btn-review" title="Review"><i class="fas fa-search"></i></button>
                </td>
            `;
            tbody.appendChild(tr);
        });
        // Reattach action listeners for new rows
        document.querySelectorAll('.btn-review').forEach(btn => btn.addEventListener('click', (e) => this.handleReview(e)));
        document.querySelectorAll('.btn-quarantine').forEach(btn => btn.addEventListener('click', (e) => this.handleQuarantine(e)));
        document.querySelectorAll('.btn-block').forEach(btn => btn.addEventListener('click', (e) => this.handleBlock(e)));
        document.querySelectorAll('.btn-whitelist').forEach(btn => btn.addEventListener('click', (e) => this.handleWhitelist(e)));
    }

    /**
     * Clear filter controls and show all rows
     */
    clearFilters() {
        const email = document.getElementById('filterEmail');
        const url = document.getElementById('filterURL');
        const malware = document.getElementById('filterMalware');
        const from = document.getElementById('filterFrom');
        const to = document.getElementById('filterTo');
        if (email) email.checked = true;
        if (url) url.checked = true;
        if (malware) malware.checked = true;
        if (from) from.value = '';
        if (to) to.value = '';

        // Reset severity buttons to All
        document.querySelectorAll('.filters-severity .filter-btn').forEach(btn => btn.classList.remove('active'));
        const allBtn = document.querySelector('.filters-severity .filter-btn');
        if (allBtn) allBtn.classList.add('active');

        // Show all rows
        document.querySelectorAll('.threats-table tbody tr').forEach(r => r.style.display = '');
        this.showNotification('Filters cleared', 'info');
    }

    /**
     * Handle quarantine action
     */
    handleQuarantine(event) {
        const row = event.currentTarget.closest('tr');
        const filename = row.querySelector('td:nth-child(2)').textContent;
        
        this.showNotification(`File "${filename}" quarantined successfully`, 'success');
        row.style.opacity = '0.5';
        event.currentTarget.disabled = true;
    }

    /**
     * Handle block action
     */
    handleBlock(event) {
        const row = event.currentTarget.closest('tr');
        const url = row.querySelector('td:nth-child(2)').textContent;
        
        this.showNotification(`URL "${url}" has been blocked`, 'success');
        row.style.opacity = '0.5';
        event.currentTarget.disabled = true;
    }

    /**
     * Handle review action
     */
    handleReview(event) {
        const row = event.currentTarget.closest('tr');
        const source = row.querySelector('td:nth-child(2)').textContent;
        
        this.showNotification(`Reviewing: ${source}`, 'info');
    }

    /**
     * Handle whitelist action
     */
    handleWhitelist(event) {
        const row = event.currentTarget.closest('tr');
        const source = row.querySelector('td:nth-child(2)').textContent;
        
        this.showNotification(`"${source}" added to whitelist`, 'success');
        row.style.opacity = '0.5';
    }

    /**
     * Handle setting changes
     */
    handleSettingChange(event) {
        const target = event.currentTarget;
        const settingName = target.getAttribute('name') || target.parentElement.textContent.trim();
        
        if (target.type === 'checkbox') {
            this.settings[settingName.replace(/\s+/g, '')] = target.checked;
        } else {
            this.settings[settingName.replace(/\s+/g, '')] = target.value;
        }
    }

    /**
     * Save settings to localStorage
     */
    saveSettings() {
        localStorage.setItem('dashboardSettings', JSON.stringify(this.settings));
        this.showNotification('Settings saved successfully', 'success');
    }

    /**
     * Load settings from localStorage
     */
    loadSettings() {
        const saved = localStorage.getItem('dashboardSettings');
        if (saved) {
            this.settings = JSON.parse(saved);
            this.applySettings();
        }
    }

    /**
     * Apply loaded settings to UI
     */
    applySettings() {
        Object.keys(this.settings).forEach(key => {
            const checkbox = document.querySelector(`input[name="${key}"]`);
            const select = document.querySelector(`select[name="${key}"]`);
            
            if (checkbox) {
                checkbox.checked = this.settings[key];
            }
            if (select) {
                select.value = this.settings[key];
            }
        });
    }

    /**
     * Reset settings to default
     */
    resetSettings() {
        this.settings = {
            realtimeScanning: true,
            emailProtection: true,
            malwareDetection: true,
            phishingProtection: true,
            alertLevel: 'all',
            desktopNotifications: true,
            emailAlerts: false
        };
        this.applySettings();
        localStorage.removeItem('dashboardSettings');
        this.showNotification('Settings reset to default', 'info');
    }

    /**
     * Handle logout
     */
    handleLogout() {
        if (confirm('Are you sure you want to logout?')) {
            this.showNotification('Logging out...', 'info');
            // Simulate logout delay, then redirect
            setTimeout(() => {
                window.location.href = '/logout';
            }, 1500);
        }
    }

    /**
     * Toggle sidebar for mobile
     */
    toggleSidebar() {
        const sidebar = document.querySelector('.sidebar');
        sidebar.classList.toggle('active');
    }

    /**
     * Show notification toast
     */
    showNotification(message, type = 'info') {
        // Create toast element
        const toast = document.createElement('div');
        toast.className = `notification-toast toast-${type}`;
        toast.textContent = message;
        
        // Add to document
        document.body.appendChild(toast);
        
        // Trigger animation
        setTimeout(() => toast.classList.add('show'), 10);
        
        // Remove after 4 seconds
        setTimeout(() => {
            toast.classList.remove('show');
            setTimeout(() => toast.remove(), 300);
        }, 4000);
    }

    /**
     * Update real-time data (simulated)
     */
    updateRealTimeData() {
        setInterval(() => {
            const randomThreat = Math.random();
            if (randomThreat > 0.98) {
                const threats = ['Malware detected', 'Phishing attempt blocked', 'Suspicious activity'];
                const randomIndex = Math.floor(Math.random() * threats.length);
                this.showNotification(threats[randomIndex], 'warning');
            }
        }, 15000); // Check every 15 seconds
    }

    /**
     * Fetch recent combined logs (email, url, malware) for dashboard
     */
    fetchDashboardLogs() {
        const params = new URLSearchParams({ types: 'email,url,malware', severity: 'all' });
        // load saved filters (if any) before fetching
        try { this.loadDashboardFilters(); } catch(e){}

        // show spinner if present
        const spinner = document.getElementById('filters-spinner');
        if (spinner) spinner.style.display = 'block';

        fetch(`/api/logs?${params.toString()}`, { credentials: 'same-origin' })
            .then(resp => {
                if (!resp.ok) {
                    // try public demo endpoint as fallback
                    console.warn('/api/logs returned', resp.status, 'trying /api/logs/public');
                    return fetch(`/api/logs/public?${params.toString()}`);
                }
                return resp;
            })
            .then(resp => resp.json())
            .then(data => {
                if (data && data.logs) {
                    // Keep local copy
                    this.threats = data.logs;
                    // Update recent activity list (limit to 6)
                    this.renderDashboardActivities(data.logs.slice(0, 6));
                    // Update stat cards on dashboard
                    this.updateStatCards(data.logs);
                }
            })
            .catch(err => console.error('Error fetching dashboard logs:', err))
            .finally(() => { if (spinner) spinner.style.display = 'none'; });
    }

    /**
     * Render logs into the Dashboard Recent Activity list
     */
    renderDashboardActivities(logs) {
        const container = document.querySelector('.activity-list');
        if (!container) return;
        container.innerHTML = '';
        logs.forEach(item => {
            const cls = item.type === 'malware' ? 'critical' : (item.type === 'url' ? 'warning' : 'info');
            const icon = item.type === 'malware' ? '<i class="fas fa-virus"></i>' : (item.type === 'url' ? '<i class="fas fa-link"></i>' : '<i class="fas fa-envelope"></i>');
            const title = item.type === 'malware' ? 'Malware Detected' : (item.type === 'url' ? 'Suspicious URL' : 'Suspicious Email');
            const desc = item.source || '';
            const time = (item.timestamp || '').replace('T', ' ');

            const el = document.createElement('div');
            el.className = `activity-item ${cls}`;
            el.innerHTML = `
                <div class="activity-icon">${icon}</div>
                <div class="activity-details">
                    <p class="activity-title">${title}</p>
                    <p class="activity-desc">${desc}</p>
                    <p class="activity-time">${time}</p>
                </div>
                <div class="activity-action">
                    <button class="btn-small btn-info btn-review">Review</button>
                </div>
            `;
            container.appendChild(el);
        });
        // attach review handlers
        container.querySelectorAll('.btn-review').forEach(btn => btn.addEventListener('click', (e) => this.handleReview(e)));
    }

    /**
     * Update dashboard stat cards from aggregated logs
     */
    updateStatCards(logs) {
        if (!Array.isArray(logs)) return;
        const criticalCount = logs.filter(l => (l.risk || '').toLowerCase() === 'critical').length;
        const warningCount = logs.filter(l => ['high', 'medium'].includes((l.risk || '').toLowerCase())).length;
        const safeCount = logs.filter(l => ['low', 'safe'].includes((l.risk || '').toLowerCase())).length;
        const blockedUrls = logs.filter(l => (l.type || '').toLowerCase() === 'url').length;

        const criticalEl = document.querySelector('.stat-card.critical .stat-value');
        const warningEl = document.querySelector('.stat-card.warning .stat-value');
        const safeEl = document.querySelector('.stat-card.safe .stat-value');
        const blockedEl = document.querySelector('.stat-card.info .stat-value');

        if (criticalEl) criticalEl.textContent = criticalCount;
        if (warningEl) warningEl.textContent = warningCount;
        if (safeEl) safeEl.textContent = safeCount;
        if (blockedEl) blockedEl.textContent = blockedUrls;
    }
}

/**
 * Add toast notification styles dynamically if not already present
 */
function addToastStyles() {
    if (!document.getElementById('toast-styles')) {
        const style = document.createElement('style');
        style.id = 'toast-styles';
        style.textContent = `
            .notification-toast {
                position: fixed;
                top: 20px;
                right: 20px;
                padding: 15px 20px;
                border-radius: 4px;
                color: white;
                font-size: 14px;
                z-index: 9999;
                opacity: 0;
                transform: translateX(400px);
                transition: all 0.3s ease;
                box-shadow: 0 4px 12px rgba(0,0,0,0.15);
            }

            .notification-toast.show {
                opacity: 1;
                transform: translateX(0);
            }

            .toast-success {
                background-color: #27ae60;
            }

            .toast-error {
                background-color: #e74c3c;
            }

            .toast-warning {
                background-color: #f39c12;
            }

            .toast-info {
                background-color: #3498db;
            }

            @media (max-width: 768px) {
                .notification-toast {
                    right: 10px;
                    left: 10px;
                    top: 10px;
                }
            }
        `;
        document.head.appendChild(style);
    }
}

// Initialize dashboard when DOM is ready
document.addEventListener('DOMContentLoaded', function() {
    addToastStyles();
    const dashboard = new DashboardController();
    
    // Optional: Start real-time update simulation
    // dashboard.updateRealTimeData();
    
    console.log('Security Dashboard Console initialized');
});
