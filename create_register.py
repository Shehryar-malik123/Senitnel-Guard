content = '''<!DOCTYPE html>
<html lang="en">
<head>
    <title>Register - Sentinel Guard</title>
    <meta charset="utf-8" />
    <meta content="width=device-width, initial-scale=1" name="viewport" />
    <link href="{{ url_for('static', filename='images/icons/favicon.ico') }}" rel="icon" type="image/png" />
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@4.6.2/dist/css/bootstrap.min.css" rel="stylesheet" type="text/css" />
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/4.7.0/css/font-awesome.min.css" rel="stylesheet" type="text/css" />
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-size: calc(1em + 4px); background: linear-gradient(to right, #6a11cb, #2575fc); display: flex; align-items: center; justify-content: center; min-height: 100vh; font-family: Arial, sans-serif; }
        .register-container { display: flex; align-items: center; justify-content: space-between; width: 90%; max-width: 1200px; min-height: 600px; gap: 40px; }
        .logo-section { flex: 1; display: flex; align-items: center; justify-content: center; }
        .logo-section img { max-width: 300px; height: auto; object-fit: contain; }
        .form-section { flex: 1; background: white; border-radius: 10px; padding: 50px 40px; box-shadow: 0px 4px 20px rgba(0, 0, 0, 0.2); }
        .register-title { font-size: 28px; font-weight: bold; color: #333; margin-bottom: 10px; text-align: center; }
        .register-subtitle { font-size: 14px; color: #999; margin-bottom: 30px; text-align: center; }
        .alert { margin-bottom: 20px; border-radius: 5px; border: none; padding: 12px 15px; font-size: 14px; }
        .alert-danger { background-color: rgba(220, 53, 69, 0.2); color: #ff6b6b; border-left: 4px solid #dc3545; }
        .alert-success { background-color: rgba(40, 167, 69, 0.2); color: #51cf66; border-left: 4px solid #28a745; }
        .form-group { margin-bottom: 20px; }
        .form-group label { font-size: 13px; font-weight: 600; color: #333; margin-bottom: 8px; display: block; }
        .form-input { width: 100%; padding: 12px 15px; border: 1px solid #ddd; border-radius: 5px; font-size: 14px; transition: all 0.3s; }
        .form-input:focus { outline: none; border-color: #6a11cb; box-shadow: 0px 0px 5px rgba(106, 17, 203, 0.3); }
        .register-btn { width: 100%; padding: 13px; background: linear-gradient(135deg, #6a11cb 0%, #2575fc 100%); color: white; font-size: 16px; font-weight: bold; border: none; border-radius: 5px; cursor: pointer; transition: all 0.3s ease; margin-top: 10px; }
        .register-btn:hover { background: linear-gradient(135deg, #5009b3 0%, #1f62d4 100%); transform: translateY(-2px); box-shadow: 0 5px 15px rgba(106, 17, 203, 0.3); }
        .register-btn:disabled { opacity: 0.6; cursor: not-allowed; transform: none; }
        .divider { display: flex; align-items: center; margin: 20px 0; }
        .divider::before, .divider::after { content: ''; flex: 1; height: 1px; background-color: #ddd; }
        .divider span { padding: 0 10px; font-size: 12px; color: #999; }
        .google-btn { width: 100%; padding: 12px; background-color: white; color: #333; border: 1px solid #ddd; border-radius: 5px; font-size: 15px; font-weight: 600; cursor: pointer; margin-top: 15px; transition: all 0.3s ease; display: flex; align-items: center; justify-content: center; gap: 8px; }
        .google-btn:hover { background-color: #f8f8f8; border-color: #6a11cb; box-shadow: 0 5px 15px rgba(106, 17, 203, 0.2); }
        .google-btn:disabled { opacity: 0.6; cursor: not-allowed; }
        .register-footer { text-align: center; margin-top: 20px; font-size: 14px; color: #666; }
        .register-footer a { color: #6a11cb; text-decoration: none; font-weight: 600; }
        .register-footer a:hover { text-decoration: underline; }
        .spinner-small { display: none; margin-left: 8px; }
        @media screen and (max-width: 768px) { .register-container { flex-direction: column; gap: 20px; } .logo-section { margin-bottom: 20px; } .form-section { padding: 30px 20px; } }
    </style>
</head>
<body>
    <div class="register-container">
        <div class="logo-section"><img src="{{ url_for('static', filename='images/img-01.png') }}" alt="Sentinel Guard Logo"></div>
        <div class="form-section">
            <h1 class="register-title">Create Account</h1>
            <p class="register-subtitle">Join Sentinel Guard</p>
            <div id="alertContainer"></div>
            <form id="registerForm" onsubmit="handleRegister(event)">
                <div class="form-group"><label for="email"><i class="fa fa-envelope"></i> Email Address</label><input type="email" id="email" class="form-input" placeholder="your@email.com" required></div>
                <div class="form-group"><label for="password"><i class="fa fa-lock"></i> Password</label><input type="password" id="password" class="form-input" placeholder="At least 6 characters" required minlength="6"></div>
                <div class="form-group"><label for="confirmPassword"><i class="fa fa-lock"></i> Confirm Password</label><input type="password" id="confirmPassword" class="form-input" placeholder="Confirm your password" required></div>
                <button type="submit" class="register-btn" id="registerBtn">Create Account<span class="spinner-small" id="spinner"><i class="fa fa-spinner fa-spin"></i></span></button>
            </form>
            <div class="divider"><span>OR</span></div>
            <button id="google-signup-btn" type="button" class="google-btn"><i class="fa fa-google" style="font-size: 18px; color: #db4437;"></i>Sign up with Google</button>
            <div class="register-footer"><p>Already have an account? <a href="{{ url_for('login') }}">Sign in here</a></p></div>
        </div>
    </div>
    <script src="https://www.gstatic.com/firebasejs/9.23.0/firebase-app-compat.js"></script>
    <script src="https://www.gstatic.com/firebasejs/9.23.0/firebase-auth-compat.js"></script>
    <script>
        const firebaseConfig = {apiKey:"AIzaSyCnGuoLFvGPpJipANlw5fn6SqjVF9snEEQ",authDomain:"fyp-project10.firebaseapp.com",projectId:"fyp-project10",storageBucket:"fyp-project10.firebasestorage.app",messagingSenderId:"435182970245",appId:"1:435182970245:web:1d6a5470af7ebf6b6c10ec",measurementId:"G-M98SXNSEZV"};
        firebase.initializeApp(firebaseConfig);
        const auth = firebase.auth();
        function showAlert(message, type = 'danger') {const container = document.getElementById('alertContainer');container.innerHTML = `<div class="alert alert-${type}" role="alert"><i class="fa fa-${type === 'success' ? 'check-circle' : 'exclamation-circle'}" style="margin-right: 8px;"></i>${message}</div>`;}
        function setLoading(loading) {document.getElementById('registerBtn').disabled = loading;document.getElementById('google-signup-btn').disabled = loading;document.getElementById('spinner').style.display = loading ? 'inline-block' : 'none';}
        async function handleRegister(e) {e.preventDefault();setLoading(true);const email = document.getElementById('email').value.trim();const password = document.getElementById('password').value;const confirmPassword = document.getElementById('confirmPassword').value;if (password !== confirmPassword) {showAlert('Passwords do not match!', 'danger');setLoading(false);return;}if (password.length < 6) {showAlert('Password must be at least 6 characters long!', 'danger');setLoading(false);return;}try {const result = await auth.createUserWithEmailAndPassword(email, password);const idToken = await result.user.getIdToken();const response = await fetch('/sessionLogin', {method: 'POST',headers: { 'Content-Type': 'application/json' },body: JSON.stringify({ idToken })});const data = await response.json();if (response.ok && data.status === 'success') {showAlert(`Account created! Welcome, ${email}!`, 'success');setTimeout(() => { window.location.href = '{{ url_for("index") }}'; }, 1500);} else {showAlert(data.message || 'Registration failed. Please try again.', 'danger');setLoading(false);}} catch (error) {console.error('Error:', error);let msg = error.message;if (error.code === 'auth/email-already-in-use') msg = 'Email already registered. Please sign in instead.';else if (error.code === 'auth/invalid-email') msg = 'Invalid email address.';else if (error.code === 'auth/weak-password') msg = 'Password is too weak. Use 6+ characters.';showAlert(msg, 'danger');setLoading(false);}}
        document.getElementById('google-signup-btn').addEventListener('click', function(e) {e.preventDefault();setLoading(true);const provider = new firebase.auth.GoogleAuthProvider();auth.signInWithPopup(provider).then((result) => {return result.user.getIdToken().then(idToken => {return fetch('/sessionLogin', {method: 'POST',headers: { 'Content-Type': 'application/json' },body: JSON.stringify({ idToken })});});}).then(res => res.json()).then(data => {if (data.status === 'success') {showAlert('Account created! Redirecting...', 'success');setTimeout(() => { window.location.href = '{{ url_for("index") }}'; }, 1500);} else {showAlert(data.message || 'Registration failed', 'danger');setLoading(false);}}).catch(err => {console.error('Firebase sign-up error:', err);if (err.code === 'auth/popup-blocked' || err.code === 'auth/popup-closed-by-user') {showAlert('Using sign-up redirect...', 'success');auth.signInWithRedirect(provider);} else {let errorMsg = 'Google sign-up failed: ' + (err.message || err);showAlert(errorMsg, 'danger');setLoading(false);}});});
        auth.getRedirectResult().then((result) => {if (result && result.user) {return result.user.getIdToken().then(idToken => {return fetch('/sessionLogin', {method: 'POST',headers: { 'Content-Type': 'application/json' },body: JSON.stringify({ idToken })});}); }}).then(res => { if (res && res.ok) return res.json(); }).then(data => {if (data && data.status === 'success') {showAlert('Account created! Redirecting...', 'success');setTimeout(() => { window.location.href = '{{ url_for("index") }}'; }, 1000);}}).catch(err => { console.error('Redirect error:', err); });
    </script>
</body>
</html>'''

with open('templates/register.html', 'w') as f:
    f.write(content)

print("✅ register.html created successfully!")
