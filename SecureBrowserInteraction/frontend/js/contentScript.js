// Client-side phishing detection for privacy-focused extension
// Inspired by GitHub repos: privacy-focused phishing detection with local ML

let emails = [];

// Extract features from current URL for phishing detection
function extractFeatures(url) {
    const result = {};

    try {
        const urlObj = new URL(url);
        const hostname = urlObj.hostname;
        const pathname = urlObj.pathname;
        const search = urlObj.search;

        // 1. IP Address check
        const ipPattern = /\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}/;
        result["IP Address"] = ipPattern.test(hostname) ? "1" : "-1";

        // 2. URL Length
        const length = url.length;
        if (length < 54) result["URL Length"] = "-1";
        else if (length <= 75) result["URL Length"] = "0";
        else result["URL Length"] = "1";

        // 3. Tiny URL
        const domainOnly = hostname.replace('www.', '');
        result["Tiny URL"] = domainOnly.length < 7 ? "1" : "-1";

        // 4. @ Symbol
        result["@ Symbol"] = url.includes('@') ? "1" : "-1";

        // 5. // Position
        const doubleSlashPos = url.indexOf('//');
        result["// Position"] = doubleSlashPos > 7 ? "1" : "-1";

        // 6. - Position
        const dashPos = url.indexOf('-');
        result["- Position"] = dashPos > 0 ? "1" : "-1";

        // 7. Subdomain count
        const subdomainCount = hostname.split('.').length - 2;
        result["Subdomain"] = subdomainCount > 0 ? "1" : "-1";

        // 8. HTTPS
        result["HTTPS"] = url.startsWith('https://') ? "1" : "-1";

        // 9. Domain registration length (simplified)
        result["Domain Registration Length"] = domainOnly.length > 10 ? "1" : "-1";

        // 10. Favicon (simplified check)
        result["Favicon"] = "1"; // Assume present for now

        // 11. Non-standard port
        const port = urlObj.port;
        result["Non-standard Port"] = (port && port !== '80' && port !== '443') ? "1" : "-1";

        // 12. HTTPS in domain
        result["HTTPS in Domain"] = hostname.includes('https') ? "1" : "-1";

        // 13. Request URL (simplified)
        result["Request URL"] = "1";

        // 14. Anchor (fragment)
        result["Anchor"] = urlObj.hash ? "1" : "-1";

        // 15. Links in tags (simplified)
        result["Links in Tags"] = "1";

        // 16. SFH (Server Form Handler) - simplified
        result["SFH"] = "1";

        // 17. Submitting to email
        result["Submitting to Email"] = "1";

        // 18. Abnormal URL
        result["Abnormal URL"] = hostname.includes('bit.ly') || hostname.includes('tinyurl') ? "1" : "-1";

        // 19. Redirect
        result["Redirect"] = "1";

        // 20. onMouseOver
        result["onMouseOver"] = "1";

        // 21. RightClick
        result["RightClick"] = "1";

        // 22. popUpWindow
        result["popUpWindow"] = "1";

        // 23. Iframe
        result["Iframe"] = "1";

        // 24. Age of Domain (simplified)
        result["Age of Domain"] = "1";

        // 25. DNS Record
        result["DNS Record"] = "1";

        // 26. Web Traffic
        result["Web Traffic"] = "1";

        // 27. Page Rank
        result["Page Rank"] = "1";

        // 28. Google Index
        result["Google Index"] = "1";

        // 29. Links Pointing to Page
        result["Links Pointing to Page"] = "1";

        // 30. Statistical Reports
        result["Statistical Reports"] = "1";

    } catch (e) {
        // If URL parsing fails, mark as suspicious
        console.log('URL parsing error:', e);
        return { "URL Length": "1", "Abnormal URL": "1" };
    }

    return result;
}

// Simple Random Forest prediction (simplified version)
// This would normally be loaded from a trained model
function predictPhishing(features) {
    // Simplified decision tree logic based on common phishing indicators
    let score = 0;

    // High risk indicators
    if (features["IP Address"] === "1") score += 3;
    if (features["@ Symbol"] === "1") score += 2;
    if (features["Abnormal URL"] === "1") score += 2;
    if (features["Tiny URL"] === "1") score += 1;
    if (features["URL Length"] === "1") score += 1;
    if (features["HTTPS"] === "-1") score += 1;

    // Medium risk indicators
    if (features["- Position"] === "1") score += 0.5;
    if (features["Subdomain"] === "1") score += 0.5;

    // Return prediction based on score
    if (score >= 4) return 'phishing';
    if (score >= 2) return 'suspicious';
    return 'legitimate';
}

