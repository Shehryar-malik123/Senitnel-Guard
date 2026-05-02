#!/usr/bin/env python3
"""
Manual Real-Time AI Threat Detection Test
Simple test to verify basic functionality
"""

import requests
import json
from datetime import datetime

def test_server():
    """Test if server is running"""
    print("🔍 Testing server connectivity...")
    try:
        response = requests.get("http://127.0.0.1:5002", timeout=5)
        if response.status_code in [200, 302]:
            print("✅ Server is running!")
            return True
        else:
            print(f"❌ Server responded with status: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Server not responding: {e}")
        return False

def test_api_endpoints():
    """Test API endpoints"""
    print("\n🔍 Testing API endpoints...")

    endpoints = [
        ("Monitoring Status", "GET", "/api/realtime/monitoring/status"),
        ("Alert Thresholds", "GET", "/api/alerts/thresholds"),
        ("Cache Stats", "POST", "/api/realtime/cache/clear"),
    ]

    success_count = 0

    for name, method, endpoint in endpoints:
        try:
            url = f"http://127.0.0.1:5002{endpoint}"
            if method == "GET":
                response = requests.get(url, timeout=5)
            else:
                response = requests.post(url, timeout=5)

            if response.status_code == 200:
                print(f"✅ {name}: OK")
                success_count += 1
            else:
                print(f"⚠️  {name}: Status {response.status_code}")
        except Exception as e:
            print(f"❌ {name}: Failed - {e}")

    print(f"\n📊 API Tests: {success_count}/{len(endpoints)} passed")

def test_threat_analysis():
    """Test threat analysis API"""
    print("\n🔍 Testing threat analysis...")

    test_urls = [
        "https://google.com",
        "http://fake-bank-login.net",
        "https://github.com"
    ]

    for url in test_urls:
        try:
            response = requests.post(
                "http://127.0.0.1:5002/api/realtime/analyze",
                json={"input": url, "type": "url"},
                timeout=10
            )

            if response.status_code == 200:
                data = response.json()
                result = data.get("data", {})
                prediction = result.get("prediction", "Unknown")
                confidence = result.get("confidence", 0)
                print(".3f"            else:
                print(f"❌ {url}: API error {response.status_code}")

        except Exception as e:
            print(f"❌ {url}: Request failed - {e}")

def main():
    """Run all tests"""
    print("🚀 Real-Time AI Threat Detection - Manual Test Suite")
    print("=" * 60)

    # Test 1: Server connectivity
    if not test_server():
        print("\n❌ Server is not running. Please start the Flask server first:")
        print("   cd D:\\FYP_P1_mids\\P1_Demo")
        print("   venv\\Scripts\\python.exe demo_app.py")
        return

    # Test 2: API endpoints
    test_api_endpoints()

    # Test 3: Threat analysis
    test_threat_analysis()

    print("\n" + "=" * 60)
    print("🎯 Manual testing complete!")
    print("\n📋 Next steps:")
    print("1. Open http://127.0.0.1:5002 in your browser")
    print("2. Login with: demo / demo")
    print("3. Test the 'Real-Time Threat Detection' panel on the dashboard")
    print("4. Try the enhanced 'Sentinel Guard' page")
    print("5. Check browser console for Socket.IO connection status")

if __name__ == "__main__":
    main()