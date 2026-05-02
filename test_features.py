#!/usr/bin/env python3
"""
Test script to verify email validation and uniqueness features
"""
import requests

print('='*70)
print('TESTING EMAIL UNIQUENESS AND VALIDATION')
print('='*70)
print()

base_url = 'http://127.0.0.1:5002/api/register'

test_cases = [
    {
        'email': 'test.unique@example.com',
        'password': 'SecurePass123',
        'description': 'First registration with valid email',
        'expect_success': True
    },
    {
        'email': 'test.unique@example.com',
        'password': 'AnotherPass456',
        'description': 'Duplicate email registration (should fail)',
        'expect_success': False
    },
    {
        'email': 'invalid.double@gmail.com.com',
        'password': 'Test123',
        'description': 'Invalid email with double TLD (should fail)',
        'expect_success': False
    },
    {
        'email': 'valid.user@company.org',
        'password': 'ValidPass789',
        'description': 'Valid email with .org TLD',
        'expect_success': True
    }
]

for i, test in enumerate(test_cases, 1):
    desc = test['description']
    email = test['email']
    pwd = test['password']
    
    print(f'Test {i}: {desc}')
    print(f'  Email: {email}')
    
    response = requests.post(base_url, json={'email': email, 'password': pwd})
    status = response.status_code
    data = response.json()
    
    if test['expect_success']:
        success = (status == 201 and data['status'] == 'success')
        result = 'PASS' if success else 'FAIL'
    else:
        success = (status in [400, 409] and data['status'] == 'error')
        result = 'PASS' if success else 'FAIL'
    
    print(f'  Status: {status} | Result: {result}')
    print(f'  Message: {data.get("message", "No message")}')
    print()

print('='*70)
print('All tests completed!')
print('='*70)
