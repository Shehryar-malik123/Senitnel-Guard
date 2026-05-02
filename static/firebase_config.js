// ============================================================================
// FIREBASE CONFIGURATION - UPDATE WITH YOUR FIREBASE PROJECT CREDENTIALS
// ============================================================================
// 
// HOW TO GET YOUR CREDENTIALS:
// 1. Go to: https://console.firebase.google.com
// 2. Select your project
// 3. Click Settings icon (⚙️) → Project Settings
// 4. Go to "Your apps" section
// 5. Select your Web app and copy the config object
// 6. Replace the values below with your actual credentials
//
// ============================================================================

const firebaseConfig = {
  // 🔑 API Key - Get from Firebase Console
  apiKey: "REPLACE_WITH_YOUR_API_KEY",

  // 📧 Auth Domain - Your Firebase project domain
  authDomain: "REPLACE_WITH_YOUR_PROJECT.firebaseapp.com",

  // 🆔 Project ID - Your Firebase project ID
  projectId: "REPLACE_WITH_YOUR_PROJECT_ID",

  // 📦 Storage Bucket - Your Firebase storage bucket
  storageBucket: "REPLACE_WITH_YOUR_PROJECT.appspot.com",

  // 📨 Messaging Sender ID
  messagingSenderId: "REPLACE_WITH_YOUR_SENDER_ID",

  // 🆔 App ID - Your Firebase app ID
  appId: "REPLACE_WITH_YOUR_APP_ID"
};

// ============================================================================
// INITIALIZE FIREBASE
// ============================================================================

try {
  firebase.initializeApp(firebaseConfig);
  console.log("✅ Firebase initialized successfully!");
} catch (error) {
  console.error("❌ Firebase initialization error:", error);
  console.warn("⚠️ Make sure firebaseConfig is properly configured with your credentials");
}

// Get Auth instance
const auth = firebase.auth();

// ============================================================================
// OPTIONAL: Firebase Real-time User State Listener
// ============================================================================

firebase.auth().onAuthStateChanged(user => {
  if (user) {
    console.log("👤 User authenticated:", user.email);
    // User is signed in
  } else {
    console.log("🚪 User not authenticated");
    // User is signed out
  }
});

console.log("🔧 Firebase configuration loaded. You can use 'firebase' and 'auth' globally.");
