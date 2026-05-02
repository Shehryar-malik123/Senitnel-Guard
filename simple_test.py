#!/usr/bin/env python3
"""
Simple test for Manifest V3 Chrome Extension
"""

import os
import json

def test_extension_files():
    """Test that extension files are properly structured"""
    print("Testing Extension File Structure...")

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
            print(f"[OK] {file_path}")
        else:
            print(f"[MISSING] {file_path}")
            missing_files.append(file_path)

    if missing_files:
        print(f"ERROR: Missing {len(missing_files)} required files")
        return False
    else:
        print("SUCCESS: All extension files present")
        return True

def test_manifest_v3_compliance():
    """Test that manifest.json is properly configured for MV3"""
    print("Testing Manifest V3 Compliance...")

    try:
        with open("SecureBrowserInteraction/frontend/manifest.json", "r") as f:
            manifest = json.load(f)

        # Check manifest version
        if manifest.get("manifest_version") != 3:
            print("ERROR: Not Manifest V3")
            return False
        print("OK: Manifest version 3")

        # Check required fields
        required_fields = ["name", "version", "description", "permissions", "host_permissions", "background", "action", "manifest_version"]
        for field in required_fields:
            if field not in manifest:
                print(f"ERROR: Missing required field: {field}")
                return False
        print("OK: All required fields present")

        # Check permissions (should not contain URL patterns)
        permissions = manifest.get("permissions", [])
        host_permissions = manifest.get("host_permissions", [])

        # URL patterns should be in host_permissions, not permissions
        url_patterns_in_permissions = [p for p in permissions if p.startswith("http") or p == "<all_urls>"]
        if url_patterns_in_permissions:
            print(f"ERROR: URL patterns in permissions (move to host_permissions): {url_patterns_in_permissions}")
            return False

        # host_permissions should contain URL patterns
        if "<all_urls>" not in host_permissions:
            print("ERROR: <all_urls> not found in host_permissions")
            return False
        print("OK: URL permissions correctly configured")

        # Check that webRequestBlocking is not present (not allowed in MV3)
        if "webRequestBlocking" in permissions:
            print("ERROR: webRequestBlocking found in permissions (not allowed in MV3)")
            return False
        print("OK: No webRequestBlocking permission")

        # Check service worker
        background = manifest.get("background", {})
        if background.get("service_worker") != "js/bg-webrequest.js":
            print("ERROR: Incorrect service worker path")
            return False
        print("OK: Service worker correctly configured")

        print("SUCCESS: Manifest V3 compliance verified")
        return True

    except Exception as e:
        print(f"ERROR: Reading manifest: {e}")
        return False

def main():
    """Run all tests"""
    print("Chrome Extension Manifest V3 Compliance Test")
    print("=" * 50)

    tests = [
        ("Extension Files", test_extension_files),
        ("Manifest V3 Compliance", test_manifest_v3_compliance),
    ]

    results = []
    passed = 0

    for test_name, test_func in tests:
        print(f"\nRunning: {test_name}")
        try:
            result = test_func()
            results.append((test_name, result))
            if result:
                passed += 1
        except Exception as e:
            print(f"Test {test_name} crashed: {e}")
            results.append((test_name, False))

    # Summary
    print("\n" + "=" * 50)
    print("FINAL TEST RESULTS")
    print("=" * 50)

    for test_name, result in results:
        status = "PASS" if result else "FAIL"
        print(f"{status}: {test_name}")

    success_rate = (passed / len(results)) * 100
    print(f"\nOverall Success Rate: {success_rate:.1f}%")

    if success_rate >= 80:
        print("SUCCESS: Manifest V3 Extension is READY!")
        print("\nNEXT STEPS:")
        print("1. Reload extension in Chrome: chrome://extensions")
        print("2. Test with URLs to verify blocking works")
        return 0
    else:
        print("ERROR: Extension needs fixes")
        return 1

if __name__ == "__main__":
    exit(main())