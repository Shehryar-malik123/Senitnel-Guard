# Programmatic login test using urllib (no external deps)
import urllib.request
import urllib.parse
import http.cookiejar

LOGIN_URL = 'http://127.0.0.1:5002/login'

cj = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))

data = urllib.parse.urlencode({'username': 'demo', 'password': 'demo'}).encode('utf-8')
req = urllib.request.Request(LOGIN_URL, data=data, method='POST')
try:
    resp = opener.open(req, timeout=10)
    final_url = resp.geturl()
    status = resp.getcode()
    body = resp.read(2000).decode('utf-8', errors='ignore')
    print('STATUS:', status)
    print('FINAL_URL:', final_url)
    print('COOKIES:', [ (c.name, c.value) for c in cj ])
    print('\n--- RESPONSE BODY (truncated) ---\n')
    print(body)
except urllib.error.HTTPError as e:
    print('HTTPError:', e.code, e.reason)
    print(e.read().decode('utf-8', errors='ignore'))
except Exception as ex:
    print('ERROR:', ex)
