import os
import sys
import json

# ensure project root is on sys.path so demo_app can be imported
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from demo_app import app, SAMPLE_LOGS


def login_client(client, username='demo'):
    # mark session as logged in for Flask-Login
    with client.session_transaction() as sess:
        sess['_user_id'] = username


def test_api_logs_no_filters():
    app.testing = True
    client = app.test_client()
    login_client(client)
    rv = client.get('/api/logs')
    assert rv.status_code == 200
    data = rv.get_json()
    assert data['status'] == 'success'
    assert data['count'] == len(SAMPLE_LOGS)


def test_api_logs_type_filter():
    app.testing = True
    client = app.test_client()
    login_client(client)
    rv = client.get('/api/logs?types=email')
    assert rv.status_code == 200
    data = rv.get_json()
    assert all(item['type'] == 'email' for item in data['logs'])


def test_api_logs_date_range():
    app.testing = True
    client = app.test_client()
    login_client(client)
    # pick a narrow range that matches only the critical malware at 2025-11-12T10:30:45
    rv = client.get('/api/logs?from=2025-11-12T10:00&to=2025-11-12T11:00')
    assert rv.status_code == 200
    data = rv.get_json()
    assert any(item['type'] == 'malware' for item in data['logs'])
