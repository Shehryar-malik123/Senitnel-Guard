#!/usr/bin/env python3
"""Test login using only built-in urllib (no external deps)"""
import urllib.request
import urllib.parse
import http.cookiejar
import time

time.sleep(1)

BASE_URL = 'http://127.0.0.1:5002'

print("\n" + "="*60)
print("LOGIN TEST - Using urllib")
print("="*60)

# Create cookie jar to maintain session
cj = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))

try:
    # Step 1: GET login page
    print("\n[1] GET /login")
    resp = opener.open(f'{BASE_URL}/login')
    print(f"    Status: {resp.code}")
    print(f"    Cookies: {[c.name for c in cj]}")
    
    # Step 2: POST login
    print("\n[2] POST /login (demo/demo)")
    data = urllib.parse.urlencode({'username': 'demo', 'password': 'demo'}).encode('utf-8')
    req = urllib.request.Request(f'{BASE_URL}/login', data=data, method='POST')
    
    try:
        resp = opener.open(req, timeout=5)
        final_url = resp.geturl()
        status = resp.code
        content = resp.read(500).decode('utf-8', errors='ignore')
        
        print(f"    Status: {status}")
        print(f"    Final URL: {final_url}")
        print(f"    Cookies after login: {[(c.name, c.value[:10]) for c in cj]}")
        
        if '/index' in final_url or 'Dashboard' in content:
            print("\n✅ SUCCESS: Login and redirect worked!")
        else:
            print("\n⚠️  Check: Response body:")
            print(content[:300])
            
    except urllib.error.HTTPError as e:
        print(f"    HTTP Error: {e.code} {e.reason}")
        
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*60)
