P1 Demo package

Folder structure:
- SecurityDashboardConsole: extension UI popup files (plugin_ui.html, plugin_ui.css, js/plugin_ui.js)
- AI_ThreatDetection: client-side ML code (randomforest.js, features.js, script.js, test.js)
- UserAuthentication: demo placeholder login (login.html)

Notes:
- This demo is intentionally self-contained. It does not require server-side components to show the UI and client-side ML logic.
- If you want the server-side models included (Keras model files), copy text_model.h5, tokenizer.pickle, url_detector.pkl into AI_ThreatDetection/models/ and wire the demo server to load them.
- Do NOT include any secret files (client_secret.json, .env) when sharing with examiners.

How to present:
- Open UserAuthentication/login.html to show the login placeholder.
- Open SecurityDashboardConsole/plugin_ui.html in a browser to show the plugin popup UI.
- Explain that the client-side features and RandomForest are in AI_ThreatDetection/js/, and open features.js and randomforest.js to show how features are extracted and the forest is evaluated in-browser.

Created by the automated assistant as requested by the user.