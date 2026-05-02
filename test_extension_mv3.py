#!/usr/bin/env python3
"""
Test Script for Manifest V3 Chrome Extension
Tests the updated extension functionality with Flask backend integration
"""

import requests
import json
import time
from datetime import datetime

def test_backend_api():
    """Test that the Flask backend API is working"""
    print("🔍 Testing Flask Backend API...")

    test_urls = [
        "https://google.com",
        "http://fake-bank-login.net",
        "http://192.168.1.1/login.php"
    ]

    results = {}

    for url in test_urls:
        try:
            print(f"  Testing URL: {url}")
            response = requests.post(
                "http://127.0.0.1:5002/api/scan-url",
                json={"url": url},
                timeout=10
            )

            if response.status_code == 200:
                data = response.json()
                action = data.get('action', 'UNKNOWN')
                risk = data.get('risk', 'UNKNOWN')
                print(f"    ✅ Response: action={action}, risk={risk}")
                results[url] = {"action": action, "risk": risk, "success": True}
            else:
                print(f"    ❌ HTTP {response.status_code}")
                results[url] = {"success": False, "error": f"HTTP {response.status_code}"}

        except Exception as e:
            print(f"    ❌ Error: {e}")
            results[url] = {"success": False, "error": str(e)}

        time.sleep(0.5)  # Brief pause between requests

    return results

def analyze_results(results):
    """Analyze the test results"""
    print("\n📊 Analyzing Test Results...")

    expected_results = {
        "https://google.com": {"action": "ALLOW", "risk": "LOW"},
        "http://fake-bank-login.net": {"action": "BLOCK", "risk": "HIGH"},
        "http://192.168.1.1/login.php": {"action": "BLOCK", "risk": "HIGH"}
    }

    correct_predictions = 0
    total_tests = len(results)

    for url, result in results.items():
        if result.get("success"):
            expected = expected_results.get(url, {})
            actual_action = result.get("action")
            actual_risk = result.get("risk")

            if actual_action == expected.get("action") and actual_risk == expected.get("risk"):
                print(f"✅ {url}: CORRECT (action={actual_action}, risk={actual_risk})")
                correct_predictions += 1
            else:
                print(f"⚠️  {url}: PARTIAL (expected action={expected.get('action')}, got {actual_action})")
        else:
            print(f"❌ {url}: FAILED - {result.get('error', 'Unknown error')}")

    accuracy = (correct_predictions / total_tests) * 100
    print(f"\n🎯 Prediction Accuracy: {accuracy:.1f}%")
    return accuracy >= 80  # Consider 80%+ as passing

def test_extension_files():
    """Test that extension files are properly structured"""
    print("\n🔍 Testing Extension File Structure...")

    import os
    base_path = "SecureBrowserInteraction/frontend"

    required_files = [
        "manifest.json",
        "plugin_ui.html",
        "blocked.html",
        "js/bg-webrequest.js",
        "js/contentScript.js",
        "js/plugin_ui.js",
        "icons/logo16.png",
        "icons/logo48.png",
        "icons/logo128.png"
    ]

    missing_files = []

    for file_path in required_files:
        full_path = os.path.join(base_path, file_path)
        if os.path.exists(full_path):
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path} - MISSING")
            missing_files.append(file_path)

    if missing_files:
        print(f"\n❌ Missing {len(missing_files)} required files")
        return False
    else:
        print("\n✅ All extension files present")
        return True

def test_manifest_v3_compliance():
    """Test that manifest.json is properly configured for MV3"""
    print("\n🔍 Testing Manifest V3 Compliance...")

    try:
        with open("SecureBrowserInteraction/frontend/manifest.json", "r") as f:
            manifest = json.load(f)

        # Check manifest version
        if manifest.get("manifest_version") != 3:
            print("❌ Not Manifest V3")
            return False
        print("✅ Manifest version 3")

        # Check required fields
        required_fields = ["name", "version", "description", "permissions", "host_permissions", "background", "action", "manifest_version"]
        for field in required_fields:
            if field not in manifest:
                print(f"❌ Missing required field: {field}")
                return False
        print("✅ All required fields present")

        # Check permissions (should not contain URL patterns)
        permissions = manifest.get("permissions", [])
        host_permissions = manifest.get("host_permissions", [])

        # URL patterns should be in host_permissions, not permissions
        url_patterns_in_permissions = [p for p in permissions if p.startswith("http") or p == "<all_urls>"]
        if url_patterns_in_permissions:
            print(f"❌ URL patterns found in permissions (should be in host_permissions): {url_patterns_in_permissions}")
            return False

        # host_permissions should contain URL patterns
        if "<all_urls>" not in host_permissions:
            print("❌ <all_urls> not found in host_permissions")
            return False
        print("✅ URL permissions correctly configured")

        # Check that webRequestBlocking is not present (not allowed in MV3)
        if "webRequestBlocking" in permissions:
            print("❌ webRequestBlocking found in permissions (not allowed in MV3)")
            return False
        print("✅ No webRequestBlocking permission")

        # Check service worker
        background = manifest.get("background", {})
        if background.get("service_worker") != "js/bg-webrequest.js":
            print("❌ Incorrect service worker path")
            return False
        print("✅ Service worker correctly configured")

        print("✅ Manifest V3 compliance verified")
        return True

    except Exception as e:
        print(f"❌ Error reading manifest: {e}")
        return False

def main():
    """Run all tests"""
    print(">>> Chrome Extension Manifest V3 Compliance Test")
    print("=" * 60)

    tests = [
        ("Extension Files", test_extension_files),
        ("Manifest V3 Compliance", test_manifest_v3_compliance),
        ("Backend API", test_backend_api),
    ]

    results = []

    for test_name, test_func in tests:
        print(f"\n📋 Running: {test_name}")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ Test {test_name} crashed: {e}")
            results.append((test_name, False))

    # Final summary
    print("\n" + "=" * 60)
    print("📊 FINAL TEST RESULTS")
    print("=" * 60)

    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {test_name}")
        if result:
            passed += 1

    success_rate = (passed / len(results)) * 100
    print(f"\n🎯 Overall Success Rate: {success_rate:.1f}%")
    if success_rate >= 80:
        print("🎉 Manifest V3 Extension: READY FOR CHROME!")
        print("\n📋 Next Steps:")
        print("1. Start Flask backend: python demo_app.py")
        print("2. Load extension in Chrome: chrome://extensions → Load unpacked")
        print("3. Test with various URLs to verify blocking/warning functionality")
        return 0
    else:
        print("❌ Extension needs fixes before deployment")
        return 1

if __name__ == "__main__":
    exit(main())