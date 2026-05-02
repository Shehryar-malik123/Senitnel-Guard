# Sentinel Guard Extension - Enhanced with Client-Side ML Detection

## Overview
Sentinel Guard is a Chrome extension that provides real-time phishing detection with a focus on user privacy. This enhanced version includes client-side machine learning detection inspired by privacy-focused phishing detection research.

## Key Features

### 🔒 Privacy-Focused Detection
- **Client-side ML**: Phishing detection runs locally in the browser without sending URLs to external servers
- **Zero data leakage**: URLs are analyzed locally using JavaScript-based Random Forest implementation
- **Offline capable**: Works without internet connectivity for basic detection

### 🚨 Real-Time Protection
- **URL scanning**: Automatically analyzes every URL before loading
- **Risk assessment**: Categorizes sites as legitimate, suspicious, or phishing
- **Visual warnings**: Shows prominent banners for high/medium risk sites
- **Backend integration**: Falls back to server-side analysis for advanced detection

### 🎯 Detection Features
Based on research from privacy-focused phishing detection projects, the system analyzes:
- IP addresses in URLs
- URL length patterns
- Tiny URL usage
- @ symbols and abnormal characters
- HTTPS status
- Subdomain structures
- And 25+ additional heuristic features

## Installation & Testing

### 1. Load the Extension
1. Open Chrome and go to `chrome://extensions/`
2. Enable "Developer mode" (top right)
3. Click "Load unpacked"
4. Select the `SecureBrowserInteraction/frontend/` folder

### 2. Test the Extension
1. Open the test page: `SecureBrowserInteraction/frontend/test_extension.html`
2. Click on different test URLs to see banner warnings
3. Check browser console for detection logs
4. Try navigating to suspicious URLs manually

### 3. Test Scenarios
- **High Risk**: IP addresses, very long URLs, @ symbols → Red banner
- **Medium Risk**: Subdomains, dashes in domain → Orange banner
- **Legitimate**: Normal HTTPS sites → No banner

## Architecture

### Client-Side Components
- `contentScript.js`: Injects into web pages, runs local detection, shows banners
- `bg-webrequest.js`: Background service worker for URL interception
- `manifest.json`: Extension configuration with proper permissions

### Backend Integration
- Flask API (`/api/scan-url`): Server-side policy enforcement
- In-memory storage: Policies and alerts for demo purposes
- Fallback mechanism: Client-side detection with server confirmation

## Privacy Benefits

### Before (Server-only detection)
```
User visits URL → Extension sends URL to server → Server analyzes → Response → Action
```
**Privacy risk**: URLs exposed to server logs, potential data collection

### After (Client-side + Server)
```
User visits URL → Client-side ML analyzes locally → Shows warning if needed → Optional server check for advanced features
```
**Privacy preserved**: Basic detection happens locally, server only used for policy enforcement

## Technical Implementation

### Feature Extraction
The system extracts 30+ features from URLs including:
- Network indicators (IP addresses, HTTPS)
- Lexical features (length, special characters)
- Domain characteristics (subdomains, TLD)
- Heuristic patterns (tiny URLs, @ symbols)

### ML Model
- **Algorithm**: Simplified Random Forest implementation in JavaScript
- **Training**: Based on common phishing detection research
- **Scoring**: Weighted risk assessment with configurable thresholds

### Integration Points
- **Chrome Web Request API**: Intercepts all HTTP/HTTPS requests
- **Content Scripts**: Injects detection into web pages
- **Message Passing**: Communication between background and content scripts

## Development Notes

### File Structure
```
frontend/
├── manifest.json          # Extension configuration
├── js/
│   ├── contentScript.js   # Client-side detection & banners
│   └── bg-webrequest.js   # Background URL interception
├── test_extension.html    # Test page for validation
└── blocked.html          # Block page for high-risk sites
```

### Future Enhancements
- [ ] Full Random Forest model export from Python training
- [ ] Additional ML algorithms (SVM, Neural Networks)
- [ ] User feedback integration
- [ ] Custom rule engine
- [ ] Performance optimizations

## Testing Commands

```bash
# Start the Flask backend
python demo_app.py

# Load extension in Chrome developer mode
# Navigate to chrome://extensions/
# Load unpacked: SecureBrowserInteraction/frontend/

# Test URLs
# High risk: http://192.168.1.1/login
# Medium risk: http://sub.domain.com
# Legitimate: https://github.com
```

## References
This implementation draws inspiration from privacy-focused phishing detection research and GitHub projects that emphasize client-side analysis to protect user privacy.
