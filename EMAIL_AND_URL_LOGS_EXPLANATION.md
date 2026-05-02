# 📧 Email Logs & 🔗 URL Logs - Complete System Explanation

## Overview

This document explains how **Email Logs** and **URL Logs** work in your Sentinel Guard security project. Both systems use a unified real-time logging architecture with filtering, threat detection, and dashboard integration.

---

## 🏗️ Architecture Overview

### Core Logging System

Both email and URL logs use the **same underlying real-time logging infrastructure**:

**Location:** `demo_app.py` (lines 2392-2418)

```python
REAL_TIME_LOGS = []  # In-memory storage (keeps last 1000 logs)
LOG_ID_COUNTER = 1

def add_realtime_log(log_type, source, risk_level, details=None, threat_score=None):
    """Add a real-time log entry to the system"""
    # Creates log entry with:
    # - id, type, source, timestamp, risk, details, threat_score
    # - Appends to REAL_TIME_LOGS
    # - Maintains max 1000 logs (FIFO)
```

**Log Entry Structure:**
```json
{
    "id": 1,
    "type": "url" | "email" | "malware" | "manual" | "policy" | "incident",
    "source": "https://example.com" or "sender@email.com",
    "timestamp": "2025-11-12T14:30:22",
    "risk": "critical" | "high" | "medium" | "low" | "safe",
    "details": "AI Analysis: Threat Score 0.85 | Action: BLOCK",
    "threat_score": 0.85
}
```

---

## 🔗 URL Logs System

### How URL Logs Are Created

#### 1. **Browser Extension Integration**
**Location:** `SecureBrowserInteraction/frontend/js/bg-loader.js`

- Browser extension intercepts URL navigation
- Sends URL to backend for scanning via `/api/scan-url` endpoint

#### 2. **URL Scanning Endpoint**
**Location:** `demo_app.py` (lines 2552-2607)

**Endpoint:** `POST /api/scan-url`

**Process:**
1. Receives URL from browser extension
2. **Threat Detection:**
   - Calls `detect_phishing(url)` function
   - Uses heuristic analysis + ML models (if available)
   - Calculates risk score (0.0 - 1.0)
3. **Risk Classification:**
   - `risk_score >= 0.8` → **HIGH** risk → Action: **BLOCK**
   - `risk_score >= 0.5` → **MEDIUM** risk → Action: **ALLOW** (with warning)
   - `risk_score < 0.5` → **LOW** risk → Action: **ALLOW**
4. **Logging:**
   ```python
   add_realtime_log(
       log_type='url',
       source=url,
       risk_level=response['risk'].lower(),
       details=f"AI Analysis: Threat Score {risk_score:.2f} | Action: {response['action']}",
       threat_score=risk_score
   )
   ```
5. **Real-time Updates:**
   - Emits Socket.IO event `extension_detection` to dashboard
   - Updates dashboard in real-time

#### 3. **Threat Detection Functions**

**Primary Function:** `detect_phishing(input_text)` (line 1364)
- Uses `heuristic_phishing_check()` for pattern matching
- Checks for:
  - Malicious domains
  - Suspicious file extensions (.exe, .bat, etc.)
  - Phishing keywords
  - URL structure anomalies
  - Long query strings
  - Suspicious paths (/login, /verify, etc.)

**Enhanced Detection:** `analyzeInput(data)` (line 158)
- Combines heuristic (40%) + ML analysis (60%)
- Uses AI Threat Detection Engine if available
- Returns threat score 0-100

#### 4. **Manual URL Scanning**
**Location:** `demo_app.py` (lines 2326-2358)

**Route:** `POST /manual_check`
- Users can manually enter URLs/emails for scanning
- Uses same threat detection pipeline
- Logs with `log_type='manual'`

---

## 📧 Email Logs System

### How Email Logs Are Created

#### 1. **Email Analysis Methods**

**A. Real-time Threat Detection**
**Location:** `demo_app.py` (lines 2825-2910)

**Function:** `realtime_threat_detection(input_text, input_type='email')`

**Process:**
1. Receives email content (subject, body, sender)
2. **Threat Detection:**
   - Uses `heuristic_phishing_check(input_text)` for emails
   - Analyzes email content for phishing patterns
   - Calculates risk score (0.0 - 1.0)
3. **Analysis Result:**
   ```python
   {
       'input': email_text,
       'input_type': 'email',
       'prediction': 'Phishing' if result > 0.5 else 'Safe',
       'confidence': float(result),
       'risk_score': float(result),
       'timestamp': datetime.utcnow().isoformat()
   }
   ```
4. **Logging:**
   - Logs are created via `add_realtime_log()` with `log_type='email'`
   - Alerts are generated and emitted via Socket.IO

