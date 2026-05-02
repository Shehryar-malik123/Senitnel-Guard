# 🧪 Testing Guide: Real-Time Email & URL Logs

## ✅ What Was Implemented

1. **Fixed `/api/logs` endpoint** - Now uses `REAL_TIME_LOGS` instead of empty `SAMPLE_LOGS`
2. **Created `/api/scan-email` endpoint** - Allows scanning emails in real-time
3. **Fixed bug in `/api/scan-url`** - Fixed undefined `log_entry` variable
4. **Updated Email Logs Page** - Now fetches real-time data with auto-refresh and Socket.IO
5. **Updated URL Logs Page** - Now fetches real-time data with auto-refresh and Socket.IO
6. **Extension detections** - Now appear in both dashboard and URL logs section

---

## 🚀 How to Test

### Prerequisites

1. **Start the Flask server:**
   ```bash
   python demo_app.py
   ```
   Or use your existing startup method (e.g., `run.bat`)

2. **Ensure Socket.IO is available:**
   - Check console for: `[INFO] Socket.IO initialized for real-time communication`
   - If not, install: `pip install flask-socketio`

3. **Login to the dashboard:**
   - Navigate to `http://localhost:5000` (or your server URL)
   - Login with your credentials

---

## 📧 Testing Email Logs (Real-Time)

### Method 1: Using the API Endpoint Directly

**Step 1:** Open your browser's Developer Console (F12) or use a tool like Postman/curl

**Step 2:** Send a POST request to scan an email:

```javascript
// In browser console (after logging in):
fetch('/api/scan-email', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
    },
    credentials: 'include',
    body: JSON.stringify({
        from: 'security@bank.com',
        subject: 'Verify Your Account - Urgent',
        email: 'Click here to verify your account immediately or it will be suspended!'
    })
})
.then(response => response.json())
.then(data => console.log('Email scan result:', data));
```

**Step 3:** Navigate to `/email_logs` page
- You should see the email appear in the table within 5 seconds (auto-refresh)
- Or click the "Refresh" button to see it immediately
- Check the statistics - they should update automatically

### Method 2: Using curl (Command Line)

```bash
# Test with a phishing email
curl -X POST http://localhost:5000/api/scan-email \
  -H "Content-Type: application/json" \
  -H "Cookie: session=YOUR_SESSION_COOKIE" \
  -d '{
    "from": "paypal-verify@unknown.com",
    "subject": "Urgent: Update Payment Info",
    "email": "Your account will be suspended if you do not verify immediately!"
  }'
```

### Method 3: Test Different Risk Levels

**High Risk Email (Should be flagged as PHISHING):**
```json
{
    "from": "security@bank-alert.com",
    "subject": "Verify Your Account Now",
    "email": "Your account has been compromised. Click here to verify immediately or it will be locked forever!"
}
```

**Medium Risk Email (Should be flagged as SUSPICIOUS):**
```json
{
    "from": "noreply@company.com",
    "subject": "Action Required: Confirm Identity",
    "email": "Please confirm your identity by clicking the link below."
}
```

**Low Risk Email (Should be flagged as SAFE):**
```json
{
    "from": "newsletter@techblog.com",
    "subject": "Weekly Tech News",
    "email": "Here are this week's top tech stories..."
}
```

### Expected Results:

1. **Email Logs Page (`/email_logs`):**
   - ✅ Table shows the scanned email with timestamp
   - ✅ Status shows PHISHING/SUSPICIOUS/SAFE based on risk
   - ✅ Risk score displayed (0.00 - 1.00)
   - ✅ Statistics update automatically
   - ✅ Real-time indicator shows "🟢 Real-time Active" when Socket.IO connected

2. **Dashboard (`/`):**
   - ✅ Email appears in the unified logs feed
   - ✅ Statistics update in real-time
   - ✅ Socket.IO event `email_detection` is emitted

---

## 🔗 Testing URL Logs (Real-Time)

### Method 1: Using Browser Extension

**Step 1:** Install and enable your browser extension

**Step 2:** Navigate to a URL in your browser
- The extension should automatically scan the URL
- Send it to `/api/scan-url` endpoint

**Step 3:** Check URL Logs Page
- Navigate to `/url_logs`
- You should see the URL appear within 5 seconds
- Extension detections now appear in both:
  - ✅ Dashboard (unified logs)
  - ✅ URL Logs page (dedicated section)

### Method 2: Using the API Endpoint Directly

**In browser console:**
```javascript
fetch('/api/scan-url', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
    },
    credentials: 'include',
    body: JSON.stringify({
        url: 'https://paypal-secure-login.net'
    })
})
.then(response => response.json())
.then(data => console.log('URL scan result:', data));
```

### Method 3: Test Different Risk Levels

**High Risk URL (Should be BLOCKED):**
```json
{
    "url": "https://bank-security-verify.tk/login"
}
```

**Medium Risk URL (Should show WARNING):**
```json
{
    "url": "https://suspicious-site.com/verify"
}
```

**Low Risk URL (Should be ALLOWED):**
```json
{
    "url": "https://www.google.com"
}
```

### Expected Results:

1. **URL Logs Page (`/url_logs`):**
   - ✅ Table shows the scanned URL with timestamp
   - ✅ Status shows MALICIOUS/SUSPICIOUS/SAFE
   - ✅ Risk score displayed
   - ✅ Category (Phishing/Malware/etc.) shown
   - ✅ Statistics update automatically
   - ✅ Real-time indicator shows "🟢 Real-time Active"

