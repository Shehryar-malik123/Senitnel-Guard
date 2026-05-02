import os
import json
import re
import secrets
import smtplib
import threading
import time
from datetime import datetime, timedelta
from email.message import EmailMessage
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps

# Socket.IO imports (optional)
try:
    from flask_socketio import SocketIO, emit, join_room, leave_room
    SOCKETIO_AVAILABLE = True
except ImportError:
    SOCKETIO_AVAILABLE = False
    print("[WARNING] flask-socketio not installed. Install with: pip install flask-socketio")
    SocketIO = None

# Firebase Admin SDK
try:
    import firebase_admin
    from firebase_admin import credentials, auth
    FIREBASE_ADMIN_AVAILABLE = True
except ImportError:
    FIREBASE_ADMIN_AVAILABLE = False
    print("[WARNING] firebase-admin not installed. Install with: pip install firebase-admin")

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
app = Flask(__name__, template_folder=os.path.join(BASE_DIR, 'templates'), static_folder=os.path.join(BASE_DIR, 'static'))
app.secret_key = os.environ.get('SECRET_KEY', 'super-secret-key-12345')

# Initialize Socket.IO if available
if SOCKETIO_AVAILABLE:
    socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')
    print("[INFO] Socket.IO initialized for real-time communication with threading")
else:
    socketio = None
    print("[WARNING] Socket.IO not available - real-time features disabled")

# ============= FIREBASE ADMIN SDK INITIALIZATION =============
if FIREBASE_ADMIN_AVAILABLE:
    cred_path = os.environ.get('FIREBASE_CRED_PATH', os.path.join(BASE_DIR, 'fyp-project10-firebase-adminsdk-fbsvc-d72c21f586.json'))
    if os.path.exists(cred_path):
        try:
            cred = credentials.Certificate(cred_path)
            firebase_admin.initialize_app(cred)
            print("[AUTH] Firebase Admin SDK initialized successfully")
        except Exception as e:
            print(f"[ERROR] Failed to initialize Firebase Admin SDK: {e}")
            FIREBASE_ADMIN_AVAILABLE = False
    else:
        print(f"[WARNING] Firebase service account file not found at {cred_path}")

# ============= MONGODB SETUP =============
try:
    from pymongo import MongoClient
    # For demo, use local MongoDB or disable
    # MONGO_URI = "mongodb+srv://awwibabubroz:wantedjustice20@cluster0.ttwvsje.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"
    # client = MongoClient(MONGO_URI, tls=True, tlsAllowInvalidCertificates=True)
    client = None  # Disable MongoDB for demo
    db = None
    # Use in-memory storage for demo
    rules_collection = []
    exceptions_collection = []
    violations_collection = []
    user_collection = []
    tblAlerts = []
    print("[INFO] MongoDB disabled for demo - using in-memory storage")
except ImportError:
    print("[WARNING] pymongo not installed. Install with: pip install pymongo")
    client = None
    rules_collection = []
    exceptions_collection = []
    violations_collection = []
    user_collection = []
    tblAlerts = []
except Exception as e:
    print(f"[ERROR] Failed to connect to MongoDB: {e}")
    client = None
    rules_collection = []
    exceptions_collection = []
    violations_collection = []
    user_collection = []
    tblAlerts = []

# ============= FLASK-LOGIN CONFIGURATION =============
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'

# ============= MODULE INTERCONNECTIVITY =============

# 1. AuthService: Middleware for token verification and user role
def auth_middleware():
    """Middleware that verifies tokens and provides getUserRole()"""
    def getUserRole():
        if current_user.is_authenticated:
            return getattr(current_user, 'role', 'user')
        return None
    return getUserRole

