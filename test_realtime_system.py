#!/usr/bin/env python3
"""
Test script for real-time logging system
"""

import sys
import os
sys.path.append('.')

def test_realtime_system():
    try:
        from demo_app import app, REAL_TIME_LOGS, add_realtime_log

        print(f'[SUCCESS] Real-time logs initialized with {len(REAL_TIME_LOGS)} entries')

        for i, log in enumerate(REAL_TIME_LOGS[:3]):
            source = log.get('source', 'N/A')[:50]
            risk = log.get('risk', 'unknown')
            log_type = log.get('type', 'unknown')
            print(f'[LOG {i+1}] {log_type}: {source} -> {risk}')

        # Test adding a new log
        add_realtime_log('test', 'https://test-url.com', 'medium', 'Test log entry', 0.5)
        print(f'[SUCCESS] Added test log, now have {len(REAL_TIME_LOGS)} total logs')

        # Test unified logs API
        with app.test_client() as client:
            response = client.get('/api/unified-logs')
            if response.status_code == 200:
                data = response.get_json()
                if data.get('success'):
                    print(f'[SUCCESS] Unified logs API working - returned {len(data.get("logs", []))} logs')
                    stats = data.get('stats', {})
                    print(f'[STATS] Critical: {stats.get("critical", 0)}, Warnings: {stats.get("warnings", 0)}, Safe: {stats.get("safe", 0)}')
                else:
                    print(f'[ERROR] API returned success=false: {data.get("error")}')
            else:
                print(f'[ERROR] API failed with status {response.status_code}')

    except Exception as e:
        print(f'[ERROR] Test failed: {e}')
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    test_realtime_system()