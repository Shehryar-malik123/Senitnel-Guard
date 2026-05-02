#!/usr/bin/env python3
import requests

# Test URLs
test_cases = [
    ("https://google.com", "ALLOW", "LOW"),
    ("https://secure.eicar.org/eicar.com.txt", "BLOCK", "HIGH"),
    ("http://192.168.1.1/login.php", "BLOCK", "HIGH"),
    ("http://fake-bank-login.net", "ALLOW", "MEDIUM"),
    ("https://github.com", "ALLOW", "LOW")
]

print("Testing Sentinel Guard Threat Detection")
print("=" * 60)

for url, expected_action, expected_risk in test_cases:
    try:
        response = requests.post(
            'http://127.0.0.1:5002/api/scan-url',
            json={'url': url},
            timeout=5
        )

        if response.status_code == 200:
            data = response.json()
            actual_action = data.get('action', 'UNKNOWN')
            actual_risk = data.get('risk', 'UNKNOWN')
            risk_score = data.get('risk_score', 0)

            # Check if result matches expectation
            action_ok = actual_action == expected_action
            risk_ok = actual_risk == expected_risk

            status = "PASS" if (action_ok and risk_ok) else "PARTIAL" if (action_ok or risk_ok) else "FAIL"

            print("4")
        else:
            print("30")

    except Exception as e:
        print("30")

print("=" * 60)
print("Summary:")
print("- EICAR test file should be BLOCKED (known malware test)")
print("- IP addresses should be BLOCKED (suspicious)")
print("- Legitimate sites should be ALLOWED (Google, GitHub)")
print("- Phishing-like URLs should show MEDIUM risk")