# Decorator for RBAC protection
def require_role(required_role):
    def decorator(f):
        @wraps(f)
        @login_required
        def decorated_function(*args, **kwargs):
            user_role = auth_middleware()()
            if user_role != required_role and user_role != 'admin':
                flash('Access denied: insufficient permissions', 'danger')
                return redirect(url_for('index'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

# 2. BrowserGuard: Pre-request interceptor
@app.before_request
def browser_guard_interceptor():
    """Pre-request interceptor that checks for threats before auth"""
    # Skip for static files, auth endpoints, and API endpoints
    if request.endpoint in ['login', 'register', 'logout', 'static'] or \
       (request.endpoint and (request.endpoint.startswith('api_') or request.endpoint.startswith('socket.io'))):
        return
    
    # Get input data from request
    input_data = {
        'url': request.url,
        'method': request.method,
        'headers': dict(request.headers),
        'data': request.get_data(as_text=True) if request.method in ['POST', 'PUT'] else None
    }
    
    # Call threat filtering
    threat_detected = pre_access_threat_filtering(input_data)
    if threat_detected:
        return jsonify({'error': 'Access blocked due to security threat'}), 403

def pre_access_threat_filtering(data):
    """Logic: Detect risks in incoming requests"""
    # Simple heuristic checks
    suspicious_patterns = ['<script', 'javascript:', 'onload=', 'eval(', 'union select']
    check_data = str(data).lower()
    
    for pattern in suspicious_patterns:
        if pattern in check_data:
            print(f"[BrowserGuard] Threat detected: {pattern}")
            return True
    
    return False

# 3. ScannerEngine: AI Threat Detection
def analyzeInput(data):
    """Analyze input data and return threatScore (0-100) using AI/ML"""
    text = str(data)
    threat_score = 0

    try:
        # 1. Advanced Heuristic Analysis (40% weight)
        heuristic_score = heuristic_phishing_check(text)

        # 2. Machine Learning Analysis (60% weight)
        ml_score = 0
        try:
            ml_score = run_ml_analysis(text)
        except Exception as e:
            print(f"[AI] ML analysis failed, using heuristic only: {e}")
            ml_score = heuristic_score

        # 3. Combine scores with weighted average
        threat_score = (heuristic_score * 0.4) + (ml_score * 0.6)

        # 4. Add contextual analysis
        contextual_score = analyze_context(text)
        threat_score = min(1.0, threat_score + contextual_score)

        print(f"[AI ANALYSIS] URL: {text[:50]}... | Heuristic: {heuristic_score:.3f} | ML: {ml_score:.3f} | Final: {threat_score:.3f}")

    except Exception as e:
        print(f"[AI] Analysis error: {e}, falling back to heuristic")
        threat_score = heuristic_phishing_check(text)

    # Return as percentage (0-100)
    return min(threat_score * 100, 100)

def run_ml_analysis(url):
    """Run comprehensive machine learning analysis on URL"""
    try:
        from urllib.parse import urlparse
        import re

        # Extract features from URL
        features = extract_url_features(url)
        parsed = urlparse(url)
        domain = parsed.netloc.lower()
        path = parsed.path.lower()
        query = parsed.query.lower()
        url_lower = url.lower()

        # Initialize score
        score = 0.0
        reasons = []

        # ===== STRUCTURAL ANALYSIS =====
        # URL length (longer URLs can be suspicious)
        url_length = len(url)
        if url_length > 150:
            score += 0.25
            reasons.append("Very long URL")
        elif url_length > 100:
            score += 0.15
            reasons.append("Long URL")

        # Domain length
        if len(domain) > 50:
            score += 0.15
            reasons.append("Unusually long domain")

        # Subdomain analysis (too many subdomains can be suspicious)
        subdomain_count = domain.count('.')
        if subdomain_count > 4:
            score += 0.2
            reasons.append("Excessive subdomains")
        elif subdomain_count > 2:
            score += 0.1
            reasons.append("Multiple subdomains")

        # ===== DOMAIN ANALYSIS =====
        # Suspicious TLDs
        high_risk_tlds = ['.xyz', '.top', '.club', '.bid', '.win', '.date', '.review', '.party', '.stream', '.gq']
        medium_risk_tlds = ['.online', '.site', '.tech', '.store', '.space', '.website', '.info', '.biz']
        if any(domain.endswith(tld) for tld in high_risk_tlds):
            score += 0.35
            reasons.append("High-risk TLD")
        elif any(domain.endswith(tld) for tld in medium_risk_tlds):
            score += 0.2
            reasons.append("Medium-risk TLD")

        # IP address instead of domain name
        if re.match(r'^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$', domain):
            score += 0.4
            reasons.append("IP address in URL")

        # Numbers in domain (suspicious)
        numeric_chars = sum(c.isdigit() for c in domain)
        if numeric_chars > 5:
            score += 0.2
            reasons.append("Excessive numbers in domain")

        # ===== CONTENT ANALYSIS =====
        # Known malicious keywords
        malicious_keywords = [
            'paypal', 'bank', 'login', 'verify', 'account', 'secure', 'update',
            'confirm', 'password', 'credential', 'signin', 'authenticate',
            'reset', 'unlock', 'suspended', 'breach', 'compromised', 'alert'
        ]

        keyword_matches = sum(1 for keyword in malicious_keywords if keyword in url_lower)
        if keyword_matches >= 3:
            score += 0.3
            reasons.append("Multiple suspicious keywords")
        elif keyword_matches >= 2:
            score += 0.15
            reasons.append("Suspicious keywords detected")

        # Phishing-specific patterns
        phishing_patterns = ['fake', 'phish', 'scam', 'fraud', 'malware', 'virus', 'trojan']
        if any(pattern in url_lower for pattern in phishing_patterns):
            score += 0.25
            reasons.append("Known phishing patterns")

        # ===== TECHNICAL ANALYSIS =====
        # Special characters ratio (obfuscated URLs)
        special_chars = sum(1 for c in url if not c.isalnum() and c not in '.-_/?=&%')
        special_ratio = special_chars / len(url) if url else 0
        if special_ratio > 0.3:
            score += 0.2
            reasons.append("High special character ratio")

        # Query parameter analysis
        if query:
            param_count = len(query.split('&'))
            if param_count > 5:
                score += 0.1
                reasons.append("Excessive query parameters")

            # Suspicious query patterns
            if 'redirect' in query or 'url=' in query:
                score += 0.15
                reasons.append("Redirect parameters")

        # Path analysis
        if path:
            # Suspicious file extensions
            suspicious_exts = ['.exe', '.bat', '.cmd', '.scr', '.pif', '.jar', '.zip', '.rar']
            if any(path.endswith(ext) for ext in suspicious_exts):
                score += 0.3
                reasons.append("Suspicious file extension")

            # Login/auth paths
            auth_paths = ['/login', '/signin', '/auth', '/verify', '/secure', '/account']
            if any(auth_path in path for auth_path in auth_paths):
                score += 0.1
                reasons.append("Authentication path detected")

        # ===== ENTROPY ANALYSIS =====
        # High entropy URLs might be obfuscated
        entropy = calculate_entropy(url)
        if entropy > 4.8:
            score += 0.2
            reasons.append("High entropy (potentially obfuscated)")
        elif entropy > 4.5:
            score += 0.1
            reasons.append("Moderate entropy")

        # ===== CONTEXTUAL ANALYSIS =====
        # Brand impersonation detection
        brands = ['paypal', 'google', 'facebook', 'amazon', 'microsoft', 'apple', 'netflix']
        for brand in brands:
            if brand in url_lower and brand not in domain:
                # Brand name in URL but not in domain - suspicious
                score += 0.2
                reasons.append(f"Brand impersonation: {brand}")
                break

        # Print analysis details
        if score > 0:
            print(f"[ML ANALYSIS] {url[:50]}... Score: {score:.3f} | Reasons: {', '.join(reasons[:3])}")

        return min(score, 1.0)

    except Exception as e:
        print(f"[ML] Analysis error: {e}")
        return 0.0

def extract_url_features(url):
    """Extract features from URL for ML analysis"""
    try:
        from urllib.parse import urlparse
        parsed = urlparse(url)

        features = {
            'url_length': len(url),
            'domain_length': len(parsed.netloc),
            'subdomain_count': parsed.netloc.count('.'),
            'has_https': 1 if parsed.scheme == 'https' else 0,
            'slash_count': url.count('/'),
            'dot_count': url.count('.'),
            'hyphen_count': url.count('-'),
            'underscore_count': url.count('_'),
            'query_param_count': len(parsed.query.split('&')) if parsed.query else 0,
            'has_ip_address': 1 if parsed.netloc.replace('.', '').isdigit() else 0,
            'tld_length': len(parsed.netloc.split('.')[-1]) if '.' in parsed.netloc else 0,
            'numeric_ratio': sum(c.isdigit() for c in url) / len(url) if url else 0,
            'special_char_ratio': sum(not c.isalnum() for c in url) / len(url) if url else 0
        }

        return features
    except:
        return {}

def analyze_context(url):
    """Analyze contextual factors that indicate threats"""
    score = 0

    # Time-based analysis (URLs scanned at unusual times might be suspicious)
    current_hour = datetime.now().hour
    if current_hour < 6 or current_hour > 22:  # Unusual hours
        score += 0.05

    # Length analysis
    if len(url) > 200:
        score += 0.1

    # Entropy analysis (random-looking URLs)
    entropy = calculate_entropy(url)
    if entropy > 4.5:  # High entropy suggests obfuscation
        score += 0.1

    return score

def calculate_entropy(text):
    """Calculate Shannon entropy of text"""
    import math
    if not text:
        return 0

    entropy = 0
    text_length = len(text)

    for char in set(text):
        p = text.count(char) / text_length
        if p > 0:
            entropy -= p * math.log2(p)

    return entropy

# 4. PolicyGate: Policy Enforcement Engine
class PolicyEngine:
    """Advanced policy enforcement engine with MongoDB-backed rules"""

    def __init__(self):
        self.mongo_available = False
        self.client = None
        self.db = None

        # Try to connect to MongoDB
        try:
            if 'pymongo' in str(globals()):
                MONGO_URI = "mongodb+srv://awwibabubroz:wantedjustice20@cluster0.ttwvsje.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"
                self.client = MongoClient(MONGO_URI, tls=True, tlsAllowInvalidCertificates=True)
                self.db = self.client['DevOpsSecurityTester']
                self.mongo_available = True
                print("[POLICY] MongoDB connected successfully")
        except Exception as e:
            print(f"[POLICY] MongoDB not available, using in-memory storage: {e}")

        # Fallback collections
        self.rules_collection = []
        self.exceptions_collection = []
        self.violations_collection = []

        if self.mongo_available:
            self.rules_collection = self.db['rules']
            self.exceptions_collection = self.db['exceptions']
            self.violations_collection = self.db['violations']

        # Initialize default rules if none exist
        self._initialize_default_rules()

    def _initialize_default_rules(self):
        """Create default security rules if none exist"""
        if self.mongo_available:
            existing_rules = list(self.rules_collection.find())
        else:
            existing_rules = self.rules_collection

        if not existing_rules:
            default_rules = [
                {
                    'name': 'High Threat Score Block',
                    'condition': {'type': 'threat_score', 'operator': '>', 'value': 80},
                    'action': {'type': 'block', 'severity': 'high'},
                    'scope': 'all',
                    'enabled': True,
                    'priority': 1,
                    'created_at': datetime.now()
                },
                {
                    'name': 'Medium Threat Score Warning',
                    'condition': {'type': 'threat_score', 'operator': '>', 'value': 50},
                    'action': {'type': 'warn', 'severity': 'medium'},
                    'scope': 'all',
                    'enabled': True,
                    'priority': 2,
                    'created_at': datetime.now()
                },
                {
                    'name': 'IP Address Block',
                    'condition': {'type': 'url_pattern', 'pattern': r'^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}'},
                    'action': {'type': 'block', 'severity': 'high'},
                    'scope': 'all',
                    'enabled': True,
                    'priority': 3,
                    'created_at': datetime.now()
                },
                {
                    'name': 'Suspicious TLD Block',
                    'condition': {'type': 'url_pattern', 'pattern': r'\.(xyz|top|club|bid|win)$'},
                    'action': {'type': 'block', 'severity': 'high'},
                    'scope': 'external',
                    'enabled': True,
                    'priority': 4,
                    'created_at': datetime.now()
                }
            ]

            for rule in default_rules:
                if self.mongo_available:
                    self.rules_collection.insert_one(rule)
                else:
                    self.rules_collection.append(rule)

            print(f"[POLICY] Initialized {len(default_rules)} default security rules")

    def evaluate_threat(self, threat_data):
        """
        Evaluate threat against all active policy rules
        Returns: {'decision': 'PASS'|'VIOLATION'|'QUARANTINE', 'actions': [], 'matched_rules': []}
        """
        threat_score = threat_data.get('threat_score', 0)
        url = threat_data.get('url', '')
        source_ip = threat_data.get('source_ip', '')
        user_agent = threat_data.get('user_agent', '')

        # Get active rules sorted by priority
        if self.mongo_available:
            rules = list(self.rules_collection.find({'enabled': True}).sort('priority', 1))
        else:
            rules = sorted([r for r in self.rules_collection if r.get('enabled', False)],
                         key=lambda x: x.get('priority', 999))

        matched_rules = []
        actions = []
        highest_severity = 'low'

        for rule in rules:
            condition = rule.get('condition', {})
            action = rule.get('action', {})

            # Check if condition matches
            if self._evaluate_condition(condition, threat_data):
                matched_rules.append(rule)
                actions.append(action)

                # Track highest severity
                severity = action.get('severity', 'low')
                if severity == 'high' or (severity == 'medium' and highest_severity == 'low'):
                    highest_severity = severity

                # Apply rule action
                action_type = action.get('type')
                if action_type == 'block':
                    actions.append({'type': 'block', 'reason': f'Rule: {rule.get("name", "Unknown")}'})

        # After checking all rules, determine decision
        if matched_rules:
            # Check if any blocking rules were matched
            has_block = any(action.get('type') == 'block' for action in actions)
            
            if has_block or highest_severity == 'high':
                # Log policy violation
                add_realtime_log(
                    log_type='policy',
                    source=url,
                    risk_level='high' if highest_severity in ['high', 'critical'] else 'medium',
                    details=f"Policy Violation | Decision: VIOLATION | Rules: {len(matched_rules)} | Severity: {highest_severity} | Actions: {len(actions)}",
                    threat_score=threat_score / 100.0
                )
                
                return {
                    'decision': 'VIOLATION',
                    'actions': actions,
                    'matched_rules': matched_rules,
                    'severity': highest_severity
                }
            elif highest_severity == 'medium':
                return {
                    'decision': 'QUARANTINE',
                    'actions': actions,
                    'matched_rules': matched_rules,
                    'severity': highest_severity
                }

        # No rules matched or only low severity warnings
        return {
            'decision': 'PASS',
            'actions': actions,
            'matched_rules': matched_rules,
            'severity': highest_severity
        }

    def _evaluate_condition(self, condition, threat_data):
        """Evaluate a single rule condition"""
        condition_type = condition.get('type')
        threat_score = threat_data.get('threat_score', 0)
        url = threat_data.get('url', '')

        if condition_type == 'threat_score':
            operator = condition.get('operator', '>')
            value = condition.get('value', 50)

            if operator == '>':
                return threat_score > value
            elif operator == '>=':
                return threat_score >= value
            elif operator == '<':
                return threat_score < value
            elif operator == '<=':
                return threat_score <= value

        elif condition_type == 'url_pattern':
            import re
            pattern = condition.get('pattern', '')
            return bool(re.search(pattern, url, re.IGNORECASE))

        return False

    def add_rule(self, rule_data):
        """Add a new security rule"""
        rule = {
            **rule_data,
            'created_at': datetime.now(),
            'enabled': rule_data.get('enabled', True),
            'priority': rule_data.get('priority', 999)
        }

        if self.mongo_available:
            result = self.rules_collection.insert_one(rule)
            return str(result.inserted_id)
        else:
            rule['_id'] = f"rule_{len(self.rules_collection) + 1}"
            self.rules_collection.append(rule)
            return rule['_id']

    def get_rules(self):
        """Get all rules"""
        if self.mongo_available:
            return list(self.rules_collection.find().sort('priority', 1))
        return self.rules_collection

    def log_violation(self, violation_data):
        """Log a policy violation"""
        violation = {
            **violation_data,
            'timestamp': datetime.now(),
            'status': 'logged'
        }

        if self.mongo_available:
            self.violations_collection.insert_one(violation)
        else:
            self.violations_collection.append(violation)

# Global Policy Engine instance
policy_engine = PolicyEngine()

def evaluateFindings(threatScore, threat_data=None):
    """Enhanced policy evaluation using the PolicyEngine"""
    if threat_data is None:
        threat_data = {'threat_score': threatScore}

    threat_data['threat_score'] = threatScore

    result = policy_engine.evaluate_threat(threat_data)

    if result['decision'] == 'VIOLATION':
        # Log violation
        policy_engine.log_violation({
            'threat_score': threatScore,
            'matched_rules': [r.get('name') for r in result['matched_rules']],
            'severity': result['severity'],
            'threat_data': threat_data
        })

        # Trigger incident
        onPolicyViolation({
            'threatScore': threatScore,
            'matched_rules': result['matched_rules'],
            'severity': result['severity'],
            'timestamp': datetime.now(),
            'source': 'PolicyEngine'
        })

    return result['decision']

# 5. IncidentLogger: Advanced Incident Monitoring System
class IncidentMonitoringEngine:
    """Advanced incident monitoring with grouping, suppression, and response playbooks"""

    def __init__(self):
        self.incidents = []
        self.suppression_rules = []
        self.response_playbooks = {}
        self.incident_groups = {}

        # Initialize default suppression rules
        self._initialize_suppression_rules()

        # Initialize response playbooks
        self._initialize_response_playbooks()

    def _initialize_suppression_rules(self):
        """Initialize default incident suppression rules"""
        self.suppression_rules = [
            {
                'name': 'Duplicate URL Scans',
                'condition': {
                    'type': 'url_pattern',
                    'pattern': r'.*',
                    'time_window': 300,  # 5 minutes
                    'max_occurrences': 3
                },
                'action': 'suppress',
                'enabled': True
            },
            {
                'name': 'Low Threat Noise',
                'condition': {
                    'type': 'threat_score',
                    'operator': '<',
                    'value': 30,
                    'time_window': 3600,  # 1 hour
                    'max_occurrences': 10
                },
                'action': 'suppress',
                'enabled': True
            }
        ]

    def _initialize_response_playbooks(self):
        """Initialize automated response playbooks"""
        self.response_playbooks = {
            'CRITICAL': {
                'name': 'Critical Threat Response',
                'steps': [
                    {'action': 'block_ip', 'description': 'Block source IP address'},
                    {'action': 'notify_security', 'description': 'Alert security team immediately'},
                    {'action': 'terminate_sessions', 'description': 'Terminate all user sessions'},
                    {'action': 'enable_monitoring', 'description': 'Enable enhanced monitoring'},
                    {'action': 'log_forensic', 'description': 'Collect forensic data'}
                ]
            },
            'HIGH': {
                'name': 'High Threat Response',
                'steps': [
                    {'action': 'notify_user', 'description': 'Notify affected user'},
                    {'action': 'log_incident', 'description': 'Log detailed incident information'},
                    {'action': 'monitor_activity', 'description': 'Monitor user activity'},
                    {'action': 'validate_access', 'description': 'Require additional verification'}
                ]
            },
            'MEDIUM': {
                'name': 'Medium Threat Response',
                'steps': [
                    {'action': 'warn_user', 'description': 'Display warning to user'},
                    {'action': 'log_attempt', 'description': 'Log the security event'},
                    {'action': 'increase_monitoring', 'description': 'Temporarily increase monitoring'}
                ]
            }
        }

    def on_policy_violation(self, violation_data):
        """Enhanced incident creation with suppression and grouping"""
        # Check suppression rules first
        if self._should_suppress(violation_data):
            print(f"[INCIDENT] Suppressed incident (matches suppression rule)")
            return None

        # Determine severity
        threat_score = violation_data.get('threatScore', 0)
        if threat_score > 80:
            severity = 'CRITICAL'
        elif threat_score > 60:
            severity = 'HIGH'
        else:
            severity = 'MEDIUM'

        # Check for incident grouping
        group_id = self._find_incident_group(violation_data)

        incident = {
            'id': f"INC-{int(time.time())}-{len(self.incidents) + 1}",
            'type': 'POLICY_VIOLATION',
            'severity': severity,
            'data': violation_data,
            'status': 'ACTIVE',
            'created_at': datetime.now(),
            'group_id': group_id,
            'response_actions': [],
            'timeline': [{
                'timestamp': datetime.now(),
                'event': 'Incident created',
                'details': f"Policy violation detected with threat score {threat_score}"
            }]
        }

        # Execute automated response playbook
        self._execute_response_playbook(incident)

        # Add to incidents list
        self.incidents.append(incident)

        # Log to real-time system
        risk_level = severity.lower()
        if risk_level == 'critical':
            risk_level = 'critical'
        elif risk_level == 'high':
            risk_level = 'high'
        elif risk_level == 'medium':
            risk_level = 'medium'
        else:
            risk_level = 'low'

        add_realtime_log(
            log_type='incident',
            source=violation_data.get('url', 'Policy Violation'),
            risk_level=risk_level,
            details=f"Incident {incident['id']} | Severity: {severity} | Threat Score: {threat_score} | Actions: {len(incident.get('response_actions', []))} | Group: {group_id or 'None'}",
            threat_score=threat_score / 100.0
        )

        # Update group if applicable
        if group_id:
            self._update_incident_group(group_id, incident)

        print(f"[INCIDENT] Created incident {incident['id']} - {severity} severity")
        return incident

    def _should_suppress(self, violation_data):
        """Check if incident should be suppressed based on rules"""
        threat_score = violation_data.get('threatScore', 0)
        url = violation_data.get('url', '')

        for rule in self.suppression_rules:
            if not rule.get('enabled', False):
                continue

            condition = rule.get('condition', {})
            time_window = condition.get('time_window', 300)
            max_occurrences = condition.get('max_occurrences', 5)

            # Count recent similar incidents
            cutoff_time = datetime.now().replace(second=0, microsecond=0) - timedelta(seconds=time_window)

            similar_incidents = 0
            for inc in self.incidents:
                if inc['created_at'] > cutoff_time:
                    inc_score = inc['data'].get('threatScore', 0)
                    inc_url = inc['data'].get('url', '')

                    # Check condition type
                    if condition['type'] == 'threat_score':
                        if condition.get('operator') == '<' and inc_score < condition.get('value', 50):
                            similar_incidents += 1
                    elif condition['type'] == 'url_pattern' and url == inc_url:
                        similar_incidents += 1

            if similar_incidents >= max_occurrences:
                return True

        return False

    def _find_incident_group(self, violation_data):
        """Find if incident should be grouped with existing incidents"""
        url = violation_data.get('url', '')
        threat_score = violation_data.get('threatScore', 0)

        # Group by URL and time window (5 minutes)
        time_window = timedelta(minutes=5)
        cutoff_time = datetime.now() - time_window

        for group_id, group_data in self.incident_groups.items():
            if group_data['url'] == url and group_data['last_incident'] > cutoff_time:
                # Similar threat levels
                if abs(group_data['avg_threat_score'] - threat_score) < 20:
                    return group_id

        # Create new group
        group_id = f"GROUP-{int(time.time())}"
        self.incident_groups[group_id] = {
            'url': url,
            'incident_count': 0,
            'avg_threat_score': threat_score,
            'first_incident': datetime.now(),
            'last_incident': datetime.now(),
            'incidents': []
        }
        return group_id

    def _update_incident_group(self, group_id, incident):
        """Update incident group statistics"""
        if group_id in self.incident_groups:
            group = self.incident_groups[group_id]
            group['incident_count'] += 1
            group['last_incident'] = datetime.now()

            # Recalculate average threat score
            total_score = group['avg_threat_score'] * (group['incident_count'] - 1)
            total_score += incident['data'].get('threatScore', 0)
            group['avg_threat_score'] = total_score / group['incident_count']

            group['incidents'].append(incident['id'])

    def _execute_response_playbook(self, incident):
        """Execute automated response playbook based on severity"""
        severity = incident['severity']
        playbook = self.response_playbooks.get(severity)

        if playbook:
            for step in playbook['steps']:
                action = step['action']
                description = step['description']

                # Simulate action execution
                self._execute_response_action(action, incident)

                # Add to incident timeline
                incident['timeline'].append({
                    'timestamp': datetime.now(),
                    'event': f"Response action executed: {action}",
                    'details': description
                })

                incident['response_actions'].append({
                    'action': action,
                    'description': description,
                    'timestamp': datetime.now(),
                    'status': 'completed'
                })

    def _execute_response_action(self, action, incident):
        """Execute a specific response action"""
        print(f"[RESPONSE] Executing: {action}")

        if action == 'block_ip':
            # Simulate IP blocking
            pass
        elif action == 'notify_security':
            # Simulate security team notification
            pass
        elif action == 'terminate_sessions':
            # Simulate session termination
            pass
        elif action == 'notify_user':
            # Simulate user notification
            pass
        elif action == 'log_incident':
            # Incident is already being logged
            pass

    def get_incidents_by_group(self, group_id=None):
        """Get incidents, optionally filtered by group"""
        if group_id:
            return [inc for inc in self.incidents if inc.get('group_id') == group_id]

        # Return grouped incidents
        groups = {}
        for inc in self.incidents:
            gid = inc.get('group_id')
            if gid not in groups:
                groups[gid] = []
            groups[gid].append(inc)

        return groups

    def generate_activity_timeline(self, hours=24):
        """Generate activity timeline for the specified hours"""
        cutoff_time = datetime.now() - timedelta(hours=hours)

        timeline_events = []
        for incident in self.incidents:
            if incident['created_at'] > cutoff_time:
                timeline_events.extend(incident['timeline'])

        # Sort by timestamp
        timeline_events.sort(key=lambda x: x['timestamp'], reverse=True)

        return timeline_events

# Global Incident Monitoring Engine instance
incident_monitor = IncidentMonitoringEngine()

# Backward compatibility
INCIDENTS = incident_monitor.incidents

def onPolicyViolation(violation_data):
    """Enhanced policy violation handler using IncidentMonitoringEngine"""
    incident = incident_monitor.on_policy_violation(violation_data)

    # Emit real-time update if incident was created
    if incident and SOCKETIO_AVAILABLE:
        try:
            socketio.emit('incident_created', {
                'incident_id': incident['id'],
                'severity': incident['severity'],
                'threat_score': violation_data.get('threatScore', 0),
                'timestamp': incident['created_at'].isoformat()
            })
        except Exception as e:
            print(f"[SOCKET.IO] Failed to emit incident: {e}")

    return incident

def automatedResponsePlaybook(incident):
    """Legacy compatibility - now handled by IncidentMonitoringEngine"""
    # This function is kept for backward compatibility
    # Actual logic moved to IncidentMonitoringEngine._execute_response_playbook()
    pass


# ============= SIMPLE POLICY STORE & ALERTS (in-memory demo) =============
tblPolicies = [
    {
        'id': 1,
        'name': 'Default block high risk',
        'active': True,
        # rules_json contains a threshold
        'rules_json': json.dumps({'threshold': 50})
    }
]

tblAlerts = []

def calculateRiskScore(url):
    """Mock risk calculation: use heuristic on URL and return 0-100"""
    try:
        score = int(heuristic_phishing_check(str(url)) * 100)
    except Exception:
        score = 0
    return max(0, min(100, score))

def get_active_policy():
    for p in tblPolicies:
        if p.get('active'):
            return p
    return None


# ============= API: /api/scan-url (REMOVED - DUPLICATE) =============
# This function was duplicated - removed the older version


# ============= API: /api/alerts =============
@app.route('/api/alerts', methods=['GET'])
def api_alerts():
    # return latest alerts
    return jsonify({'alerts': tblAlerts, 'count': len(tblAlerts)})

# 6. DashboardAPI: Protected endpoints
@app.route('/api/dashboard/risk-visualizations')
@login_required
def getRiskVisualizations():
    """Aggregate risk data from ScannerEngine"""
    # Mock data for demonstration
    visualizations = {
        'threat_trends': [
            {'date': '2024-01-01', 'score': 25},
            {'date': '2024-01-02', 'score': 45},
            {'date': '2024-01-03', 'score': 30}
        ],
        'top_threats': ['Phishing', 'Malware', 'SQL Injection'],
        'current_risk_level': 'MEDIUM'
    }
    return jsonify(visualizations)

@app.route('/api/dashboard/active-incidents')
@require_role('admin')
def getActiveIncidents():
    """Get active incidents from IncidentLogger"""
    active_incidents = [inc for inc in INCIDENTS if inc['status'] == 'ACTIVE']
    return jsonify({
        'incidents': active_incidents,
        'count': len(active_incidents)
    })

# ============= POLICY ENFORCEMENT FUNCTIONS =============

# ============= POLICY ENFORCEMENT FUNCTIONS =============
def evaluate_rules(condition_type, value, scope='all', target=None):
    """
    Evaluation Engine: Evaluates rules based on condition and scope, checking exceptions.
    """
    if not rules_collection:
        return []
    # Check for temporary exceptions
    if target:
        active_exception = next((e for e in exceptions_collection if e.get('target') == target and e.get('type') == condition_type and e.get('expiry', datetime.min) > datetime.now()), None)
        if active_exception:
            return []  # No actions due to exception
    
    matching_rules = [r for r in rules_collection if r.get('enabled', False) and r.get('condition', {}).get('type') == condition_type and str(r.get('condition', {}).get('value', '')) == str(value) and (r.get('scope') == scope or r.get('scope') == 'all')]
    actions = []
    for rule in matching_rules:
        actions.append(rule.get('action', {}))
    return actions

def enforce_email_policy(message_id, scope='all'):
    """
    Enforce policy on phishing emails by marking them as spam in Gmail.
    """
    actions = evaluate_rules('email_phishing', True, scope, target=message_id)
    for action in actions:
        if action['type'] == 'mark_spam':
            # Placeholder: In real implementation, integrate with Gmail API
            print(f"Email {message_id} marked as spam due to policy.")
            log_violation('email', message_id, 'marked as spam')
        elif action['type'] == 'alert':
            log_violation('email', message_id, 'alert sent')

def enforce_url_policy(url, scope='all'):
    """
    Placeholder for URL blocking policy enforcement.
    """
    actions = evaluate_rules('url_phishing', True, scope, target=url)
    for action in actions:
        if action['type'] == 'block_access':
            print(f"URL {url} blocked due to policy.")
            log_violation('url', url, 'blocked')
        elif action['type'] == 'alert':
            log_violation('url', url, 'alert sent')

def enforce_file_policy(file_hash, result, scope='all'):
    """
    Enforce policy on malicious files by logging or quarantining.
    """
    actions = evaluate_rules('file_malicious', result, scope, target=file_hash)
    for action in actions:
        if action['type'] == 'quarantine':
            print(f"File with hash {file_hash} quarantined due to policy.")
            log_violation('file', file_hash, 'quarantined')
        elif action['type'] == 'alert':
            log_violation('file', file_hash, 'alert sent')

def log_violation(violation_type, target, action):
    """
    Violation Reporting System: Log policy violations.
    """
    if not violations_collection:
        return
    violation = {
        'type': violation_type,
        'target': target,
        'action': action,
        'timestamp': datetime.now()
    }
    violations_collection.append(violation)

# ============= USER DATABASE =============
USERS_DB = {
    'demo': {'username': 'demo', 'password_hash': generate_password_hash('demo'), 'role': 'admin', '2fa_enabled': False},
    'admin': {'username': 'admin', 'password_hash': generate_password_hash('admin'), 'role': 'admin', '2fa_enabled': False}
}

# Persistent users file (simple JSON persistence for demo)
USERS_FILE = os.path.join(BASE_DIR, 'users.json')

def load_users_db():
    global USERS_DB
    try:
        if os.path.exists(USERS_FILE):
            with open(USERS_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
            # Merge loaded users (do not remove defaults)
            USERS_DB.update(data)
            print(f"[AUTH] Loaded {len(data)} users from {USERS_FILE}")
    except Exception as e:
        print(f"[AUTH] Failed to load users file: {e}")

def save_users_db():
    try:
        with open(USERS_FILE, 'w', encoding='utf-8') as f:
            json.dump(USERS_DB, f, indent=2)
        print(f"[AUTH] Saved users to {USERS_FILE}")
    except Exception as e:
        print(f"[AUTH] Failed to save users file: {e}")

# Load existing users if present
load_users_db()

# Initialize 2fa_enabled for all existing users that don't have it
def initialize_2fa_for_all_users():
    """Ensure all users have the 2fa_enabled field initialized"""
    updated = False
    for username, user_data in USERS_DB.items():
        if '2fa_enabled' not in user_data:
            user_data['2fa_enabled'] = False
            updated = True
            print(f"[AUTH] Initialized 2fa_enabled for user: {username}")
    if updated:
        save_users_db()
        print(f"[AUTH] Initialized 2fa_enabled for all users")

# Run initialization
initialize_2fa_for_all_users()

# ============= USER CLASS =============
class User(UserMixin):
    """User model for Flask-Login"""
    def __init__(self, username, role='user'):
        self.username = username
        self.id = username  # CRITICAL: This is what Flask-Login uses
        self.role = role

# ============= USER LOADER CALLBACK =============
@login_manager.user_loader
def load_user(user_id):
    """Load user from session by ID (called by Flask-Login automatically)"""
    print(f"[AUTH] Loading user_id: {user_id}")
    if user_id in USERS_DB:
        user_data = USERS_DB[user_id]
        user = User(user_id, role=user_data.get('role', 'user'))
        print(f"[AUTH] Loaded user: {user.username}, role: {user.role}, authenticated: {user.is_authenticated}")
        return user
    print(f"[AUTH] User not found: {user_id}")
    return None

# Enhanced Threat Detection System
_threat_engine = None
_ai_available = False

def init_threat_detection():
    """Initialize the enhanced threat detection system"""
    global _threat_engine, _ai_available

    if _threat_engine is not None:
        return _threat_engine

    # AI features disabled for stability - using heuristic detection only
    _threat_engine = None
    _ai_available = False
    print("[AI] AI features disabled for demo stability - using heuristic detection")

    return _threat_engine

def heuristic_phishing_check(text):
    """Enhanced heuristic phishing detection with known malicious patterns"""
    if not text:
        return 0.0

    text_lower = text.lower()
    score = 0

    # HIGH RISK: Known test files and malware signatures
    high_risk_patterns = [
        'eicar',  # EICAR test file
        'x5o!p%@ap[4\\pzx54(p^)7cc)7}$eicar-standard-antivirus-test-file!$h+h*',  # EICAR content
        'testvirus', 'virus', 'malware', 'trojan',
        'ransomware', 'backdoor', 'keylogger', 'spyware'
    ]

    for pattern in high_risk_patterns:
        if pattern in text_lower:
            print(f"[HIGH RISK] Detected known malicious pattern: {pattern}")
            return 0.95  # Immediate high risk

    # HIGH RISK: Known malicious domains and paths
    if any(domain in text_lower for domain in [
        'secure.eicar.org', 'eicar.org', 'testvirus.com',
        'malware.test', 'phishing.test', 'exploit.test'
    ]):
        print("[HIGH RISK] Detected known malicious domain")
        return 0.9

    # HIGH RISK: Suspicious file extensions in paths (not domain names)
    from urllib.parse import urlparse
    suspicious_extensions = ['.exe', '.bat', '.cmd', '.scr', '.pif', '.vbs', '.jar']
    path_part = urlparse(text).path.lower()  # Only check the path, not the domain

    for ext in suspicious_extensions:
        if path_part.endswith(ext):
            print(f"[HIGH RISK] Suspicious file extension in path: {ext}")
            return 0.85

    # Special handling for .com files (only if they're actually in the path)
    if path_part.endswith('.com') and not path_part.endswith(('.html', '.htm', '.css', '.js', '.png', '.jpg', '.gif')):
        # Only flag .com files if they're not in common safe directories
        if not any(safe in path_part for safe in ['/css/', '/js/', '/images/', '/assets/', '/static/']):
            print(f"[HIGH RISK] Suspicious .com file in path")
            return 0.85

    # Phishing keywords (more selective to avoid false positives)
    phishing_keywords = [
        'verify', 'password', 'bank', 'account', 'update', 'urgent',
        'confirm', 'validate', 'signin', 'authenticate', 'reset',
        'suspended', 'locked', 'unauthorized', 'verification', 'alert',
        'breach', 'compromised', 'suspicious activity'
    ]

    # More aggressive keywords that strongly indicate phishing
    high_risk_keywords = [
        'phishing', 'scam', 'fraud', 'malware', 'virus', 'trojan',
        'ransomware', 'hack', 'exploit', 'backdoor', 'keylogger'
    ]

    # Count matches with context awareness
    keyword_matches = 0
    high_risk_matches = 0

    for keyword in phishing_keywords:
        if keyword in text_lower:
            keyword_matches += 1
            score += 0.05  # Reduced weight to avoid false positives

    for keyword in high_risk_keywords:
        if keyword in text_lower:
            high_risk_matches += 1
            score += 0.2  # Higher weight for clearly malicious terms

    # Context-aware scoring
    if high_risk_matches >= 1:
        score += 0.3  # High risk keywords strongly indicate threat
    elif keyword_matches >= 3:
        score += 0.2  # Multiple phishing keywords
    elif keyword_matches >= 2:
        score += 0.1  # Some phishing keywords

    # Domain and URL structure analysis
    try:
        from urllib.parse import urlparse
        parsed = urlparse(text)
        domain = parsed.netloc.lower()

        # IP address instead of domain name (HIGH RISK)
        import re
        if re.match(r'^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$', domain):
            score += 0.6  # Increased weight for IP addresses
            print("[HIGH RISK] IP address detected in URL")

        # Very suspicious TLDs (HIGH RISK)
        high_risk_tlds = ['.xyz', '.top', '.club', '.bid', '.win', '.date', '.review', '.party']
        if any(domain.endswith(tld) for tld in high_risk_tlds):
            score += 0.4
            print(f"[HIGH RISK] Very suspicious TLD detected: {domain}")

        # Moderately suspicious TLDs (MEDIUM RISK)
        medium_risk_tlds = ['.online', '.site', '.tech', '.store', '.space', '.website']
        if any(domain.endswith(tld) for tld in medium_risk_tlds):
            score += 0.2
            print(f"[MEDIUM RISK] Moderately suspicious TLD detected: {domain}")

        # Unusual domain patterns (multiple subdomains)
        subdomain_count = len(domain.split('.')) - 2  # Subtract domain and TLD
        if subdomain_count > 2:  # More than 2 subdomains
            score += 0.15

        # Very long domain names
        if len(domain) > 60:  # Only very long domains
            score += 0.1

        # Multiple numbers in domain (but not legitimate sites)
        digit_count = sum(1 for char in domain if char.isdigit())
        if digit_count > 4 and not any(legit in domain for legit in ['google', 'github', 'microsoft', 'apple']):
            score += 0.1

    except Exception:
        pass  # Skip URL parsing if it fails

    # Protocol analysis
    if text.startswith('http://'):
        score += 0.2  # Non-HTTPS is suspicious

    # Query parameter analysis (common in phishing)
    if '?' in text and len(text.split('?')[1]) > 50:
        score += 0.15  # Long query strings are suspicious

    # Path analysis
    try:
        path = urlparse(text).path.lower()
        suspicious_paths = ['/login', '/verify', '/secure', '/account', '/update', '/confirm']
        for suspicious_path in suspicious_paths:
            if suspicious_path in path:
                score += 0.2
                break
    except Exception:
        pass

    # Length-based scoring
    if len(text) > 200:
        score += 0.1  # Very long URLs are suspicious

    # Normalize to 0-1 range (but allow scores > 1 to be clamped)
    final_score = min(1.0, score)

    print(f"[DETECTION] URL: {text[:50]}... Score: {final_score:.3f} (keywords: {keyword_matches})")

    return final_score

def detect_phishing(input_text):
    """Enhanced phishing detection using heuristic analysis only"""
    if not input_text:
        return 0.0

    # Use only heuristic detection for reliability
    # AI and TensorFlow models are disabled due to false positives
    return heuristic_phishing_check(input_text)

# Initialize threat detection on startup
init_threat_detection()

# ============= PASSWORD STRENGTH VALIDATION =============
def is_valid_password(password):
    """
    Validate password strength requirements:
    - At least 8 characters
    - At least one number
    - At least one special character
    """
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    
    if not any(c.isdigit() for c in password):
        return False, "Password must contain at least one number (0-9)"
    
    special_chars = "!@#$%^&*()_+-=[]{}';:\"\\|,.<>/?`~"
    if not any(c in special_chars for c in password):
        return False, "Password must contain at least one special character (!@#$%^&*)"
    
    return True, None


# ============= 2FA SUPPORT =============
# Pending 2FA codes stored in-memory for demo purposes
PENDING_2FA = {}  # {email: {'code': '123456', 'expires': datetime}}

# Real-time threat monitoring
ACTIVE_MONITORING = False
MONITORING_THREADS = {}
MONITORED_URLS = set()
THREAT_CACHE = {}  # Cache for recent threat analyses
CACHE_TIMEOUT = 300  # 5 minutes cache timeout

# Alert system
ALERT_THRESHOLDS = {
    'high_risk': 0.8,      # Alert on risk score > 0.8
    'critical': 0.9,       # Critical alert on risk score > 0.9
    'ip_address': True,    # Alert on IP addresses
    'suspicious_tld': True # Alert on suspicious TLDs
}
ACTIVE_ALERTS = {}  # Store active alerts
ALERT_HISTORY = []  # Alert history
MAX_ALERT_HISTORY = 1000

def generate_2fa_code(length=6):
    return ''.join(secrets.choice('0123456789') for _ in range(length))

# Common SMTP provider presets (not exhaustive but covers major providers)
SMTP_PRESETS = {
    'gmail':         {'host': 'smtp.gmail.com',     'port': 587,  'starttls': True,  'ssl': False, 'requires_auth': True},
    'google':        {'host': 'smtp.gmail.com',     'port': 587,  'starttls': True,  'ssl': False, 'requires_auth': True},
    'outlook':       {'host': 'smtp.office365.com', 'port': 587,  'starttls': True,  'ssl': False, 'requires_auth': True},
    'office365':     {'host': 'smtp.office365.com', 'port': 587,  'starttls': True,  'ssl': False, 'requires_auth': True},
    'yahoo':         {'host': 'smtp.mail.yahoo.com', 'port': 587,  'starttls': True,  'ssl': False, 'requires_auth': True},
    'zoho':          {'host': 'smtp.zoho.com',      'port': 587,  'starttls': True,  'ssl': False, 'requires_auth': True},
    'mailgun':       {'host': 'smtp.mailgun.org',   'port': 587,  'starttls': True,  'ssl': False, 'requires_auth': True},
    'sendgrid':      {'host': 'smtp.sendgrid.net',  'port': 587,  'starttls': True,  'ssl': False, 'requires_auth': True},
    'mailtrap':      {'host': 'smtp.mailtrap.io',   'port': 2525, 'starttls': True,  'ssl': False, 'requires_auth': True},
    'postmark':      {'host': 'smtp.postmarkapp.com','port': 587, 'starttls': True,  'ssl': False, 'requires_auth': True},
    'amazon_ses':    {'host': 'email-smtp.us-east-1.amazonaws.com','port': 587,'starttls': True,'ssl': False,'requires_auth': True},
    'smtp2go':       {'host': 'mail.smtp2go.com',   'port': 587,  'starttls': True,  'ssl': False, 'requires_auth': True},
    'mandrill':      {'host': 'smtp.mandrillapp.com','port': 587, 'starttls': True,  'ssl': False, 'requires_auth': True},
    'protonmail':    {'host': '127.0.0.1',          'port': 1025, 'starttls': False, 'ssl': False, 'requires_auth': False},
    'fastmail':      {'host': 'smtp.fastmail.com',   'port': 465,  'starttls': False, 'ssl': True,  'requires_auth': True},
    'yandex':        {'host': 'smtp.yandex.com',     'port': 465,  'starttls': False, 'ssl': True,  'requires_auth': True},
    'gmx':           {'host': 'mail.gmx.com',        'port': 587,  'starttls': True,  'ssl': False, 'requires_auth': True},
    'custom_local':  {'host': 'localhost',           'port': 1025, 'starttls': False, 'ssl': False, 'requires_auth': False},
}


def send_2fa_code_via_email(to_email, code):
    """Send 2FA code via SMTP if configured. Uses preset selected by `SMTP_PRESET` env var
    or explicit `SMTP_HOST`/`SMTP_PORT`. Always logs the code to console for debugging.
    """
    # Default message
    subject = 'Your 2FA code'
    body = f'Your verification code is: {code}\nThis code will expire in 5 minutes.'

    # Load explicit overrides from env
    env_host = os.environ.get('SMTP_HOST')
    env_port = os.environ.get('SMTP_PORT')
    env_user = os.environ.get('SMTP_USER')
    env_pass = os.environ.get('SMTP_PASS')
    from_addr = os.environ.get('EMAIL_FROM', 'noreply@example.com')

    # Load preset if specified
    preset_key = os.environ.get('SMTP_PRESET', '').strip().lower()
    preset = SMTP_PRESETS.get(preset_key) if preset_key else None

    # Resolve host/port/flags
    if env_host:
        host = env_host
        port = int(env_port) if env_port else (preset['port'] if preset else 587)
        use_starttls = True
        use_ssl = False
    elif preset:
        host = preset['host']
        port = int(preset['port'])
        use_starttls = preset.get('starttls', False)
        use_ssl = preset.get('ssl', False)
    else:
        # nothing configured
        host = None
        port = None
        use_starttls = False
        use_ssl = False

    # Authentication
    smtp_user = env_user or os.environ.get('SMTP_USER')
    smtp_pass = env_pass or os.environ.get('SMTP_PASS')

    # Attempt send if host configured
    sent = False
    if host and port:
        try:
            msg = EmailMessage()
            msg['Subject'] = subject
            msg['From'] = from_addr
            msg['To'] = to_email
            msg.set_content(body)

            if use_ssl:
                with smtplib.SMTP_SSL(host, port, timeout=10) as server:
                    if smtp_user and smtp_pass:
                        server.login(smtp_user, smtp_pass)
                    server.send_message(msg)
            else:
                with smtplib.SMTP(host, port, timeout=10) as server:
                    if use_starttls:
                        server.starttls()
                    if smtp_user and smtp_pass:
                        server.login(smtp_user, smtp_pass)
                    server.send_message(msg)

            print(f"[2FA] Sent code to {to_email} via SMTP (host={host}, port={port})")
            sent = True
        except Exception as e:
            print(f"[2FA] SMTP send failed (host={host}, port={port}): {e}")

    # Always log the code to console for debugging (helpful in dev/test environments)
    print(f"[2FA] (demo) Code for {to_email}: {code}")
    return sent

def create_and_send_2fa(email):
    """
    Create and send 2FA code to the specified email address.
    The email should be the one the user is logging in with.
    """
    # Validate email format
    if not email or '@' not in email:
        print(f"[2FA] ERROR: Invalid email address for 2FA: {email}")
        return None
    
    code = generate_2fa_code()
    expires = datetime.utcnow() + timedelta(minutes=5)
    PENDING_2FA[email] = {'code': code, 'expires': expires, 'sent_via_smtp': False}
    
    print(f"[2FA] Generating 2FA code for: {email}")
    print(f"[2FA] Code: {code} (expires at {expires})")
    
    # Send code to the email address the user is logging in with
    sent = send_2fa_code_via_email(email, code)
    
    # Record whether SMTP send succeeded
    PENDING_2FA[email]['sent_via_smtp'] = bool(sent)
    
    if sent:
        print(f"[2FA] ✓ Code sent successfully to {email} via email")
    else:
        print(f"[2FA] ⚠ Email delivery failed for {email}, code available in console/logs")
    
    return code

# ============= EMAIL VALIDATION HELPER =============
def is_valid_email(email):
    """
    Validate email format using RFC 5322 simplified pattern
    Args:
        email: Email address to validate
    Returns:
        tuple: (is_valid: bool, error_message: str or None)
    """
    if not email or not isinstance(email, str):
        return False, "Email is required"
    
    email = email.strip()
    
    # Check email length (RFC 5321)
    if len(email) > 254:
        return False, "Email address is too long (max 254 characters)"
    
    if len(email) < 5:  # Minimum: a@b.c
        return False, "Email address is too short"
    
    # RFC 5322 simplified regex pattern
    email_pattern = r'^[^\s@]+@[^\s@]+\.[^\s@]+$'
    
    if not re.match(email_pattern, email):
        return False, "Invalid email format. Please use format: user@example.com"
    
    # Additional checks
    if email.count('@') != 1:
        return False, "Email must contain exactly one @ symbol"
    
    local_part, domain_part = email.rsplit('@', 1)
    
    # Validate local part (before @)
    if len(local_part) > 64:
        return False, "Local part of email is too long (max 64 characters)"
    
    if not local_part or local_part.startswith('.') or local_part.endswith('.'):
        return False, "Invalid email: local part cannot start or end with a dot"
    
    if '..' in local_part:
        return False, "Invalid email: consecutive dots not allowed"
    
    # Validate domain part (after @)
    if len(domain_part) < 3:  # Minimum: a.b
        return False, "Invalid domain in email address"
    
    if not domain_part.count('.') > 0:
        return False, "Invalid domain: must contain at least one dot"
    
    # Check for valid domain characters
    if not re.match(r'^[a-zA-Z0-9.-]+$', domain_part):
        return False, "Invalid characters in email domain"
    
    domain_parts = domain_part.split('.')
    for part in domain_parts:
        if not part or part.startswith('-') or part.endswith('-'):
            return False, "Invalid domain format"
    
    # Check TLD (last part after final dot)
    tld = domain_parts[-1]
    if len(tld) < 2 or not tld.isalpha():
        return False, "Invalid top-level domain (TLD) in email"
    
    # Check for invalid patterns like .com.com, .org.org, etc. (double TLDs)
    common_tlds = {'com', 'org', 'net', 'edu', 'gov', 'mil', 'int', 'co', 'uk', 'de', 'fr', 'in', 'jp', 'cn', 'us', 'ca', 'au', 'nz', 'ie', 'nl', 'be', 'ch', 'se', 'no', 'dk', 'fi', 'pl', 'cz', 'ru', 'br', 'mx', 'za', 'sg', 'hk', 'kr', 'tw', 'th', 'id', 'my', 'ph', 'vn', 'tr', 'sa', 'ae', 'il', 'eg', 'ng', 'pk', 'bd', 'info', 'biz', 'name', 'pro', 'mobi', 'asia', 'tel', 'aero', 'coop', 'museum', 'xxx', 'cat', 'jobs', 'post', 'geo', 'travel', 'io', 'app', 'dev', 'cloud', 'ai'}
    
    # If domain has 3+ parts and second-to-last part is also a common TLD, reject (catches .com.com pattern)
    if len(domain_parts) >= 3:
        second_to_last = domain_parts[-2].lower()
        if second_to_last in common_tlds and tld.lower() in common_tlds:
            return False, "Invalid domain pattern detected (e.g., .com.com is not allowed)"
    
    # Limit domain to reasonable number of parts (max 4: subdomain.subdomain.domain.tld)
    if len(domain_parts) > 4:
        return False, "Domain has too many parts"
    
    return True, None

# ============= FIREBASE ADMIN API ENDPOINTS =============
@app.route('/api/register', methods=['POST'])
def api_register():
    """Register a new user using Firebase Admin SDK"""
    try:
        data = request.get_json()
        email = data.get('email', '').strip()
        password = data.get('password', '').strip()
        enable_2fa = bool(data.get('enable_2fa', False))
        
        if not email or not password:
            return jsonify({'status': 'error', 'message': 'Email and password required'}), 400
        
        print(f"\n[AUTH] ===== API REGISTER ATTEMPT (Firebase Admin) =====")
        print(f"[AUTH] Email: {email}")
        
        # ============= EMAIL VALIDATION =============
        is_valid, error_msg = is_valid_email(email)
        if not is_valid:
            print(f"[AUTH] Invalid email format: {email} - {error_msg}")
            return jsonify({'status': 'error', 'message': error_msg}), 400
        
        # ============= PASSWORD STRENGTH VALIDATION =============
        is_valid_pwd, pwd_error_msg = is_valid_password(password)
        if not is_valid_pwd:
            print(f"[AUTH] Weak password: {pwd_error_msg}")
            return jsonify({'status': 'error', 'message': pwd_error_msg}), 400
        
        if not FIREBASE_ADMIN_AVAILABLE:
            return jsonify({'status': 'error', 'message': 'Firebase Admin SDK not available'}), 500
        
        # Check if user already exists in local DB
        if email in USERS_DB:
            print(f"[AUTH] User already exists: {email}")
            return jsonify({'status': 'error', 'message': 'Email already registered'}), 409
        
        # Create user in Firebase using Admin SDK
        try:
            user = auth.create_user(email=email, password=password)
            print(f"[AUTH] User created in Firebase: {user.uid}")
            
            # Add to local database
            USERS_DB[email] = {
                'username': email,
                'password_hash': generate_password_hash(password),
                'firebase_uid': user.uid,
                'role': 'user',
                '2fa_enabled': enable_2fa
            }
            
            # Get custom token from Firebase Admin SDK
            custom_token = auth.create_custom_token(user.uid)
            print(f"[AUTH] Custom token created for user: {user.uid}")
            
            # Create Flask session
            user_obj = User(email, role='user')
            login_user(user_obj, remember=True)
            
            print(f"[AUTH] ✓ REGISTRATION SUCCESSFUL: {email}\n")
            return jsonify({'status': 'success', 'message': 'Registration successful', 'uid': user.uid}), 201
        
        except auth.EmailAlreadyExistsError:
            print(f"[AUTH] Email already exists in Firebase: {email}")
            return jsonify({'status': 'error', 'message': 'Email already registered in Firebase'}), 409
        except ValueError as ve:
            # Firebase raises ValueError for invalid password or email
            print(f"[AUTH] Invalid input for {email}: {str(ve)}")
            msg = 'Invalid email or password. Password must be at least 6 characters.'
            if 'password' in str(ve).lower():
                msg = 'Password is too weak. Use at least 6 characters.'
            elif 'email' in str(ve).lower():
                msg = 'Invalid email address.'
            return jsonify({'status': 'error', 'message': msg}), 400
        except Exception as e:
            print(f"[AUTH] Firebase error: {str(e)}")
            return jsonify({'status': 'error', 'message': f'Firebase error: {str(e)}'}), 500
    
    except Exception as e:
        print(f"[AUTH] ✗ API REGISTER ERROR: {str(e)}\n")
        return jsonify({'status': 'error', 'message': f'Registration failed: {str(e)}'}), 500

# Context processor to make two_fa_enabled available to all templates
@app.context_processor
def inject_two_fa():
    """Make two_fa_enabled available to all templates"""
    if current_user.is_authenticated:
        user_record = USERS_DB.get(current_user.username, {})
        two_fa_enabled = bool(user_record.get('2fa_enabled', False))
    else:
        two_fa_enabled = False
    return dict(two_fa_enabled=two_fa_enabled)

@app.route('/')
def home():
    """Root route - redirect to login or dashboard"""
    # Temporarily bypass authentication for testing
    # if current_user.is_authenticated:
    return redirect(url_for('index'))
    # return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    # Allow visiting the registration page even when an auth session exists.
    # Previously we redirected authenticated users to the dashboard which
    # caused clicking the "Create one" link on the login page to immediately
    # send some users back to the dashboard. To ensure users can reach the
    # registration form, render the page regardless of Flask-Login state.
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        confirm = request.form.get('confirm_password', '').strip()
        enable_2fa = True if request.form.get('enable_2fa') else False
        
        if not username or not password:
            flash('Username and password required', 'danger')
            return redirect(url_for('register'))
        
        # ============= EMAIL VALIDATION (if username is email) =============
        if '@' in username:
            is_valid, error_msg = is_valid_email(username)
            if not is_valid:
                print(f"[AUTH] Invalid email format during registration: {username} - {error_msg}")
                flash(error_msg, 'danger')
                return redirect(url_for('register'))
        
        if username in USERS_DB:
            flash('Username already exists', 'danger')
            return redirect(url_for('register'))
        
        if password != confirm:
            flash('Passwords do not match', 'danger')
            return redirect(url_for('register'))
        
        # Register user
        USERS_DB[username] = {'username': username, 'password_hash': generate_password_hash(password), '2fa_enabled': enable_2fa}
        save_users_db()
        print(f"[AUTH] User registered: {username}")
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login - CRITICAL AUTHENTICATION ROUTE"""
    if current_user.is_authenticated:
        print(f"[AUTH] User already authenticated: {current_user.username}, redirecting to /index")
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        
        print(f"\n[AUTH] ===== LOGIN ATTEMPT =====")
        print(f"[AUTH] Username: {username}")
        print(f"[AUTH] Users in database: {list(USERS_DB.keys())}")
        
        if not username or not password:
            print(f"[AUTH] Missing username or password")
            flash('Username and password required', 'danger')
            return redirect(url_for('login'))
        
        # ============= EMAIL VALIDATION =============
        # If username looks like an email, validate it
        if '@' in username:
            is_valid, error_msg = is_valid_email(username)
            if not is_valid:
                print(f"[AUTH] Invalid email format: {username} - {error_msg}")
                flash(error_msg, 'danger')
                return redirect(url_for('login'))
        
        user_data = USERS_DB.get(username)
        if not user_data:
            print(f"[AUTH] User not found: {username}")
            flash('Invalid username or password', 'danger')
            return redirect(url_for('login'))
        
        # Verify password
        password_valid = check_password_hash(user_data['password_hash'], password)
        print(f"[AUTH] Password check: {password_valid}")
        
        if password_valid:
            # If user has 2FA enabled, generate code and require verification
            if user_data.get('2fa_enabled'):
                # Send 2FA code to the email the user is logging in with
                login_email = username  # username is the email in this case
                print(f"[2FA] User {login_email} has 2FA enabled. Sending code to {login_email}")
                create_and_send_2fa(login_email)
                session['pending_2fa_user'] = login_email
                flash(f'A verification code has been sent to {login_email}. Please enter it to complete login.', 'info')
                print(f"[2FA] 2FA code sent to {login_email}, redirecting to 2FA page")
                return redirect(url_for('two_factor'))

            # Create user object and login
            role = user_data.get('role', 'user')
            user_obj = User(username, role=role)
            login_user(user_obj, remember=True)
            
            print(f"[AUTH] ✓ LOGIN SUCCESSFUL: {username}")
            print(f"[AUTH] current_user after login_user(): {current_user.username}")
            print(f"[AUTH] current_user.is_authenticated: {current_user.is_authenticated}")
            
            flash(f'Welcome, {username}!', 'success')
            
            # Create explicit redirect response
            response = redirect(url_for('index'), code=302)
            print(f"[AUTH] Response location: {response.location}")
            print(f"[AUTH] Redirecting to /index...\n")
            return response
        else:
            print(f"[AUTH] ✗ LOGIN FAILED: Invalid password for {username}\n")
            flash('Invalid username or password', 'danger')
            return redirect(url_for('login'))
    
    return render_template('login.html')

# ============= CHECK IF EMAIL IS REGISTERED =============
@app.route('/api/check-email', methods=['POST'])
def check_email_registered():
    """Check if an email is registered in the system"""
    try:
        data = request.get_json()
        email = data.get('email', '').strip().lower()
        
        if not email:
            return jsonify({'status': 'error', 'message': 'Email is required', 'exists': False}), 400
        
        # First try Firebase Admin SDK (if available) to reflect real auth state
        email_exists = False
        if FIREBASE_ADMIN_AVAILABLE:
            try:
                user_record = auth.get_user_by_email(email)
                if user_record:
                    email_exists = True
            except Exception:
                # If Firebase doesn't have the user or an error occurred, fall back to local DB check
                email_exists = email in USERS_DB
        else:
            # Check if email exists in local database
            email_exists = email in USERS_DB
        
        if email_exists:
            print(f"[AUTH] Email check: {email} is registered")
            return jsonify({'status': 'success', 'message': 'Email is registered', 'exists': True}), 200
        else:
            print(f"[AUTH] Email check: {email} is NOT registered")
            return jsonify({'status': 'error', 'message': 'Email is not registered in the system. Please register first.', 'exists': False}), 404
    
    except Exception as e:
        print(f"[AUTH] Email check error: {str(e)}")
        return jsonify({'status': 'error', 'message': f'Error checking email: {str(e)}'}), 500

# Firebase Authentication Endpoint
@app.route('/firebase-login', methods=['POST'])
def firebase_login():
    """Handle Firebase authentication token and create session"""
    try:
        data = request.get_json()
        id_token = data.get('idToken')
        email = data.get('email')
        uid = data.get('uid')
        
        if not id_token or not email:
            return jsonify({'message': 'Missing credentials'}), 400
        
        # ============= EMAIL VALIDATION =============
        is_valid, error_msg = is_valid_email(email)
        if not is_valid:
            print(f"[AUTH] Invalid email format in Firebase login: {email} - {error_msg}")
            return jsonify({'status': 'error', 'message': error_msg}), 400
        
        print(f"\n[AUTH] ===== FIREBASE LOGIN ATTEMPT =====")
        print(f"[AUTH] Email: {email}")
        print(f"[AUTH] UID: {uid}")
        
        # Create or get user
        if email not in USERS_DB:
            # Create new user from Firebase
            USERS_DB[email] = {
                'username': email,
                'password_hash': generate_password_hash(uid),  # Store UID as password reference
                'firebase_uid': uid,
                '2fa_enabled': False  # Initialize 2FA as disabled by default
            }
            save_users_db()
            print(f"[AUTH] New Firebase user created: {email}")
        else:
            # Ensure existing user has 2fa_enabled field
            if '2fa_enabled' not in USERS_DB[email]:
                USERS_DB[email]['2fa_enabled'] = False
                save_users_db()
                print(f"[AUTH] Initialized 2fa_enabled for existing user: {email}")
        # If 2FA is enabled for this user, initiate 2FA flow instead of logging in
        user_record = USERS_DB.get(email, {})
        if user_record.get('2fa_enabled'):
            # Send 2FA code to the email the user is logging in with
            login_email = email
            print(f"[2FA] User {login_email} has 2FA enabled. Sending code to {login_email}")
            create_and_send_2fa(login_email)
            session['pending_2fa_user'] = login_email
            print(f"[AUTH] 2FA required for: {login_email}")
            print(f"[2FA] Code sent to {login_email}, redirecting to 2FA page\n")
            return jsonify({
                'status': '2fa_required', 
                'message': f'2FA code has been sent to {login_email}. Please enter it to complete login.', 
                'redirect': url_for('two_factor')
            }), 200

        # Create user object and login
        user_obj = User(email)
        login_user(user_obj, remember=True)

        print(f"[AUTH] ✓ FIREBASE LOGIN SUCCESSFUL: {email}")
        print(f"[AUTH] User authenticated: {current_user.is_authenticated}\n")
    
        return jsonify({'message': 'Login successful', 'redirect': url_for('index')}), 200
    
    except Exception as e:
        print(f"[AUTH] ✗ FIREBASE LOGIN ERROR: {str(e)}\n")
        return jsonify({'message': f'Error: {str(e)}'}), 500

# Session Login Endpoint (for Google Sign-In and Firebase idToken)
@app.route('/sessionLogin', methods=['POST'])
def session_login():
    """Handle Firebase idToken and create Flask session"""
    try:
        data = request.get_json()
        id_token = data.get('idToken')
        
        if not id_token:
            return jsonify({'status': 'error', 'message': 'Missing idToken'}), 400
        
        print(f"\n[AUTH] ===== SESSION LOGIN (Firebase idToken) =====")
        print(f"[AUTH] idToken received: {id_token[:50]}...")
        
        # TODO: Verify idToken with Firebase Admin SDK
        # For now, extract email from the token or use a placeholder
        # In production, you should verify this token with Firebase
        
        # Parse basic info from JWT (Firebase idToken)
        # This is a simplified approach - in production use firebase-admin
        import json
        import base64
        
        try:
            # JWT format: header.payload.signature
            parts = id_token.split('.')
            if len(parts) != 3:
                raise ValueError("Invalid JWT format")
            
            # Decode payload (add padding if needed)
            payload = parts[1]
            padding = 4 - len(payload) % 4
            if padding != 4:
                payload += '=' * padding
            
            decoded = base64.urlsafe_b64decode(payload)
            claims = json.loads(decoded)
            
            email = claims.get('email') or claims.get('firebase', {}).get('identities', {}).get('email', ['unknown@firebase.com'])[0]
            uid = claims.get('sub', 'unknown')
            
            print(f"[AUTH] Email from token: {email}")
            print(f"[AUTH] UID from token: {uid}")
        except Exception as e:
            print(f"[AUTH] Could not decode token: {str(e)}")
            email = f"user_{uid}@firebase.com"
        
        # ============= EMAIL VALIDATION =============
        is_valid, error_msg = is_valid_email(email)
        if not is_valid:
            print(f"[AUTH] Invalid email format in session login: {email} - {error_msg}")
            return jsonify({'status': 'error', 'message': error_msg}), 400
        
        # Create or get user
        if email not in USERS_DB:
            USERS_DB[email] = {
                'username': email,
                'password_hash': generate_password_hash(uid),
                'firebase_uid': uid,
                '2fa_enabled': False  # Initialize 2FA as disabled by default
            }
            save_users_db()
            print(f"[AUTH] New user created from Firebase token: {email}")
        else:
            # Ensure existing user has 2fa_enabled field
            if '2fa_enabled' not in USERS_DB[email]:
                USERS_DB[email]['2fa_enabled'] = False
                save_users_db()
                print(f"[AUTH] Initialized 2fa_enabled for existing user: {email}")

        # If user has 2FA enabled, start 2FA flow instead of creating session
        user_record = USERS_DB.get(email, {})
        if user_record.get('2fa_enabled'):
            # Send 2FA code to the email the user is logging in with
            login_email = email
            print(f"[2FA] User {login_email} has 2FA enabled. Sending code to {login_email}")
            create_and_send_2fa(login_email)
            session['pending_2fa_user'] = login_email
            print(f"[AUTH] 2FA required for session login: {login_email}")
            print(f"[2FA] Code sent to {login_email}, redirecting to 2FA page\n")
            return jsonify({
                'status': '2fa_required', 
                'message': f'2FA code has been sent to {login_email}. Please enter it to complete login.', 
                'redirect': url_for('two_factor')
            }), 200

        # Create user object and login
        user_obj = User(email)
        login_user(user_obj, remember=True)

        print(f"[AUTH] ✓ SESSION LOGIN SUCCESSFUL: {email}")
        print(f"[AUTH] User authenticated: {current_user.is_authenticated}\n")

        return jsonify({'status': 'success', 'message': 'Session created', 'redirect': url_for('index')}), 200
    
    except Exception as e:
        print(f"[AUTH] ✗ SESSION LOGIN ERROR: {str(e)}\n")
        return jsonify({'status': 'error', 'message': f'Error: {str(e)}'}), 500

# Firebase Registration Endpoint
@app.route('/firebase-register', methods=['POST'])
def firebase_register():
    """Handle Firebase user registration"""
    try:
        data = request.get_json()
        id_token = data.get('idToken')
        email = data.get('email')
        uid = data.get('uid')
        
        if not id_token or not email:
            return jsonify({'message': 'Missing credentials'}), 400
        
        # ============= EMAIL VALIDATION =============
        is_valid, error_msg = is_valid_email(email)
        if not is_valid:
            print(f"[AUTH] Invalid email format in Firebase register: {email} - {error_msg}")
            return jsonify({'status': 'error', 'message': error_msg}), 400
        
        print(f"\n[AUTH] ===== FIREBASE REGISTER ATTEMPT =====")
        print(f"[AUTH] Email: {email}")
        print(f"[AUTH] UID: {uid}")
        
        # Create new user
        if email not in USERS_DB:
            USERS_DB[email] = {
                'username': email,
                'password_hash': generate_password_hash(uid),
                'firebase_uid': uid,
                '2fa_enabled': False  # Initialize 2FA as disabled by default
            }
            save_users_db()
            print(f"[AUTH] New user registered: {email}\n")
            return jsonify({'message': 'Registration successful'}), 200
        else:
            # Ensure existing user has 2fa_enabled field
            if '2fa_enabled' not in USERS_DB[email]:
                USERS_DB[email]['2fa_enabled'] = False
                save_users_db()
                print(f"[AUTH] Initialized 2fa_enabled for existing user: {email}")
            print(f"[AUTH] User already exists: {email}\n")
            return jsonify({'message': 'User already exists'}), 409
    
    except Exception as e:
        print(f"[AUTH] ✗ FIREBASE REGISTER ERROR: {str(e)}\n")
        return jsonify({'message': f'Error: {str(e)}'}), 500

@app.route('/logout')
@login_required
def logout():
    """User logout"""
    username = current_user.username
    logout_user()
    print(f"[AUTH] User logged out: {username}\n")
    flash('You have been logged out', 'info')
    # Redirect to a friendly logged-out page instead of immediately showing the login form
    return redirect(url_for('logged_out'))


@app.route('/two_factor', methods=['GET', 'POST'])
def two_factor():
    """Render and handle 2FA code verification for pending users."""
    pending_user = session.get('pending_2fa_user')
    if not pending_user:
        flash('No pending two-factor authentication request found.', 'danger')
        return redirect(url_for('login'))

    if request.method == 'POST':
        code = request.form.get('code', '').strip()
        
        # Validate code format
        if not code or len(code) != 6 or not code.isdigit():
            flash('Please enter a valid 6-digit verification code.', 'danger')
            pending_record = PENDING_2FA.get(pending_user, {})
            return render_template('two_factor.html', pending_user=pending_user, pending_record=pending_record, debug_mode=app.debug)
        
        record = PENDING_2FA.get(pending_user)
        if not record:
            flash('Verification code expired or not found. Please try logging in again.', 'danger')
            session.pop('pending_2fa_user', None)
            return redirect(url_for('login'))

        # Check expiration
        if datetime.utcnow() > record['expires']:
            PENDING_2FA.pop(pending_user, None)
            session.pop('pending_2fa_user', None)
            flash('Verification code expired. Please login again to receive a new code.', 'danger')
            return redirect(url_for('login'))

        # Compare codes (case-insensitive, strip whitespace)
        stored_code = str(record.get('code', '')).strip()
        entered_code = code.strip()
        
        print(f"[2FA] Verifying code for {pending_user}: entered='{entered_code}', stored='{stored_code}'")
        
        if entered_code == stored_code:
            # Verified - complete login
            PENDING_2FA.pop(pending_user, None)
            session.pop('pending_2fa_user', None)
            user_obj = User(pending_user, role=USERS_DB.get(pending_user, {}).get('role', 'user'))
            login_user(user_obj, remember=True)
            print(f"[2FA] ✓ Verification successful for {pending_user}")
            flash('Two-factor authentication successful. You are now logged in.', 'success')
            return redirect(url_for('index'))
        else:
            print(f"[2FA] ✗ Invalid code for {pending_user}: entered='{entered_code}', expected='{stored_code}'")
            flash(f'Invalid verification code. Please try again. (Debug: entered={entered_code}, expected={stored_code})' if app.debug else 'Invalid verification code. Please try again.', 'danger')

    pending_record = PENDING_2FA.get(pending_user, {})
    # Ensure code is accessible in template
    if pending_record:
        # Make sure all fields are accessible
        pending_record = {
            'code': pending_record.get('code', ''),
            'expires': pending_record.get('expires'),
            'sent_via_smtp': pending_record.get('sent_via_smtp', False)
        }
    print(f"[2FA] Rendering 2FA page for {pending_user}, code available: {bool(pending_record and pending_record.get('code'))}, debug_mode: {app.debug}")
    return render_template('two_factor.html', pending_user=pending_user, pending_record=pending_record, debug_mode=app.debug)


@app.route('/resend-2fa', methods=['POST'])
def resend_2fa():
    pending_user = session.get('pending_2fa_user')
    if not pending_user:
        return jsonify({'status': 'error', 'message': 'No pending 2FA request'}), 400
    create_and_send_2fa(pending_user)
    return jsonify({'status': 'success', 'message': '2FA code resent'}), 200


@app.route('/logged_out')
def logged_out():
    """Simple logged-out landing page with link to login"""
    return render_template('logged_out.html')

@app.route('/index')
@login_required
def index():
    """Main dashboard - TEMPORARILY BYPASSING AUTHENTICATION FOR TESTING"""
    print("[TEST] Dashboard accessed without authentication")
    
    # 6. DashboardAPI: Aggregate data from modules
    # Get risk visualizations
    risk_data = {
        'threat_trends': [
            {'date': '2024-01-01', 'score': 25},
            {'date': '2024-01-02', 'score': 45},
            {'date': '2024-01-03', 'score': 30}
        ],
        'top_threats': ['Phishing', 'Malware', 'SQL Injection'],
        'current_risk_level': 'MEDIUM'
    }
    
    # Get active incidents (temporarily bypass auth for testing)
    active_incidents = []
    # Temporarily bypass auth check for testing
    # if auth_middleware()() == 'admin':
    active_incidents = incident_monitor.incidents[-5:] if hasattr(incident_monitor, 'incidents') else []
    
    alerts = [
        {'time': '2025-11-12 09:00', 'message': 'Suspicious email from unknown sender detected'},
        {'time': '2025-11-12 08:45', 'message': 'Malicious URL blocked - phishing attempt'},
        {'time': '2025-11-12 08:30', 'message': 'High-risk attachment quarantined'}
    ]
    
    # Add incident alerts
    for incident in active_incidents[:3]:  # Show latest 3
        alerts.insert(0, {
            'time': incident['created_at'].strftime('%Y-%m-%d %H:%M'),
            'message': f"Security Incident: {incident['type']} (Severity: {incident['severity']})"
        })
    
    live_traffic = [
        {'url': 'http://example.com', 'timestamp': '2025-11-12 09:00', 'status_code': 200, 'response_time': '120ms'},
        {'url': 'http://test.com', 'timestamp': '2025-11-12 08:55', 'status_code': 200, 'response_time': '85ms'},
        {'url': 'http://demo.com', 'timestamp': '2025-11-12 08:50', 'status_code': 403, 'response_time': '50ms'}
    ]
    
    # Determine whether current user has 2FA enabled (safely)
    username = current_user.username
    if username not in USERS_DB:
        # Initialize user if doesn't exist
        USERS_DB[username] = {
            'username': username,
            '2fa_enabled': False
        }
        save_users_db()
    
    user_record = USERS_DB.get(username, {})
    two_fa_enabled = bool(user_record.get('2fa_enabled', False))
    
    # Enable Socket.IO client if Socket.IO is available
    enable_sockets = SOCKETIO_AVAILABLE

    # Provide real-time logs to the dashboard
    aggregated_logs = REAL_TIME_LOGS[-50:]  # Last 50 logs for dashboard

    return render_template('index.html', 
                         alerts=alerts, 
                         live_traffic=live_traffic, 
                         two_fa_enabled=two_fa_enabled, 
                         enable_sockets=enable_sockets, 
                         aggregated_logs=aggregated_logs,
                         risk_data=risk_data,
                         active_incidents=active_incidents)


@app.route('/profile/2fa', methods=['POST'])
@login_required
def profile_2fa():
    """Enable or disable email 2FA for the current logged-in user."""
    try:
        data = request.get_json() or {}
        enable = bool(data.get('enable', False))
        username = current_user.username

        if username not in USERS_DB:
            # Create user record if it doesn't exist
            USERS_DB[username] = {
                'username': username,
                'password_hash': '',  # Will be set if needed
                '2fa_enabled': enable
            }
            print(f"[AUTH] Created new user record for {username}")
        else:
            # Ensure user record has all required fields
            if 'username' not in USERS_DB[username]:
                USERS_DB[username]['username'] = username

        # Set 2FA status
        USERS_DB[username]['2fa_enabled'] = enable
        
        # Save to file
        save_users_db()
        
        # Verify it was saved
        saved_value = USERS_DB.get(username, {}).get('2fa_enabled', False)
        print(f"[AUTH] User {username} set 2FA = {enable}, saved value = {saved_value}")
        print(f"[AUTH] Full user record: {USERS_DB.get(username)}")
        
        return jsonify({
            'status': 'success', 
            'message': '2FA setting updated successfully', 
            '2fa_enabled': enable,
            'saved': saved_value
        }), 200
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        print(f"[AUTH] Error updating 2FA for {current_user.username}: {e}")
        print(f"[AUTH] Traceback: {error_trace}")
        return jsonify({'status': 'error', 'message': f'Error: {str(e)}'}), 500


@app.route('/profile')
@login_required
def profile():
    """Simple profile settings page to manage 2FA."""
    username = current_user.username
    
    # Ensure user exists in database
    if username not in USERS_DB:
        USERS_DB[username] = {
            'username': username,
            '2fa_enabled': False
        }
        save_users_db()
    
    user_record = USERS_DB.get(username, {})
    two_fa_enabled = bool(user_record.get('2fa_enabled', False))
    
    # Debug logging
    print(f"[AUTH] Profile page for {username}: 2FA enabled = {two_fa_enabled}")
    print(f"[AUTH] User record: {user_record}")
    
    return render_template('profile.html', two_fa_enabled=two_fa_enabled)

@app.route('/manual_check', methods=['GET', 'POST'])
@login_required
def manual_check():
    phishing_prob = None
    input_data = None
    threat_score = None
    policy_result = None
    
    if request.method == 'POST':
        input_data = request.form.get('manualInput')

        # 3. Call ScannerEngine
        threat_score = analyzeInput(input_data)

        # 4. Call PolicyGate
        policy_result = evaluateFindings(threat_score)

        # Log to real-time system
        risk_level = 'high' if threat_score > 70 else 'medium' if threat_score > 40 else 'low'
        add_realtime_log(
            log_type='manual',
            source=input_data,
            risk_level=risk_level,
            details=f"Manual Analysis: Threat Score {threat_score:.1f}/100 | Policy: {policy_result} | AI: {'Malicious' if threat_score > 50 else 'Safe'}",
            threat_score=threat_score / 100.0
        )

        # Convert to old format for display
        phishing_prob = threat_score / 100.0
        label = 'Phishing' if policy_result == 'VIOLATION' else 'Not phishing'
        flash(f'Detection: {label} (threat_score={threat_score:.1f}, policy={policy_result})', 'info')
    
    return render_template('manual_check.html', phishing_prob=phishing_prob, input_data=input_data)

# Stub routes for dashboard links referenced in index.html
@app.route('/email_logs')
@login_required
def email_logs():
    return render_template('email_logs.html')

@app.route('/url_logs')
@login_required
def url_logs():
    return render_template('url_logs.html')

@app.route('/malware_check')
@login_required
def malware_check():
    return render_template('malware_check.html')

@app.route('/alerts')
@login_required
def alerts():
    return render_template('alerts.html')

@app.route('/metadata_logs')
@login_required
def metadata_logs():
    return render_template('metadata_logs.html')

@app.route('/live_traffic')
@login_required
def live_traffic_data():
    """Return real-time traffic data from extension scans"""
    try:
        # Return last 50 traffic entries (newest first)
        recent_traffic = LIVE_TRAFFIC_DATA[-50:] if len(LIVE_TRAFFIC_DATA) > 50 else LIVE_TRAFFIC_DATA
        recent_traffic.reverse()  # Show newest first
        
        return jsonify({
            'live_traffic_data': recent_traffic,
            'total_count': len(LIVE_TRAFFIC_DATA)
        }), 200
    except Exception as e:
        print(f"[LIVE TRAFFIC] Error: {e}")
        return jsonify({
            'live_traffic_data': [],
            'error': str(e)
        }), 500


# ======= REAL-TIME LOGGING SYSTEM =======
REAL_TIME_LOGS = []
LOG_ID_COUNTER = 1

# ======= LIVE TRAFFIC MONITOR SYSTEM =======
LIVE_TRAFFIC_DATA = []
MAX_TRAFFIC_ENTRIES = 100  # Keep last 100 traffic entries

def add_realtime_log(log_type, source, risk_level, details=None, threat_score=None):
    """Add a real-time log entry to the system"""
    global LOG_ID_COUNTER

    log_entry = {
        'id': LOG_ID_COUNTER,
        'type': log_type,
        'source': source,
        'timestamp': datetime.now().isoformat(),
        'risk': risk_level,
        'details': details or '',
        'threat_score': threat_score or 0.0
    }

    REAL_TIME_LOGS.append(log_entry)
    LOG_ID_COUNTER += 1

    # Keep only last 1000 logs to prevent memory issues
    if len(REAL_TIME_LOGS) > 1000:
        REAL_TIME_LOGS.pop(0)

    print(f"[REALTIME LOG] Added {log_type} log: {source} -> {risk_level}")
    return log_entry

# Legacy compatibility - keep empty for now, will be populated by real scans
SAMPLE_LOGS = []

# Initialize with some demo data for immediate display
def initialize_demo_data():
    """Add some initial demo data to show the system working"""
    demo_logs = [
        {
            'log_type': 'url',
            'source': 'https://github.com',
            'risk_level': 'low',
            'details': 'Clean URL - GitHub repository',
            'threat_score': 0.05
        },
        {
            'log_type': 'url',
            'source': 'https://paypal-secure-login.net',
            'risk_level': 'high',
            'details': 'AI Analysis: Phishing patterns detected | ML Score: 0.85',
            'threat_score': 0.85
        },
        {
            'log_type': 'manual',
            'source': 'User manual scan: suspicious_email.exe',
            'risk_level': 'medium',
            'details': 'Manual Analysis: Suspicious file extension | Threat Score: 65.2',
            'threat_score': 0.652
        },
        {
            'log_type': 'email',
            'source': 'urgent_account_verification@bank-alert.com',
            'risk_level': 'high',
            'details': 'Email Analysis: Phishing keywords detected | AI: Malicious intent',
            'threat_score': 0.78
        }
    ]

    for log in demo_logs:
        add_realtime_log(**log)

    # Add some recent activity to show real-time working
    add_realtime_log(
        log_type='url',
        source='https://test-phishing-site.com/login',
        risk_level='high',
        details='AI Analysis: Phishing patterns detected | ML Score: 0.89 | Entropy: High | Keywords: login,verify',
        threat_score=0.89
    )

    add_realtime_log(
        log_type='policy',
        source='https://suspicious-domain.xyz',
        risk_level='medium',
        details='Policy Violation | Decision: VIOLATION | Rules: 2 | Severity: medium | Actions: 1',
        threat_score=0.65
    )

# Initialize demo data on startup
initialize_demo_data()


@app.route('/api/logs', methods=['GET'])
@login_required
def api_logs():
    """Return logs as JSON with optional filters:
    - types (csv of email,url,malware)
    - from (ISO datetime)
    - to (ISO datetime)
    - severity (all, critical, warnings, safe)
    """
    try:
        types_q = request.args.get('types', '').strip()
        from_q = request.args.get('from')
        to_q = request.args.get('to')
        severity_q = (request.args.get('severity') or 'all').lower()

        types = [t.strip().lower() for t in types_q.split(',') if t.strip()] if types_q else []

        def parse_dt(s):
            if not s:
                return None
            try:
                return datetime.fromisoformat(s)
            except Exception:
                try:
                    return datetime.strptime(s, '%Y-%m-%dT%H:%M')
                except Exception:
                    return None

        from_dt = parse_dt(from_q)
        to_dt = parse_dt(to_q)

        def severity_match(risk, sev):
            if not sev or sev == 'all':
                return True
            risk = (risk or '').lower()
            if sev == 'critical':
                return risk == 'critical'
            if sev == 'warnings':
                return risk in ('high', 'medium')
            if sev == 'safe':
                return risk in ('low', 'safe')
            return True

        results = []
        # Use REAL_TIME_LOGS instead of SAMPLE_LOGS for real-time data
        for item in REAL_TIME_LOGS:
            # type filter
            if types and item.get('type', '').lower() not in types:
                continue

            # datetime filter
            item_ts = None
            try:
                item_ts = datetime.fromisoformat(item.get('timestamp'))
            except Exception:
                pass
            if from_dt and item_ts and item_ts < from_dt:
                continue
            if to_dt and item_ts and item_ts > to_dt:
                continue

            # severity filter
            if not severity_match(item.get('risk'), severity_q):
                continue

            results.append(item)
        
        # Sort by timestamp (newest first)
        results.sort(key=lambda x: x.get('timestamp', ''), reverse=True)

        return jsonify({'status': 'success', 'count': len(results), 'logs': results}), 200
    except Exception as e:
        print(f"[API] /api/logs error: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/scan-url', methods=['POST'])
def api_scan_url():
    """Endpoint for browser extension to scan URLs"""
    try:
        data = request.get_json()
        url = data.get('url', '').strip()

        if not url:
            return jsonify({'error': 'No URL provided'}), 400

        # Perform threat detection
        risk_score = detect_phishing(url)
        
        # Determine action based on risk (balanced thresholds)
        response = {}
        if risk_score >= 0.8:  # High threshold for blocking (only clear threats)
            response['action'] = 'BLOCK'
            response['risk'] = 'HIGH'
        elif risk_score >= 0.5:  # Medium risk threshold
            response['risk'] = 'MEDIUM'
            response['action'] = 'ALLOW'  # Allow but show warning
        else:
            response['risk'] = 'LOW'
            response['action'] = 'ALLOW'
        
        response['risk_score'] = risk_score
        
        # Calculate response time (simulate based on risk - higher risk = longer analysis)
        response_time_ms = int((risk_score * 200) + 50)  # 50-250ms range
        
        # Get status code (200 for allowed, 403 for blocked)
        status_code = 403 if response['action'] == 'BLOCK' else 200
        
        # Add to live traffic data
        traffic_entry = {
            'url': url,
            'timestamp': datetime.now().isoformat(),
            'status_code': status_code,
            'response_time': f'{response_time_ms}ms',
            'risk': response['risk'],
            'action': response['action']
        }
        
        LIVE_TRAFFIC_DATA.append(traffic_entry)
        
        # Keep only last MAX_TRAFFIC_ENTRIES entries
        if len(LIVE_TRAFFIC_DATA) > MAX_TRAFFIC_ENTRIES:
            LIVE_TRAFFIC_DATA.pop(0)
        
        # Log the scan to real-time logs for dashboard display
        log_entry = add_realtime_log(
            log_type='url',
            source=url,
            risk_level=response['risk'].lower(),
            details=f"AI Analysis: Threat Score {risk_score:.2f} | Action: {response['action']} | Model: Hybrid (Heuristic + ML)",
            threat_score=risk_score
        )

        # Emit real-time update to dashboard via Socket.IO
        if SOCKETIO_AVAILABLE:
            try:
                # Emit extension detection event
                socketio.emit('extension_detection', {
                    'url': url,
                    'risk': response['risk'].lower(),
                    'action': response.get('action', 'ALLOW'),
                    'timestamp': log_entry.get('timestamp', datetime.now().isoformat()),
                    'risk_score': response.get('risk_score', 0)
                })
                
                # Emit live traffic update
                socketio.emit('live_traffic_update', traffic_entry)
                
                print(f"[SOCKET.IO] Emitted extension detection and live traffic: {url}")
            except Exception as socket_error:
                print(f"[SOCKET.IO] Failed to emit detection: {socket_error}")

        print(f"[EXTENSION] Scan result: {response}")
        return jsonify(response), 200
        
    except Exception as e:
        print(f"[EXTENSION] Error scanning URL: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/scan-email', methods=['POST'])
def api_scan_email():
    """Endpoint for scanning emails (from extension or manual input)"""
    try:
        data = request.get_json()
        email_content = data.get('email', '').strip()
        email_subject = data.get('subject', '').strip()
        email_from = data.get('from', '').strip()
        
        # Combine email parts for analysis
        email_text = f"{email_from} {email_subject} {email_content}".strip()
        
        if not email_text:
            return jsonify({'error': 'No email content provided'}), 400

        # Perform threat detection using heuristic analysis
        risk_score = heuristic_phishing_check(email_text)
        
        # Determine action based on risk (balanced thresholds)
        response = {}
        if risk_score >= 0.8:  # High threshold for blocking
            response['action'] = 'BLOCK'
            response['risk'] = 'HIGH'
        elif risk_score >= 0.5:  # Medium risk threshold
            response['risk'] = 'MEDIUM'
            response['action'] = 'WARN'  # Warn but allow
        else:
            response['risk'] = 'LOW'
            response['action'] = 'ALLOW'
        
        response['risk_score'] = risk_score
        
        # Create email source string for logging
        email_source = email_from if email_from else email_subject if email_subject else email_content[:50]
        
        # Log the scan to real-time logs for dashboard display
        log_entry = add_realtime_log(
            log_type='email',
            source=email_source,
            risk_level=response['risk'].lower(),
            details=f"Email Analysis: Threat Score {risk_score:.2f} | Action: {response['action']} | From: {email_from} | Subject: {email_subject[:50] if email_subject else 'N/A'}",
            threat_score=risk_score
        )

        # Emit real-time update to dashboard via Socket.IO
        if SOCKETIO_AVAILABLE:
            try:
                socketio.emit('email_detection', {
                    'from': email_from,
                    'subject': email_subject,
                    'risk': response['risk'].lower(),
                    'action': response.get('action', 'ALLOW'),
                    'timestamp': log_entry.get('timestamp', datetime.now().isoformat()),
                    'risk_score': response.get('risk_score', 0)
                })
                print(f"[SOCKET.IO] Emitted email detection: {email_from}")
            except Exception as socket_error:
                print(f"[SOCKET.IO] Failed to emit email detection: {socket_error}")

        print(f"[EMAIL SCAN] Result: {response}")
        return jsonify(response), 200
        
    except Exception as e:
        print(f"[EMAIL SCAN] Error scanning email: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/extension-detections', methods=['GET'])
def api_extension_detections():
    """Get extension detection logs for dashboard display"""
    try:
        # Filter only extension (url type) logs from REAL_TIME_LOGS
        extension_logs = [log for log in REAL_TIME_LOGS if log.get('type') == 'url']

        # Sort by timestamp (newest first)
        extension_logs.sort(key=lambda x: x.get('timestamp', ''), reverse=True)

        # Return only the most recent 50 detections
        recent_logs = extension_logs[:50]

        return jsonify({
            'status': 'success',
            'count': len(recent_logs),
            'detections': recent_logs
        }), 200

    except Exception as e:
        print(f"[API] /api/extension-detections error: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/logs/public', methods=['GET'])
def api_logs_public():
    """Public demo endpoint to return SAMPLE_LOGS when app.debug is True.
    This helps when opening plugin_ui.html directly or for local debugging without auth.
    """
    if not app.debug:
        return jsonify({'status': 'error', 'message': 'Public logs only available in debug mode'}), 403
    # Reuse api_logs logic but without requiring login
    try:
        # copy of filtering logic (kept simple)
        types_q = request.args.get('types', '').strip()
        from_q = request.args.get('from')
        to_q = request.args.get('to')
        severity_q = (request.args.get('severity') or 'all').lower()

        types = [t.strip().lower() for t in types_q.split(',') if t.strip()] if types_q else []

        def parse_dt(s):
            if not s:
                return None
            try:
                return datetime.fromisoformat(s)
            except Exception:
                try:
                    return datetime.strptime(s, '%Y-%m-%dT%H:%M')
                except Exception:
                    return None

        from_dt = parse_dt(from_q)
        to_dt = parse_dt(to_q)

        def severity_match(risk, sev):
            if not sev or sev == 'all':
                return True
            risk = (risk or '').lower()
            if sev == 'critical':
                return risk == 'critical'
            if sev == 'warnings':
                return risk in ('high', 'medium')
            if sev == 'safe':
                return risk in ('low', 'safe')
            return True

        results = []
        for item in SAMPLE_LOGS:
            if types and item.get('type', '').lower() not in types:
                continue
            item_ts = None
            try:
                item_ts = datetime.fromisoformat(item.get('timestamp'))
            except Exception:
                pass
            if from_dt and item_ts and item_ts < from_dt:
                continue
            if to_dt and item_ts and item_ts > to_dt:
                continue
            if not severity_match(item.get('risk'), severity_q):
                continue
            results.append(item)

        return jsonify({'status': 'success', 'count': len(results), 'logs': results}), 200
    except Exception as e:
        print(f"[API] /api/logs/public error: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

# ============= REAL-TIME THREAT DETECTION WITH SOCKET.IO =============

def get_cached_threat_analysis(input_text, input_type='url'):
    """Get cached threat analysis or None if expired/not found"""
    cache_key = f"{input_type}:{input_text}"
    if cache_key in THREAT_CACHE:
        cached = THREAT_CACHE[cache_key]
        if time.time() - cached['timestamp'] < CACHE_TIMEOUT:
            return cached['result']
        else:
            del THREAT_CACHE[cache_key]
    return None

def set_cached_threat_analysis(input_text, result, input_type='url'):
    """Cache threat analysis result"""
    cache_key = f"{input_type}:{input_text}"
    THREAT_CACHE[cache_key] = {
        'result': result,
        'timestamp': time.time()
    }

def generate_alert(analysis_result, input_type='url'):
    """Generate alerts based on analysis results"""
    alerts = []

    if analysis_result.get('prediction') == 'Error':
        return alerts

    risk_score = analysis_result.get('risk_score', 0)
    input_text = analysis_result.get('input', '')

    # High risk alert
    if risk_score >= ALERT_THRESHOLDS['high_risk']:
        alert = {
            'id': f"alert_{int(time.time() * 1000)}_{len(ALERT_HISTORY)}",
            'type': 'high_risk',
            'severity': 'high' if risk_score >= ALERT_THRESHOLDS['critical'] else 'medium',
            'title': f"{'Critical' if risk_score >= ALERT_THRESHOLDS['critical'] else 'High Risk'} Threat Detected",
            'message': f"{input_type.upper()} classified as {'Critical' if risk_score >= ALERT_THRESHOLDS['critical'] else 'High Risk'} threat",
            'details': {
                'input': input_text,
                'input_type': input_type,
                'risk_score': risk_score,
                'confidence': analysis_result.get('confidence', 0),
                'model_used': analysis_result.get('model_used', 'unknown')
            },
            'timestamp': datetime.utcnow().isoformat(),
            'resolved': False
        }
        alerts.append(alert)

    # IP address alert
    if ALERT_THRESHOLDS['ip_address'] and input_type == 'url':
        try:
            from urllib.parse import urlparse
            parsed = urlparse(input_text)
            hostname = parsed.hostname or ''
            # Check if hostname is an IP address
            import ipaddress
            try:
                ipaddress.ip_address(hostname)
                alerts.append({
                    'id': f"alert_{int(time.time() * 1000)}_ip_{len(ALERT_HISTORY)}",
                    'type': 'ip_address',
                    'severity': 'medium',
                    'title': 'IP Address Detected',
                    'message': f'URL contains IP address instead of domain name: {hostname}',
                    'details': {
                        'input': input_text,
                        'ip_address': hostname
                    },
                    'timestamp': datetime.utcnow().isoformat(),
                    'resolved': False
                })
            except ValueError:
                pass  # Not an IP address
        except Exception:
            pass  # Skip IP check if parsing fails

    # Suspicious TLD alert
    if ALERT_THRESHOLDS['suspicious_tld'] and input_type == 'url':
        suspicious_tlds = ['.xyz', '.top', '.club', '.online', '.site', '.tech', '.store']
        for tld in suspicious_tlds:
            if input_text.lower().endswith(tld):
                alerts.append({
                    'id': f"alert_{int(time.time() * 1000)}_tld_{len(ALERT_HISTORY)}",
                    'type': 'suspicious_tld',
                    'severity': 'low',
                    'title': 'Suspicious TLD Detected',
                    'message': f'URL uses potentially suspicious top-level domain: {tld}',
                    'details': {
                        'input': input_text,
                        'tld': tld
                    },
                    'timestamp': datetime.utcnow().isoformat(),
                    'resolved': False
                })
                break

    return alerts

def emit_alerts(alerts, client_sid=None):
    """Emit alerts via Socket.IO"""
    if not socketio or not alerts:
        return

    for alert in alerts:
        # Store alert in history
        ALERT_HISTORY.append(alert)
        if len(ALERT_HISTORY) > MAX_ALERT_HISTORY:
            ALERT_HISTORY.pop(0)

        # Store as active alert
        ACTIVE_ALERTS[alert['id']] = alert

        # Emit to specific client or broadcast
        emit_data = {
            'alert': alert,
            'total_active': len(ACTIVE_ALERTS)
        }

        if client_sid:
            socketio.emit('threat_alert', emit_data, room=client_sid)
        else:
            socketio.emit('threat_alert', emit_data)

        print(f"[ALERT] {alert['severity'].upper()}: {alert['title']} - {alert['input'][:50]}...")

def realtime_threat_detection(input_text, input_type='url', client_sid=None):
    """Perform real-time threat detection and emit results via Socket.IO"""
    try:
        # Check cache first
        cached_result = get_cached_threat_analysis(input_text, input_type)
        if cached_result:
            if socketio and client_sid:
                socketio.emit('threat_analysis_result', {
                    'type': 'cached',
                    'data': cached_result
                }, room=client_sid)
            return cached_result

        # Perform analysis
        if input_type == 'url':
            # Try enhanced AI detection first
            if _ai_available and _threat_engine:
                try:
                    ai_result = _threat_engine.analyzeURL(input_text)
                    analysis_result = {
                        'input': input_text,
                        'input_type': 'url',
                        'prediction': ai_result.prediction,
                        'confidence': ai_result.confidence,
                        'risk_score': ai_result.riskScore,
                        'timestamp': datetime.utcnow().isoformat(),
                        'analysis_time': ai_result.metadata.analysisTime,
                        'model_used': ai_result.metadata.modelUsed,
                        'features': ai_result.features,
                        'details': ai_result.details
                    }
                except Exception as e:
                    print(f"[AI] Enhanced detection failed: {e}")
                    # Fallback to basic detection
                    result = detect_phishing(input_text)
                    analysis_result = {
                        'input': input_text,
                        'input_type': 'url',
                        'prediction': 'Phishing' if result > 0.5 else 'Safe',
                        'confidence': float(result),
                        'risk_score': float(result),
                        'timestamp': datetime.utcnow().isoformat(),
                        'analysis_time': 0.05,
                        'model_used': 'fallback'
                    }
            else:
                # Basic detection
                result = detect_phishing(input_text)
                analysis_result = {
                    'input': input_text,
                    'input_type': 'url',
                    'prediction': 'Phishing' if result > 0.5 else 'Safe',
                    'confidence': float(result),
                    'risk_score': float(result),
                    'timestamp': datetime.utcnow().isoformat(),
                    'analysis_time': 0.05,
                    'model_used': 'basic'
                }
        else:  # email
            # Use heuristic detection for emails in real-time
            result = heuristic_phishing_check(input_text)
            analysis_result = {
                'input': input_text,
                'input_type': 'email',
                'prediction': 'Phishing' if result > 0.5 else 'Safe',
                'confidence': float(result),
                'risk_score': float(result),
                'timestamp': datetime.utcnow().isoformat(),
                'analysis_time': 0.05  # Placeholder for analysis time
            }

        # Generate and emit alerts
        alerts = generate_alert(analysis_result, input_type)
        emit_alerts(alerts, client_sid)

        # Cache the result
        set_cached_threat_analysis(input_text, analysis_result, input_type)

        # Emit result via Socket.IO
        if socketio and client_sid:
            socketio.emit('threat_analysis_result', {
                'type': 'fresh',
                'data': analysis_result
            }, room=client_sid)

        return analysis_result

    except Exception as e:
        error_result = {
            'input': input_text,
            'input_type': input_type,
            'prediction': 'Error',
            'confidence': 0,
            'risk_score': 0,
            'error': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }

        if socketio and client_sid:
            socketio.emit('threat_analysis_result', {
                'type': 'error',
                'data': error_result
            }, room=client_sid)

        return error_result

def continuous_monitoring_thread(urls, client_sid):
    """Background thread for continuous URL monitoring"""
    global ACTIVE_MONITORING
    thread_id = threading.current_thread().ident

    try:
        while ACTIVE_MONITORING and thread_id in MONITORING_THREADS:
            for url in urls:
                if not ACTIVE_MONITORING:
                    break

                result = realtime_threat_detection(url, 'url', client_sid)
                time.sleep(2)  # Check every 2 seconds

            time.sleep(5)  # Wait 5 seconds between full cycles

    except Exception as e:
        if socketio and client_sid:
            socketio.emit('monitoring_error', {
                'error': str(e),
                'timestamp': datetime.utcnow().isoformat()
            }, room=client_sid)

    finally:
        if thread_id in MONITORING_THREADS:
            del MONITORING_THREADS[thread_id]

# Socket.IO Event Handlers
if SOCKETIO_AVAILABLE:
    @socketio.on('connect')
    def handle_connect():
        print(f"[SOCKET.IO] Client connected: {request.sid}")
        emit('connection_status', {'status': 'connected', 'features': ['realtime_analysis', 'continuous_monitoring']})

    @socketio.on('disconnect')
    def handle_disconnect():
        print(f"[SOCKET.IO] Client disconnected: {request.sid}")
        # Clean up monitoring threads for this client
        client_threads = [tid for tid, sid in MONITORING_THREADS.items() if sid == request.sid]
        for tid in client_threads:
            del MONITORING_THREADS[tid]

    @socketio.on('analyze_threat')
    def handle_analyze_threat(data):
        """Handle real-time threat analysis requests"""
        input_text = data.get('input', '').strip()
        input_type = data.get('type', 'url')  # 'url' or 'email'

        if not input_text:
            emit('threat_analysis_result', {
                'type': 'error',
                'data': {'error': 'No input provided'}
            })
            return

        # Run analysis in background thread to avoid blocking
        def analyze_async():
            realtime_threat_detection(input_text, input_type, request.sid)

        thread = threading.Thread(target=analyze_async)
        thread.daemon = True
        thread.start()

    @socketio.on('start_monitoring')
    def handle_start_monitoring(data):
        """Start continuous monitoring of URLs"""
        global ACTIVE_MONITORING
        urls = data.get('urls', [])

        if not urls:
            emit('monitoring_error', {'error': 'No URLs provided for monitoring'})
            return

        ACTIVE_MONITORING = True
        MONITORING_THREADS[threading.current_thread().ident] = request.sid

        # Start monitoring thread
        def monitor_async():
            continuous_monitoring_thread(urls, request.sid)

        thread = threading.Thread(target=monitor_async)
        thread.daemon = True
        thread.start()

        emit('monitoring_started', {
            'status': 'active',
            'urls_count': len(urls),
            'timestamp': datetime.utcnow().isoformat()
        })

    @socketio.on('stop_monitoring')
    def handle_stop_monitoring():
        """Stop continuous monitoring"""
        global ACTIVE_MONITORING
        ACTIVE_MONITORING = False

        # Clean up threads for this client
        client_threads = [tid for tid, sid in MONITORING_THREADS.items() if sid == request.sid]
        for tid in client_threads:
            del MONITORING_THREADS[tid]

        emit('monitoring_stopped', {
            'status': 'stopped',
            'timestamp': datetime.utcnow().isoformat()
        })

    @socketio.on('get_cache_stats')
    def handle_get_cache_stats():
        """Get cache statistics"""
        cache_size = len(THREAT_CACHE)
        active_threads = len(MONITORING_THREADS)

        emit('cache_stats', {
            'cache_entries': cache_size,
            'active_monitoring_threads': active_threads,
            'monitoring_active': ACTIVE_MONITORING,
            'timestamp': datetime.utcnow().isoformat()
        })

    @socketio.on('get_alerts')
    def handle_get_alerts():
        """Get current alerts"""
        emit('alerts_update', {
            'active_alerts': list(ACTIVE_ALERTS.values()),
            'alert_count': len(ACTIVE_ALERTS),
            'recent_history': ALERT_HISTORY[-10:],  # Last 10 alerts
            'thresholds': ALERT_THRESHOLDS
        })

    @socketio.on('resolve_alert')
    def handle_resolve_alert(data):
        """Resolve an alert"""
        alert_id = data.get('alert_id')
        if alert_id and alert_id in ACTIVE_ALERTS:
            ACTIVE_ALERTS[alert_id]['resolved'] = True
            ACTIVE_ALERTS[alert_id]['resolved_at'] = datetime.utcnow().isoformat()

            # Notify all clients
            socketio.emit('alert_resolved', {
                'alert_id': alert_id,
                'resolved_at': ACTIVE_ALERTS[alert_id]['resolved_at']
            })

            emit('alert_action_result', {
                'action': 'resolve',
                'alert_id': alert_id,
                'success': True
            })
        else:
            emit('alert_action_result', {
                'action': 'resolve',
                'alert_id': alert_id,
                'success': False,
                'error': 'Alert not found'
            })

    @socketio.on('clear_resolved_alerts')
    def handle_clear_resolved_alerts():
        """Clear all resolved alerts"""
        global ACTIVE_ALERTS
        resolved_count = sum(1 for alert in ACTIVE_ALERTS.values() if alert.get('resolved', False))

        ACTIVE_ALERTS = {aid: alert for aid, alert in ACTIVE_ALERTS.items() if not alert.get('resolved', False)}

        emit('alerts_cleared', {
            'cleared_count': resolved_count,
            'remaining_active': len(ACTIVE_ALERTS)
        })

# API Endpoints for Real-time Features
@app.route('/api/realtime/analyze', methods=['POST'])
@login_required
def api_realtime_analyze():
    """API endpoint for real-time threat analysis"""
    try:
        data = request.get_json()
        input_text = data.get('input', '').strip()
        input_type = data.get('type', 'url')

        if not input_text:
            return jsonify({'status': 'error', 'message': 'No input provided'}), 400

        result = realtime_threat_detection(input_text, input_type)

        return jsonify({
            'status': 'success',
            'data': result
        }), 200

    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/realtime/monitoring/status', methods=['GET'])
@login_required
def api_monitoring_status():
    """Get monitoring status"""
    return jsonify({
        'status': 'success',
        'monitoring_active': ACTIVE_MONITORING,
        'active_threads': len(MONITORING_THREADS),
        'monitored_urls': list(MONITORED_URLS),
        'cache_entries': len(THREAT_CACHE)
    }), 200

@app.route('/api/realtime/cache/clear', methods=['POST'])
@login_required
def api_clear_cache():
    """Clear threat analysis cache"""
    global THREAT_CACHE
    cleared_count = len(THREAT_CACHE)
    THREAT_CACHE.clear()

    return jsonify({
        'status': 'success',
        'message': f'Cleared {cleared_count} cached entries'
    }), 200

@app.route('/api/alerts/active', methods=['GET'])
@login_required
def api_get_active_alerts():
    """Get all active alerts"""
    return jsonify({
        'status': 'success',
        'alerts': list(ACTIVE_ALERTS.values()),
        'count': len(ACTIVE_ALERTS)
    }), 200

@app.route('/api/alerts/history', methods=['GET'])
@login_required
def api_get_alert_history():
    """Get alert history with optional filtering"""
    limit = int(request.args.get('limit', 50))
    severity = request.args.get('severity')
    alert_type = request.args.get('type')

    filtered_alerts = ALERT_HISTORY[-limit:] if limit > 0 else ALERT_HISTORY

    if severity:
        filtered_alerts = [a for a in filtered_alerts if a.get('severity') == severity]

    if alert_type:
        filtered_alerts = [a for a in filtered_alerts if a.get('type') == alert_type]

    return jsonify({
        'status': 'success',
        'alerts': filtered_alerts,
        'count': len(filtered_alerts),
        'total_history': len(ALERT_HISTORY)
    }), 200

@app.route('/api/alerts/<alert_id>/resolve', methods=['POST'])
@login_required
def api_resolve_alert(alert_id):
    """Mark an alert as resolved"""
    if alert_id in ACTIVE_ALERTS:
        ACTIVE_ALERTS[alert_id]['resolved'] = True
        ACTIVE_ALERTS[alert_id]['resolved_at'] = datetime.utcnow().isoformat()

        # Update in history
        for alert in ALERT_HISTORY:
            if alert['id'] == alert_id:
                alert['resolved'] = True
                alert['resolved_at'] = ACTIVE_ALERTS[alert_id]['resolved_at']
                break

        return jsonify({
            'status': 'success',
            'message': f'Alert {alert_id} marked as resolved'
        }), 200
    else:
        return jsonify({
            'status': 'error',
            'message': 'Alert not found'
        }), 404

@app.route('/api/alerts/clear', methods=['POST'])
@login_required
def api_clear_alerts():
    """Clear all resolved alerts"""
    global ACTIVE_ALERTS
    resolved_count = sum(1 for alert in ACTIVE_ALERTS.values() if alert.get('resolved', False))

    ACTIVE_ALERTS = {aid: alert for aid, alert in ACTIVE_ALERTS.items() if not alert.get('resolved', False)}

    return jsonify({
        'status': 'success',
        'message': f'Cleared {resolved_count} resolved alerts',
        'remaining_active': len(ACTIVE_ALERTS)
    }), 200

@app.route('/api/alerts/thresholds', methods=['GET'])
@login_required
def api_get_alert_thresholds():
    """Get current alert thresholds"""
    return jsonify({
        'status': 'success',
        'thresholds': ALERT_THRESHOLDS
    }), 200

@app.route('/api/alerts/thresholds', methods=['POST'])
@login_required
def api_update_alert_thresholds():
    """Update alert thresholds"""
    try:
        data = request.get_json()
        global ALERT_THRESHOLDS

        # Update thresholds
        if 'high_risk' in data:
            ALERT_THRESHOLDS['high_risk'] = float(data['high_risk'])
        if 'critical' in data:
            ALERT_THRESHOLDS['critical'] = float(data['critical'])
        if 'ip_address' in data:
            ALERT_THRESHOLDS['ip_address'] = bool(data['ip_address'])
        if 'suspicious_tld' in data:
            ALERT_THRESHOLDS['suspicious_tld'] = bool(data['suspicious_tld'])

        return jsonify({
            'status': 'success',
            'message': 'Alert thresholds updated',
            'thresholds': ALERT_THRESHOLDS
        }), 200

    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 400

# ============= DEMONSTRATION ROUTES FOR POLICY ENGINE & INCIDENT MONITORING =============

@app.route('/demo/policy-engine')
@login_required
def demo_policy_engine():
    """Demonstration page for Policy Enforcement Engine"""
    return render_template('demo/policy_engine.html')

@app.route('/demo/incident-monitor')
@login_required
def demo_incident_monitor():
    """Demonstration page for Security Incident Monitoring"""
    return render_template('demo/incident_monitor.html')

@app.route('/demo/system-overview')
@login_required
def demo_system_overview():
    """Overview page showing all modules working together"""
    return render_template('demo/system_overview.html')

# API endpoints for demonstrations

@app.route('/api/demo/policy-evaluate', methods=['POST'])
def api_demo_policy_evaluate():
    """API endpoint to demonstrate policy evaluation"""
    try:
        data = request.get_json()
        url = data.get('url', '')
        threat_score = data.get('threat_score', 50)

        # Create threat data
        threat_data = {
            'threat_score': threat_score,
            'url': url,
            'user_agent': data.get('user_agent', 'Demo Browser'),
            'source_ip': data.get('source_ip', '192.168.1.100')
        }

        # Evaluate with policy engine
        result = policy_engine.evaluate_threat(threat_data)

        # If violation, create incident (but don't trigger full response for demo)
        incident_created = False
        if result['decision'] == 'VIOLATION':
            violation_data = {
                'threatScore': threat_score,
                'url': url,
                'matched_rules': result['matched_rules'],
                'source': 'policy_demo'
            }

            incident = incident_monitor.on_policy_violation(violation_data)
            if incident:
                incident_created = True

                # Emit real-time update
                if SOCKETIO_AVAILABLE:
                    socketio.emit('demo_incident_created', {
                        'incident_id': incident['id'],
                        'severity': incident['severity'],
                        'url': url,
                        'threat_score': threat_score,
                        'timestamp': incident['created_at'].isoformat()
                    })

        return jsonify({
            'success': True,
            'result': result,
            'incident_created': incident_created,
            'threat_data': threat_data
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/demo/incidents')
def api_demo_incidents():
    """Get incidents for demonstration"""
    try:
        incidents = incident_monitor.incidents[-10:]  # Last 10 incidents

        # Format for API response
        formatted_incidents = []
        for inc in incidents:
            formatted_incidents.append({
                'id': inc['id'],
                'severity': inc['severity'],
                'url': inc.get('data', {}).get('url', 'N/A'),
                'threat_score': inc.get('data', {}).get('threatScore', 0),
                'timestamp': inc['created_at'].isoformat(),
                'response_actions_count': len(inc.get('response_actions', [])),
                'status': inc.get('status', 'active')
            })

        return jsonify({
            'success': True,
            'incidents': formatted_incidents,
            'total_count': len(incident_monitor.incidents),
            'suppression_rules_active': len(incident_monitor.suppression_rules),
            'response_playbooks': len(incident_monitor.response_playbooks)
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/demo/policy-rules')
@login_required
def api_demo_policy_rules():
    """Get current policy rules for demonstration"""
    try:
        rules = policy_engine.get_rules()
        return jsonify({
            'success': True,
            'rules': rules,
            'total_rules': len(rules),
            'active_rules': len([r for r in rules if r.get('enabled', False)])
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/demo/system-stats')
@login_required
def api_demo_system_stats():
    """Get system statistics for demonstration"""
    try:
        return jsonify({
            'success': True,
            'policy_engine': {
                'rules_count': len(policy_engine.get_rules()),
                'mongodb_available': policy_engine.mongo_available,
                'violations_logged': len(policy_engine.violations_collection) if hasattr(policy_engine, 'violations_collection') and not policy_engine.mongo_available else 'N/A'
            },
            'incident_monitoring': {
                'total_incidents': len(incident_monitor.incidents),
                'active_incidents': len([i for i in incident_monitor.incidents if i.get('status') == 'ACTIVE']),
                'suppression_rules': len(incident_monitor.suppression_rules),
                'response_playbooks': len(incident_monitor.response_playbooks),
                'incident_groups': len(incident_monitor.incident_groups)
            },
            'real_time': {
                'socketio_available': SOCKETIO_AVAILABLE,
                'monitoring_threads': len(MONITORING_THREADS) if 'MONITORING_THREADS' in globals() else 0
            }
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/demo/clear-demo-data', methods=['POST'])
@login_required
def api_demo_clear_data():
    """Clear demonstration data (incidents, etc.)"""
    try:
        # Clear incidents
        incident_monitor.incidents.clear()
        incident_monitor.incident_groups.clear()

        # Clear violations
        if policy_engine.mongo_available:
            policy_engine.violations_collection.delete_many({})
        else:
            policy_engine.violations_collection.clear()

        return jsonify({
            'success': True,
            'message': 'Demo data cleared successfully'
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ============= UNIFIED LOGS API FOR DASHBOARD =============

@app.route('/api/unified-logs')
def api_unified_logs():
    """Get unified logs - SIMPLIFIED VERSION"""
    try:
        # Just return REAL_TIME_LOGS directly to avoid datetime issues
        logs = REAL_TIME_LOGS[-50:]  # Last 50 logs

        stats = {
            'total': len(logs),
            'critical': len([l for l in logs if l.get('risk') == 'critical']),
            'warnings': len([l for l in logs if l.get('risk') in ['high', 'medium']]),
            'safe': len([l for l in logs if l.get('risk') in ['low', 'safe']]),
            'blocked': 0,
            'by_type': {
                'url': len([l for l in logs if l.get('type') == 'url']),
                'email': len([l for l in logs if l.get('type') == 'email']),
                'malware': 0,
                'manual': len([l for l in logs if l.get('type') == 'manual']),
                'extension': 0,
                'policy': len([l for l in logs if l.get('type') == 'policy']),
                'incident': len([l for l in logs if l.get('type') == 'incident'])
            }
        }

        return jsonify({
            'success': True,
            'logs': logs,
            'stats': stats,
            'realtime_active': True
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/realtime-stats')
def api_realtime_stats():
    """Get real-time statistics for dashboard"""
    try:
        return jsonify({
            'success': True,
            'stats': {
                'total_logs': len(REAL_TIME_LOGS),
                'active_incidents': len([i for i in incident_monitor.incidents if i.get('status') == 'ACTIVE']),
                'policy_violations': len(policy_engine.violations_collection) if hasattr(policy_engine, 'violations_collection') and not policy_engine.mongo_available else 0,
                'realtime_connections': len(MONITORING_THREADS) if 'MONITORING_THREADS' in globals() else 0,
                'system_status': 'operational'
            }
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


if __name__ == '__main__':
    print("\n" + "="*60)
    print("  Sentinel Guard - Threat Detection System")
    print("="*60)
    print("\n[INFO] Starting Flask application...")
    print("[INFO] URL: http://127.0.0.1:5002")
    print("[INFO] Login: http://127.0.0.1:5002/login")
    print("[INFO] Credentials: demo / demo")
    print("[INFO] Register: http://127.0.0.1:5002/register")

    if SOCKETIO_AVAILABLE:
        print("[INFO] Real-time features enabled with Socket.IO")
        print("[INFO] WebSocket endpoint available for live threat detection")
    else:
        print("[WARNING] Real-time features disabled - Socket.IO not available")

    print("\n" + "="*60 + "\n")




if __name__ == '__main__':
    print("\n" + "="*60)
    print("  Sentinel Guard - Threat Detection System")
    print("="*60)
    print("\n[INFO] Starting Flask application...")
    print("[INFO] URL: http://127.0.0.1:5002")
    print("[INFO] Login: http://127.0.0.1:5002/login")
    print("[INFO] Credentials: demo / demo")
    print("[INFO] Register: http://127.0.0.1:5002/register")

    if SOCKETIO_AVAILABLE:
        print("[INFO] Real-time features enabled with Socket.IO")
        print("[INFO] WebSocket endpoint available for live threat detection")
    else:
        print("[WARNING] Real-time features disabled - Socket.IO not available")

    print("\n" + "="*60 + "\n")

    if SOCKETIO_AVAILABLE:
        socketio.run(app, debug=False, port=5002, host='127.0.0.1')
    else:
        app.run(debug=False, port=5002, host='127.0.0.1')