2. **Dashboard (`/`):**
   - ✅ URL appears in unified logs feed
   - ✅ Socket.IO event `extension_detection` is emitted
   - ✅ Statistics update in real-time

---

## 🔄 Testing Real-Time Updates

### Test Socket.IO Connection

1. **Open Email Logs Page** (`/email_logs`)
2. **Check browser console** - Should see:
   ```
   Connected to real-time email updates
   ```
3. **Look for green indicator** - "🟢 Real-time Active" badge should appear

4. **Open URL Logs Page** (`/url_logs`)
5. **Check browser console** - Should see:
   ```
   Connected to real-time URL updates
   ```

### Test Auto-Refresh

1. **Open Email Logs Page** in one browser tab
2. **Open another tab** and scan an email via API
3. **Watch the Email Logs Page** - Should update within 5 seconds automatically
4. **No manual refresh needed!**

### Test Manual Refresh

1. Click the **"Refresh"** button on either logs page
2. Data should reload immediately
3. Statistics should update

---

## 📊 Testing Filters

### Email Logs Filters

1. **Navigate to `/email_logs`**
2. **Use date filters:**
   - Set "From" date to yesterday
   - Set "To" date to today
   - Click "Apply"
   - Should only show logs within date range

3. **Type filters:**
   - Uncheck "Email" checkbox
   - Click "Apply"
   - Table should be empty (only showing email logs)

### URL Logs Filters

1. **Navigate to `/url_logs`**
2. **Use date filters:**
   - Set date range
   - Click "Apply"
   - Should filter results

3. **Type filters:**
   - Uncheck "URL" checkbox
   - Click "Apply"
   - Table should be empty

---

## 🐛 Troubleshooting

### Issue: "No logs appearing"

**Solution:**
1. Check browser console for errors
2. Verify you're logged in (check session)
3. Check server console for errors
4. Try the unified logs endpoint: `GET /api/unified-logs`

### Issue: "Socket.IO not connecting"

**Solution:**
1. Check server console for: `[INFO] Socket.IO initialized`
2. Install flask-socketio: `pip install flask-socketio`
3. Check browser console for Socket.IO errors
4. Verify `/socket.io/socket.io.js` is loading

### Issue: "API endpoint returns 401/403"

**Solution:**
1. Make sure you're logged in
2. Check session cookie is being sent
3. Try logging out and back in

### Issue: "Real-time updates not working"

**Solution:**
1. Check Socket.IO connection status
2. Verify events are being emitted (check server console)
3. Check browser console for Socket.IO errors
4. Try manual refresh button

### Issue: "Statistics not updating"

**Solution:**
1. Check that logs are actually being created
2. Verify the API is returning data
3. Check browser console for JavaScript errors
4. Try manual refresh

---

## 📝 Quick Test Checklist

### Email Logs
- [ ] Email Logs page loads without errors
- [ ] Can see real-time status indicator
- [ ] API endpoint `/api/scan-email` works
- [ ] Scanned emails appear in table
- [ ] Statistics update correctly
- [ ] Auto-refresh works (every 5 seconds)
- [ ] Manual refresh works
- [ ] Socket.IO connection established
- [ ] Filters work correctly
- [ ] Dashboard shows email logs

### URL Logs
- [ ] URL Logs page loads without errors
- [ ] Can see real-time status indicator
- [ ] API endpoint `/api/scan-url` works
- [ ] Scanned URLs appear in table
- [ ] Extension detections appear in URL logs
- [ ] Statistics update correctly
- [ ] Auto-refresh works (every 5 seconds)
- [ ] Manual refresh works
- [ ] Socket.IO connection established
- [ ] Filters work correctly
- [ ] Dashboard shows URL logs

### Extension Integration
- [ ] Extension scans URLs automatically
- [ ] Extension detections appear in dashboard
- [ ] Extension detections appear in URL logs page
- [ ] Real-time updates work for extension scans

---

## 🎯 Sample Test Scenarios

### Scenario 1: Complete Email Flow
1. Open Email Logs page
2. Scan a phishing email via API
3. Verify it appears in Email Logs within 5 seconds
4. Verify statistics update
5. Verify it appears in Dashboard

### Scenario 2: Complete URL Flow
1. Open URL Logs page
2. Scan a malicious URL via API
3. Verify it appears in URL Logs within 5 seconds
4. Verify statistics update
5. Verify it appears in Dashboard

### Scenario 3: Extension Integration
1. Enable browser extension
2. Navigate to a suspicious URL
3. Verify extension scans the URL
4. Verify detection appears in URL Logs page
5. Verify detection appears in Dashboard

### Scenario 4: Real-Time Updates
1. Open Email Logs page in Tab 1
2. Open another tab and scan an email
3. Watch Tab 1 - should update automatically
4. Repeat for URL Logs

---

## 📞 Support

If you encounter issues:
1. Check server console logs
2. Check browser console for errors
3. Verify all dependencies are installed
4. Check that Socket.IO is enabled

**Key Files Modified:**
- `demo_app.py` - Backend API endpoints
- `templates/email_logs.html` - Email logs page
- `templates/url_logs.html` - URL logs page

**Key Endpoints:**
- `POST /api/scan-email` - Scan emails
- `POST /api/scan-url` - Scan URLs
- `GET /api/logs?types=email` - Get email logs
- `GET /api/logs?types=url` - Get URL logs
- `GET /api/unified-logs` - Get all logs

---

**Happy Testing! 🎉**