// Perform client-side detection
function detectPhishing(url) {
    const features = extractFeatures(url);
    return predictPhishing(features);
}

// Show warning banner
function showWarningBanner(message, color = '#ff4444') {
    const banner = document.createElement('div');
    banner.style.cssText = `
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        background: ${color};
        color: white;
        padding: 12px;
        text-align: center;
        z-index: 10000;
        font-weight: bold;
        font-size: 14px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.2);
    `;
    banner.textContent = message;
    document.body.insertBefore(banner, document.body.firstChild);

    // Auto-remove after 15 seconds
    setTimeout(() => {
        if (banner.parentNode) banner.remove();
    }, 15000);
}

// Run detection on page load
window.addEventListener('load', () => {
    const currentUrl = window.location.href;
    const risk = detectPhishing(currentUrl);

    if (risk === 'phishing') {
        showWarningBanner('🚨 HIGH RISK: Potential Phishing Site Detected! Proceed with caution.');
    } else if (risk === 'suspicious') {
        showWarningBanner('⚠️ MEDIUM RISK: Suspicious content detected on this page.', '#ff8800');
    }
    // 'legitimate' - no banner
});

// Gmail email extraction - improved version
function extractEmailData() {
    const emailRows = document.querySelectorAll('tr.zA, tr[role="row"]');
    const extractedEmails = [];
    
    emailRows.forEach((email, index) => {
        // Try multiple selectors for Gmail's changing structure
        const subject = email.querySelector('span.bog, span[data-thread-perm-id]')?.textContent?.trim() || 
                       email.querySelector('.bog')?.textContent?.trim() || 
                       'No Subject';
        const sender = email.querySelector('span.yP, span.zF, span[email]')?.textContent?.trim() || 
                      email.querySelector('[email]')?.textContent?.trim() || 
                      'Unknown Sender';
        const snippet = email.querySelector('span.y2, .y2')?.textContent?.trim() || 
                        email.querySelector('[data-thread-perm-id] + span')?.textContent?.trim() || 
                        'No Snippet';
        const date = email.querySelector('td.xW span, .xW span')?.getAttribute('title') || 
                    email.querySelector('[title]')?.getAttribute('title') || 
                    'No Date';

        // Only add if we have meaningful data
        if (sender !== 'Unknown Sender' || subject !== 'No Subject') {
            extractedEmails.push({
                from: sender,      // Use 'from' to match API expectation
                sender: sender,    // Keep 'sender' for backward compatibility
                subject: subject,
                email: snippet,    // Use 'email' to match API expectation
                snippet: snippet,  // Keep 'snippet' for backward compatibility
                date: date
            });
        }
    });

    if (extractedEmails.length > 0) {
        console.log(`[Sentinel Guard] Extracted ${extractedEmails.length} emails from Gmail`);
        chrome.runtime.sendMessage({ 
            action: 'captureEmails', 
            emails: extractedEmails 
        }, (response) => {
            if (chrome.runtime.lastError) {
                console.error('[Sentinel Guard] Error sending emails:', chrome.runtime.lastError);
            } else {
                console.log('[Sentinel Guard] Emails sent for scanning:', response);
            }
        });
    }
}

// Listener for backend messages (banner injection for confirmed risks)
chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
    if (msg && msg.type === 'inject-banner' && msg.risk === 'MEDIUM') {
        showWarningBanner('⚠️ Backend Confirmation: Medium risk detected on this page.', '#ff8800');
    } else if (msg && msg.type === 'inject-banner' && msg.risk === 'HIGH') {
        showWarningBanner('🚨 Backend Confirmation: High risk - potential phishing site!', '#ff4444');
    }
});

// Initialize email extraction if on Gmail
if (window.location.hostname.includes('mail.google.com')) {
    // Extract emails on page load
    window.addEventListener('load', () => {
        setTimeout(extractEmailData, 2000); // Wait for Gmail to load
    });
    
    // Also extract emails when DOM changes (Gmail uses dynamic loading)
    const observer = new MutationObserver((mutations) => {
        // Debounce: only extract every 5 seconds
        if (!window.lastEmailExtraction || Date.now() - window.lastEmailExtraction > 5000) {
            window.lastEmailExtraction = Date.now();
            setTimeout(extractEmailData, 1000);
        }
    });
    
    // Start observing when DOM is ready
    setTimeout(() => {
        const targetNode = document.body || document.querySelector('body');
        if (targetNode) {
            observer.observe(targetNode, {
                childList: true,
                subtree: true
            });
            console.log('[Sentinel Guard] Gmail email extraction observer started');
        }
    }, 3000);
}