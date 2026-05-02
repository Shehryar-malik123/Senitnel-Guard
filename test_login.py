#!/usr/bin/env python3
"""Test the login flow with detailed output"""
import sys
import time
import requests
from requests.adapters import HTTPAdapter
from requests.packages.urllib3.util.retry import Retry

# Wait for server to start
time.sleep(2)

BASE_URL = 'http://127.0.0.1:5002'

# Create session with retry strategy
session = requests.Session()
retry = Retry(connect=3, backoff_factor=0.5)
adapter = HTTPAdapter(max_retries=retry)
session.mount('http://', adapter)

print("\n" + "="*60)
print("LOGIN FLOW TEST")
print("="*60)

try:
    # Step 1: GET login page
    print("\n[1] GET /login")
    r1 = session.get(f'{BASE_URL}/login')
    print(f"    Status: {r1.status_code}")
    print(f"    Cookies: {session.cookies.get_dict()}")
    
    # Step 2: POST login credentials
    print("\n[2] POST /login with demo/demo")
    r2 = session.post(
        f'{BASE_URL}/login',
        data={'username': 'demo', 'password': 'demo'},
        allow_redirects=True
    )
    print(f"    Status: {r2.status_code}")
    print(f"    Final URL: {r2.url}")
    print(f"    Cookies: {session.cookies.get_dict()}")
    
    # Check if we landed on dashboard
    if 'Welcome to Dashboard' in r2.text or '/index' in r2.url:
        print("\n✅ SUCCESS: Redirect to dashboard worked!")
        print(f"   Final page title/URL: {r2.url}")
    else:
        print("\n❌ FAILURE: Did not redirect to dashboard")
        print(f"   Response contains: {r2.text[:200]}")
    
    # Step 3: Try direct GET to /index (should work if authenticated)
    print("\n[3] GET /index (should work with current session)")
    r3 = session.get(f'{BASE_URL}/index')
    print(f"    Status: {r3.status_code}")
    if r3.status_code == 200:
        print("    ✅ Can access /index with current session")
    else:
        print(f"    ❌ Cannot access /index (status {r3.status_code})")

except Exception as e:
    print(f"\n❌ ERROR: {e}")
    sys.exit(1)

print("\n" + "="*60)