**B. Browser Extension Email Capture**
**Location:** `SecureBrowserInteraction/frontend/js/bg-loader.js` (lines 118-143)

- Extension listens for `captureEmails` action
- Fetches emails from Flask backend: `GET /fetch_emails`
- Processes emails and checks for phishing
- Alerts user if phishing detected

**C. Manual Email Scanning**
- Users can manually enter email content via `/manual_check` route
- Same threat detection pipeline as URLs
- Logs with `log_type='manual'` or `log_type='email'`

#### 2. **Email Threat Detection**

**Function:** `heuristic_phishing_check(text)` (line 1211)
- **Same function used for both URLs and emails**
- Analyzes text content for:
  - High-risk patterns (malware keywords, test files)
  - Phishing keywords (verify, password, account, urgent, etc.)
  - Suspicious domains
  - Context-aware scoring

**Email-Specific Features:**
- Checks email content, subject lines, sender addresses
- Detects phishing keywords in email body
- Analyzes sender domain reputation
- Checks for suspicious email patterns

---

## 📊 Log Retrieval & Display

### API Endpoints

#### 1. **Unified Logs API**
**Endpoint:** `GET /api/unified-logs`
**Location:** `demo_app.py` (lines 3452-3487)

**Returns:**
- Last 50 logs from `REAL_TIME_LOGS`
- Statistics by type (url, email, malware, etc.)
- Risk level counts (critical, warnings, safe)

**Response Format:**
```json
{
    "success": true,
    "logs": [...],
    "stats": {
        "total": 50,
        "critical": 5,
        "warnings": 10,
        "safe": 35,
        "by_type": {
            "url": 30,
            "email": 15,
            "malware": 0,
            "manual": 5
        }
    }
}
```

#### 2. **Filtered Logs API**
**Endpoint:** `GET /api/logs`
**Location:** `demo_app.py` (lines 2481-2550)

**Query Parameters:**
- `types`: Comma-separated list (email,url,malware)
- `from`: ISO datetime (start date)
- `to`: ISO datetime (end date)
- `severity`: all, critical, warnings, safe

**Process:**
1. Filters `SAMPLE_LOGS` (legacy) or `REAL_TIME_LOGS`
2. Applies type filter
3. Applies date range filter
4. Applies severity filter
5. Returns filtered results

**Note:** Currently uses `SAMPLE_LOGS` (empty array) - should be updated to use `REAL_TIME_LOGS`

#### 3. **Extension Detections API**
**Endpoint:** `GET /api/extension-detections`
**Location:** `demo_app.py` (lines 2609-2630)

**Returns:**
- Last 50 URL logs (type='url')
- Sorted by timestamp (newest first)

---

## 🖥️ Frontend Display

### Email Logs Page
**Location:** `templates/email_logs.html`

**Features:**
- Static demo table (hardcoded examples)
- Filter integration via `logs_filters.js`
- Statistics display
- **Note:** Currently shows static data, should fetch from `/api/logs?types=email`

**JavaScript:** `static/js/logs_filters.js`
- Loads filters from localStorage
- Builds query parameters
- Fetches logs from `/api/logs` endpoint
- Renders table rows dynamically
- Updates badge counts

### URL Logs Page
**Location:** `templates/url_logs.html`

**Features:**
- Static demo table (hardcoded examples)
- Filter integration via `logs_filters.js`
- Statistics display
- **Note:** Currently shows static data, should fetch from `/api/logs?types=url`

### Dashboard Integration
**Location:** `templates/index.html`

- Real-time log display
- Uses `/api/unified-logs` endpoint
- Socket.IO for live updates
- Shows recent activity feed

---

## 🔄 Data Flow Diagrams

### URL Logging Flow

```
Browser Extension
    ↓ (intercepts URL)
POST /api/scan-url
    ↓
detect_phishing(url)
    ↓
Risk Score Calculation
    ↓
add_realtime_log(type='url', ...)
    ↓
REAL_TIME_LOGS.append()
    ↓
Socket.IO emit('extension_detection')
    ↓
Dashboard Updates (Real-time)
    ↓
GET /api/logs?types=url
    ↓
URL Logs Page Display
```

### Email Logging Flow

```
Email Content (Manual/Extension)
    ↓
realtime_threat_detection(input, type='email')
    ↓
heuristic_phishing_check(email_text)
    ↓
Risk Score Calculation
    ↓
add_realtime_log(type='email', ...)
    ↓
REAL_TIME_LOGS.append()
    ↓
Socket.IO emit('threat_alert')
    ↓
Dashboard Updates (Real-time)
    ↓
GET /api/logs?types=email
    ↓
Email Logs Page Display
```

---

## 🎯 Key Differences: Email vs URL Logs

