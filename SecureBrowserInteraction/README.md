# Sentinel Guard

**AI-Powered Real-Time Threat Detection Extension**

This module provides comprehensive security analysis through a **Chrome Manifest V3** extension that integrates with a Flask backend for real-time threat detection.

## Features

- **🤖 AI-Powered Analysis**: Machine learning models for intelligent threat detection
- **⚡ Real-Time Scanning**: Instant URL analysis with live results
- **🛡️ Risk-Based Actions**: Automatic blocking of high-risk websites
- **⚠️ Warning Banners**: Visual alerts for medium-risk content
- **🔄 Live Percentage Updates**: Animated risk score display
- **🌐 Flask Backend Integration**: Real-time API communication
- **📱 Modern UI**: Sleek, professional interface with cyberpunk aesthetics
- **🔒 Privacy-Focused**: Local processing with secure data handling
- **📊 Security Metrics**: Detailed feature analysis and risk breakdown

## Setup

1. **Start Flask Backend:**
   ```bash
   cd D:\FYP_P1_mids\P1_Demo
   venv\Scripts\python.exe demo_app.py
   ```

2. **Load Chrome Extension:**
   - Open `chrome://extensions`
   - Enable "Developer Mode" (top-right toggle)
   - Click "Load unpacked"
   - Select the `SecureBrowserInteraction/frontend/` folder

3. **Test Extension:**
   - Browse to any website
   - Click Sentinel Guard icon for risk analysis
   - High-risk sites are automatically blocked

## Extension Architecture

### Manifest V3 Implementation
- **Service Worker**: Background processing with `chrome.tabs.onUpdated`
- **Host Permissions**: URL access via `host_permissions` array
- **Content Scripts**: Client-side ML analysis and UI injection
- **Action Popup**: Risk assessment interface

### API Integration
- **Real-Time Scanning**: `POST /api/scan-url` for threat analysis
- **Risk Assessment**: Returns `BLOCK`, `MEDIUM`, or `LOW` risk levels
- **Automatic Actions**: Extension responds based on API response

### Risk Levels
- **🟢 LOW**: Normal browsing, no action taken
- **🟡 MEDIUM**: Warning banner injected, user notified
- **🔴 HIGH**: Immediate redirect to blocked page

## Testing

### Safe URLs (should pass):
```
✅ google.com
✅ github.com
✅ stackoverflow.com
```

### Suspicious URLs (should warn/block):
```
⚠️ fake-bank-login.net (MEDIUM - banner)
❌ phishing-site.com (HIGH - blocked)
❌ 192.168.1.1/login (HIGH - IP address)
```

## Files Structure

```
SecureBrowserInteraction/
├── frontend/
│   ├── manifest.json          # Manifest V3 configuration
│   ├── plugin_ui.html         # Extension popup interface
│   ├── blocked.html           # Blocked page template
│   ├── js/
│   │   ├── bg-webrequest.js   # Service worker (MV3)
│   │   ├── contentScript.js   # Content script with ML
│   │   └── plugin_ui.js       # Popup functionality
│   └── icons/                 # Extension icons
├── app.py                     # Flask backend integration
└── README.md                  # This file
```

## Troubleshooting

### Extension Not Loading:
- Ensure Flask backend is running on port 5002
- Check browser console for errors
- Verify all files are in the correct locations

### Blocking Not Working:
- Check Flask logs for API requests
- Verify extension has proper permissions
- Test with known malicious URLs

### Performance Issues:
- Extension uses async processing to avoid blocking
- Results cached locally for better performance
- Minimal impact on browsing speed