// Background service worker for Manifest V3
// Uses chrome.tabs.onUpdated instead of webRequest for MV3 compliance
// Checks URLs after navigation starts and redirects if blocked

// Track URLs being processed to avoid duplicate checks
const processingUrls = new Set();

// Listen for tab updates (navigation events)
chrome.tabs.onUpdated.addListener(async (tabId, changeInfo, tab) => {
    // Only process when navigation is starting and we have a URL
    if (changeInfo.status !== 'loading' || !tab.url) {
        return;
    }

    const url = tab.url;

    // Skip if already processing this URL
    if (processingUrls.has(url)) {
        return;
    }

    // Skip chrome://, file://, and extension URLs
    if (url.startsWith('chrome://') ||
        url.startsWith('file://') ||
        url.startsWith('chrome-extension://')) {
        return;
    }

    processingUrls.add(url);

    try {
        console.log(`[Sentinel Guard] Checking URL: ${url}`);

        // Send to local backend for analysis
        const resp = await fetch('http://127.0.0.1:5002/api/scan-url', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ url: url })
        });

        if (!resp.ok) {
            console.warn(`[Sentinel Guard] Backend request failed: ${resp.status}`);
            processingUrls.delete(url);
            return;
        }

        const data = await resp.json();
        console.log(`[Sentinel Guard] Risk assessment for ${url}:`, data);

        // Handle BLOCK action - redirect to blocked page
        if (data && data.action === 'BLOCK') {
            const blockedUrl = chrome.runtime.getURL('blocked.html') + `?url=${encodeURIComponent(url)}&risk=${data.risk || 'HIGH'}`;
            console.log(`[Sentinel Guard] Blocking URL: ${url}, redirecting to: ${blockedUrl}`);

            try {
                await chrome.tabs.update(tabId, { url: blockedUrl });
            } catch (redirectError) {
                console.error('[Sentinel Guard] Failed to redirect tab:', redirectError);
            }
        }
        // Handle MEDIUM risk - inject warning banner
        else if (data && data.risk === 'MEDIUM') {
            console.log(`[Sentinel Guard] Medium risk detected for: ${url}, injecting banner`);

            try {
                // Wait a bit for the page to load, then inject banner
                setTimeout(async () => {
                    try {
                        await chrome.scripting.executeScript({
                            target: { tabId: tabId },
                            func: injectWarningBanner,
                            args: [data.risk, url]
                        });
                    } catch (scriptError) {
                        console.warn('[Sentinel Guard] Failed to inject warning banner:', scriptError);
                    }
                }, 1000);
            } catch (e) {
                console.warn('[Sentinel Guard] Failed to send message to tab:', e);
            }
        } else {
            console.log(`[Sentinel Guard] URL allowed: ${url} (risk: ${data.risk || 'LOW'})`);
        }

    } catch (error) {
        console.error('[Sentinel Guard] Error processing URL:', error);
    } finally {
        // Clean up processing set
        processingUrls.delete(url);
    }
});

// Function to inject warning banner (executed in page context)
function injectWarningBanner(riskLevel, url) {
    // Only inject if banner doesn't already exist
    if (document.getElementById('sentinelguard-banner')) {
        return;
    }

    const banner = document.createElement('div');
    banner.id = 'sentinelguard-banner';
    banner.innerHTML = `
        <div style="
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            background: linear-gradient(90deg, #ff6b35, #f7931e);
            color: white;
            padding: 12px 20px;
            font-family: Arial, sans-serif;
            font-size: 14px;
            z-index: 10000;
            box-shadow: 0 2px 10px rgba(0,0,0,0.3);
            display: flex;
            justify-content: space-between;
            align-items: center;
        ">
            <div style="display: flex; align-items: center;">
                <span style="font-weight: bold; margin-right: 10px;">⚠️ Sentinel Guard Warning</span>
                <span>This website has been flagged as potentially suspicious (${riskLevel} risk)</span>
            </div>
            <button onclick="this.parentElement.parentElement.remove()"
                    style="
                        background: rgba(255,255,255,0.2);
                        border: 1px solid white;
                        color: white;
                        padding: 4px 8px;
                        border-radius: 4px;
                        cursor: pointer;
                        font-size: 12px;
                    ">
                Dismiss
            </button>
        </div>
    `;

    document.body.insertBefore(banner, document.body.firstChild);

    // Auto-hide after 10 seconds
    setTimeout(() => {
        if (banner.parentElement) {
            banner.remove();
        }
    }, 10000);
}

