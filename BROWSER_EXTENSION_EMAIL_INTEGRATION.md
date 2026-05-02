# 🔌 Browser Extension Email Integration - Complete

## ✅ What Was Updated

The browser extension has been updated to automatically scan emails and send them to the `/api/scan-email` endpoint.

---

## 📝 Files Modified

### 1. **`SecureBrowserInteraction/frontend/js/bg-webrequest.js`**
   - ✅ Added email scanning functionality
   - ✅ Listens for `captureEmails` messages from content script
   - ✅ Calls `/api/scan-email` for each email
   - ✅ Shows browser notifications for high/medium risk emails
   - ✅ Handles responses and errors

### 2. **`SecureBrowserInteraction/frontend/js/contentScript.js`**
   - ✅ Improved Gmail email extraction
   - ✅ Better selectors for Gmail's changing structure
   - ✅ Added periodic scanning with MutationObserver
   - ✅ Debounced extraction to avoid excessive API calls
   - ✅ Sends emails in correct format (`from`, `subject`, `email`)

### 3. **`SecureBrowserInteraction/frontend/manifest.json`**
   - ✅ Added `"notifications"` permission for browser notifications

---

## 🔄 How It Works

### Flow Diagram

```
Gmail Page (mail.google.com)
    ↓
Content Script (contentScript.js)
    ↓ (extracts emails)
    ↓
Sends message: {action: 'captureEmails', emails: [...]}
    ↓
Background Service Worker (bg-webrequest.js)
    ↓ (receives message)
    ↓
For each email:
    ↓
POST /api/scan-email
    ↓
Backend scans email
    ↓
Email logged to REAL_TIME_LOGS
    ↓
Socket.IO emits 'email_detection' event
    ↓
Email Logs Page updates automatically
    ↓
Browser notification shown (if high/medium risk)
```

---

## 🎯 Features

### Automatic Email Scanning
- ✅ Extracts emails from Gmail automatically
- ✅ Scans emails in real-time as they appear
- ✅ Sends to backend `/api/scan-email` endpoint
- ✅ Emails appear in Email Logs page automatically

### Browser Notifications
- ✅ High-risk emails → Red notification: "🚨 Phishing Email Detected!"
- ✅ Medium-risk emails → Orange notification: "⚠️ Suspicious Email Detected"
- ✅ Low-risk emails → No notification (logged silently)

### Smart Extraction
- ✅ Works with Gmail's dynamic loading
- ✅ Uses MutationObserver to detect new emails
- ✅ Debounced to avoid excessive API calls (max once per 5 seconds)
- ✅ Multiple selector fallbacks for Gmail's changing structure

---

## 🚀 How to Use

### 1. **Reload the Extension**

After updating the files:

1. Open Chrome/Edge
2. Go to `chrome://extensions/` (or `edge://extensions/`)
3. Find "Sentinel Guard" extension
4. Click the **reload** button (🔄)
5. Make sure extension is **enabled**

### 2. **Grant Permissions**

When you first use email scanning:
- Browser will ask for notification permissions
- Click **"Allow"** to receive email alerts

### 3. **Test It**

1. **Open Gmail** in your browser
2. **Wait a few seconds** for emails to load
3. **Check browser console** (F12) - you should see:
   ```
   [Sentinel Guard] Extracted X emails from Gmail
   [Sentinel Guard] Scanning email from: ...
   [Sentinel Guard] Email scan result: ...
   ```

4. **Check Email Logs Page** (`/email_logs`)
   - Emails should appear automatically
   - Statistics update in real-time

5. **Check for Notifications**
   - High-risk emails → Red notification
   - Medium-risk emails → Orange notification

---

## 🔧 Configuration

### Backend URL

The extension connects to: `http://127.0.0.1:5002`

**To change the backend URL:**
- Edit `bg-webrequest.js` line 35 (for URLs) and line ~200 (for emails)
- Change `http://127.0.0.1:5002` to your server URL

### Email Extraction Frequency

**Current settings:**
- Initial extraction: 2 seconds after page load
- Periodic extraction: Every 5 seconds (debounced)
- MutationObserver: Watches for DOM changes

**To adjust:**
- Edit `contentScript.js`:
  - Line ~230: `setTimeout(extractEmailData, 2000)` - initial delay
  - Line ~240: `Date.now() - window.lastEmailExtraction > 5000` - debounce time

