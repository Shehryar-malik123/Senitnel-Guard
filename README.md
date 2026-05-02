# Sentinel Guard Demo Project

This is a comprehensive demo for your FYP defense, including the following modules:
- User Authentication
- Dashboard Console
- AI Threat Detection (Manual Check)
- Policy Enforcement Engine
- Secure Browser Interaction
- Security Incident Monitoring

## How to Run

1. **Install Python 3.8+**
2. **Create a virtual environment (optional but recommended):**
   ```powershell
   python -m venv venv
   .\venv\Scripts\activate
   ```
3. **Install dependencies:**
   ```powershell
   pip install flask flask-login werkzeug tensorflow pymongo
   ```
   *(TensorFlow and pymongo are optional; the app will work without them but with reduced features)*
4. **Run the demo app:**
   ```powershell
   python demo_app.py
   ```
5. **Open your browser:**
   - Login page: [http://localhost:5002/login](http://localhost:5002/login)
   - Dashboard: [http://localhost:5002/index](http://localhost:5002/index)
   - Manual Check: [http://localhost:5002/manual_check](http://localhost:5002/manual_check)
   - Policy Enforcement: [http://localhost:5002/policy/](http://localhost:5002/policy/)
   - Secure Browser: [http://localhost:5002/browser/](http://localhost:5002/browser/)
   - Incident Monitoring: [http://localhost:5002/incident/](http://localhost:5002/incident/)

## Default Credentials
- Username: `demo`
- Password: `demo`

## Deployment

### Local Development
```bash
pip install -r requirements.txt
python demo_app.py
```

### Production Deployment
- The app runs on port 5002
- Supports WebSockets for real-time features
- Use a reverse proxy (nginx) for production
- Ensure Firebase credentials are securely configured