// Handle extension installation/update
chrome.runtime.onInstalled.addListener((details) => {
    if (details.reason === 'install') {
        console.log('[Sentinel Guard] Extension installed successfully');
    } else if (details.reason === 'update') {
        console.log('[Sentinel Guard] Extension updated');
    }
});

// Clean up processing URLs periodically
setInterval(() => {
    if (processingUrls.size > 100) {
        console.log('[Sentinel Guard] Clearing processing URLs cache');
        processingUrls.clear();
    }
}, 30000); // Clean up every 30 seconds

// ============= EMAIL SCANNING FUNCTIONALITY =============

// Listen for messages from content script (emails, etc.)
chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
    // Handle email capture from content script
    if (message.action === 'captureEmails' && message.emails) {
        console.log('[Sentinel Guard] Received emails to scan:', message.emails.length);
        
        // Process each email
        message.emails.forEach(async (email) => {
            try {
                await scanEmail(email);
            } catch (error) {
                console.error('[Sentinel Guard] Error scanning email:', error);
            }
        });
        
        // Return immediately (async processing)
        sendResponse({ status: 'processing', count: message.emails.length });
        return true; // Keep message channel open for async response
    }
    
    // Handle single email scan request
    if (message.action === 'scanEmail' && message.email) {
        scanEmail(message.email)
            .then(result => sendResponse({ status: 'success', result }))
            .catch(error => sendResponse({ status: 'error', error: error.message }));
        return true; // Keep message channel open for async response
    }
});

/**
 * Scan an email using the backend API
 * @param {Object} email - Email object with {sender, subject, snippet, date} or {from, subject, email}
 */
async function scanEmail(email) {
    try {
        // Normalize email data format
        const emailFrom = email.from || email.sender || 'Unknown';
        const emailSubject = email.subject || 'No Subject';
        const emailContent = email.email || email.snippet || email.body || '';
        
        console.log(`[Sentinel Guard] Scanning email from: ${emailFrom}, subject: ${emailSubject}`);
        
        // Call the backend API to scan the email
        const response = await fetch('http://127.0.0.1:5002/api/scan-email', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                from: emailFrom,
                subject: emailSubject,
                email: emailContent
            })
        });
        
        if (!response.ok) {
            throw new Error(`Backend responded with status ${response.status}`);
        }
        
        const data = await response.json();
        console.log(`[Sentinel Guard] Email scan result:`, data);
        
        // Handle high-risk emails - show notification
        if (data.risk === 'HIGH' || data.action === 'BLOCK') {
            // Show browser notification
            chrome.notifications.create({
                type: 'basic',
                iconUrl: chrome.runtime.getURL('icons/logo48.png'),
                title: '🚨 Phishing Email Detected!',
                message: `High-risk email from ${emailFrom}: ${emailSubject}`,
                priority: 2
            }).catch(err => console.log('Notification permission not granted:', err));
            
            // Also log to console
            console.warn(`[Sentinel Guard] ⚠️ HIGH RISK EMAIL: ${emailFrom} - ${emailSubject}`);
        } else if (data.risk === 'MEDIUM' || data.action === 'WARN') {
            // Show warning notification
            chrome.notifications.create({
                type: 'basic',
                iconUrl: chrome.runtime.getURL('icons/logo48.png'),
                title: '⚠️ Suspicious Email Detected',
                message: `Medium-risk email from ${emailFrom}: ${emailSubject}`,
                priority: 1
            }).catch(err => console.log('Notification permission not granted:', err));
        }
        
        return data;
        
    } catch (error) {
        console.error('[Sentinel Guard] Error scanning email:', error);
        throw error;
    }
}
