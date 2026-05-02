#!/usr/bin/env python3
"""
Test script for demo APIs
"""

import requests

def test_demo_apis():
    base_url = "http://127.0.0.1:5002"

    print("Testing Demo APIs...")
    print("=" * 50)

    # Test system stats
    try:
        response = requests.get(f"{base_url}/api/demo/system-stats")
        if response.status_code == 200:
            data = response.json()
            print("[OK] System Stats API working")
            print(f"  Policy Rules: {data['policy_engine']['rules_count']}")
            print(f"  Total Incidents: {data['incident_monitoring']['total_incidents']}")
        else:
            print(f"[FAIL] System Stats API failed: {response.status_code}")
    except Exception as e:
        print(f"[ERROR] System Stats API error: {e}")

    # Test policy rules
    try:
        response = requests.get(f"{base_url}/api/demo/policy-rules")
        if response.status_code == 200:
            data = response.json()
            print("[OK] Policy Rules API working")
            print(f"  Rules loaded: {len(data.get('rules', []))}")
        else:
            print(f"[FAIL] Policy Rules API failed: {response.status_code}")
    except Exception as e:
        print(f"[ERROR] Policy Rules API error: {e}")

    # Test incidents
    try:
        response = requests.get(f"{base_url}/api/demo/incidents")
        if response.status_code == 200:
            data = response.json()
            print("[OK] Incidents API working")
            print(f"  Total incidents: {data.get('total_count', 0)}")
        else:
            print(f"[FAIL] Incidents API failed: {response.status_code}")
    except Exception as e:
        print(f"[ERROR] Incidents API error: {e}")

    print("\nDemo APIs test completed!")

if __name__ == "__main__":
    test_demo_apis()