---

## 🐛 Troubleshooting

### Issue: Emails not being scanned

**Check:**
1. Extension is enabled and reloaded
2. Browser console shows extraction messages
3. Backend server is running on port 5002
4. Check console for errors

**Solution:**
- Open browser console (F12)
- Look for `[Sentinel Guard]` messages
- Check for errors in red

### Issue: Notifications not showing

**Check:**
1. Notification permission granted
2. Browser notifications enabled in system settings
3. Check console for permission errors

**Solution:**
- Go to `chrome://settings/content/notifications`
- Make sure notifications are allowed
- Reload extension

### Issue: Gmail emails not detected

**Check:**
1. You're on `mail.google.com`
2. Gmail has loaded completely
3. Check console for extraction messages

**Solution:**
- Wait a few seconds after Gmail loads
- Check if selectors match current Gmail structure
- Gmail changes their HTML structure frequently - may need selector updates

### Issue: Backend connection failed

**Check:**
1. Backend server is running
2. Server is on port 5002 (or update extension code)
3. CORS is configured correctly

**Solution:**
- Start backend: `python demo_app.py`
- Check server console for connection attempts
- Verify port matches extension code

---

## 📊 Testing

### Manual Test

1. **Open Gmail** in browser
2. **Open browser console** (F12)
3. **Look for messages:**
   ```
   [Sentinel Guard] Extracted X emails from Gmail
   [Sentinel Guard] Scanning email from: ...
   [Sentinel Guard] Email scan result: {risk: 'HIGH', action: 'BLOCK', ...}
   ```

4. **Check Email Logs Page:**
   - Navigate to `/email_logs`
   - Emails should appear in table
   - Statistics should update

5. **Check for notifications:**
   - High-risk emails → Red notification
   - Medium-risk emails → Orange notification

### Test with Different Email Types

**High-Risk Email (Should trigger notification):**
- Subject: "Verify Your Account - Urgent"
- From: "security@bank-alert.com"
- Content: "Your account will be suspended if you don't verify immediately!"

**Medium-Risk Email (Should trigger warning):**
- Subject: "Action Required: Confirm Identity"
- From: "noreply@company.com"
- Content: "Please confirm your identity by clicking the link."

**Low-Risk Email (No notification, just logged):**
- Subject: "Weekly Newsletter"
- From: "newsletter@techblog.com"
- Content: "Here are this week's top stories..."

---

## 🔐 Security Notes

1. **Local Backend Only:**
   - Extension connects to `127.0.0.1:5002` (localhost)
   - Emails are not sent to external servers
   - All processing happens locally

2. **Privacy:**
   - Email content is sent to your local backend
   - No external API calls
   - Data stays on your machine

3. **Permissions:**
   - `notifications` - For email alerts
   - `activeTab` - To access current tab
   - `storage` - For extension settings
   - `tabs` - To monitor tabs
   - `scripting` - To inject content scripts

---

## 📝 Code Structure

### Email Scanning Function

```javascript
// In bg-webrequest.js
async function scanEmail(email) {
    // 1. Normalize email data
    // 2. Call /api/scan-email
    // 3. Handle response
    // 4. Show notification if high/medium risk
    // 5. Return result
}
```

### Message Handler

```javascript
// In bg-webrequest.js
chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
    if (message.action === 'captureEmails') {
        // Process each email
        message.emails.forEach(async (email) => {
            await scanEmail(email);
        });
    }
});
```

### Email Extraction

```javascript
// In contentScript.js
function extractEmailData() {
    // 1. Find email rows in Gmail
    // 2. Extract: from, subject, snippet
    // 3. Send to background script
}
```

---

## ✅ Integration Complete!

The browser extension now:
- ✅ Automatically extracts emails from Gmail
- ✅ Scans them via `/api/scan-email`
- ✅ Shows notifications for risky emails
- ✅ Logs all emails to Email Logs page
- ✅ Updates in real-time via Socket.IO

**No additional integration needed - it's ready to use!**

---

## 🎉 Next Steps

1. **Reload the extension** (chrome://extensions)
2. **Open Gmail** and wait for emails to load
3. **Check Email Logs page** - emails should appear automatically
4. **Watch for notifications** - high/medium risk emails will alert you

**Happy scanning! 🚀**