| Feature | URL Logs | Email Logs |
|---------|----------|------------|
| **Primary Source** | Browser Extension | Manual Input / Extension |
| **Scanning Endpoint** | `/api/scan-url` | `realtime_threat_detection()` |
| **Detection Method** | `detect_phishing()` | `heuristic_phishing_check()` |
| **Log Type** | `'url'` | `'email'` |
| **Real-time Updates** | ✅ Socket.IO | ✅ Socket.IO |
| **Frontend Page** | `/url_logs` | `/email_logs` |
| **API Filter** | `?types=url` | `?types=email` |

---

## ⚠️ Current Limitations & Recommendations

### 1. **Email Logs Page Shows Static Data**
- **Issue:** `email_logs.html` has hardcoded table rows
- **Fix:** Update JavaScript to fetch from `/api/logs?types=email`

### 2. **URL Logs Page Shows Static Data**
- **Issue:** `url_logs.html` has hardcoded table rows
- **Fix:** Update JavaScript to fetch from `/api/logs?types=url`

### 3. **API Logs Endpoint Uses SAMPLE_LOGS**
- **Issue:** `/api/logs` filters `SAMPLE_LOGS` (empty array) instead of `REAL_TIME_LOGS`
- **Fix:** Update to filter `REAL_TIME_LOGS` instead

### 4. **No Dedicated Email Scanning Endpoint**
- **Issue:** No `/api/scan-email` endpoint like `/api/scan-url`
- **Recommendation:** Create dedicated endpoint for email scanning

### 5. **In-Memory Storage Only**
- **Issue:** `REAL_TIME_LOGS` is in-memory (lost on restart)
- **Recommendation:** Add database persistence (MongoDB/Firebase)

### 6. **Email Capture from Browser**
- **Issue:** `/fetch_emails` endpoint referenced but may not exist
- **Recommendation:** Implement email capture endpoint or remove reference

---

## 🚀 How to Use

### Viewing URL Logs

1. **Via Dashboard:**
   - Navigate to main dashboard
   - View real-time URL scans in activity feed

2. **Via URL Logs Page:**
   - Navigate to `/url_logs`
   - Apply filters (date range, severity)
   - View filtered results

3. **Via API:**
   ```bash
   GET /api/logs?types=url&severity=high
   GET /api/unified-logs  # Returns all types
   ```

### Viewing Email Logs

1. **Via Dashboard:**
   - Navigate to main dashboard
   - View real-time email scans in activity feed

2. **Via Email Logs Page:**
   - Navigate to `/email_logs`
   - Apply filters (date range, severity)
   - View filtered results

3. **Via API:**
   ```bash
   GET /api/logs?types=email&severity=critical
   GET /api/unified-logs  # Returns all types
   ```

### Creating Logs

**URL Logs:**
- Automatically created when browser extension scans URLs
- Manually created via `/manual_check` route

**Email Logs:**
- Created via `realtime_threat_detection()` function
- Manually created via `/manual_check` route
- Created when browser extension captures emails (if implemented)

---

## 📝 Summary

**Email Logs and URL Logs** share the same underlying architecture:

1. **Unified Storage:** Both use `REAL_TIME_LOGS` array
2. **Same Logging Function:** `add_realtime_log()` for both
3. **Same API Endpoints:** `/api/logs` and `/api/unified-logs` serve both
4. **Same Frontend:** Filter system works for both types
5. **Real-time Updates:** Socket.IO updates dashboard for both

**Key Differences:**
- URL logs come primarily from browser extension
- Email logs come from manual input or extension capture
- Different threat detection paths (though both use heuristic analysis)
- Different log type identifiers ('url' vs 'email')

**Current State:**
- ✅ Core logging system works
- ✅ Real-time updates work
- ✅ API endpoints exist
- ⚠️ Frontend pages show static data (need dynamic loading)
- ⚠️ No persistent storage (in-memory only)
- ⚠️ Email scanning endpoint could be more explicit

---

## 🔧 Quick Fixes Needed

1. **Update `/api/logs` to use `REAL_TIME_LOGS`:**
   ```python
   # Change line 2525 from:
   for item in SAMPLE_LOGS:
   # To:
   for item in REAL_TIME_LOGS:
   ```

2. **Update `email_logs.html` to fetch data:**
   - Add JavaScript to call `/api/logs?types=email`
   - Render table dynamically

3. **Update `url_logs.html` to fetch data:**
   - Add JavaScript to call `/api/logs?types=url`
   - Render table dynamically

4. **Add email scanning endpoint:**
   ```python
   @app.route('/api/scan-email', methods=['POST'])
   def api_scan_email():
       # Similar to /api/scan-url but for emails
   ```

---

**Document Created:** 2025-01-27
**Project:** Sentinel Guard Security System