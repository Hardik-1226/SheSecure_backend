import requests
import json

print("=" * 60)
print(" ALERT SYSTEM TEST")
print("=" * 60)

# 1. Health check
r = requests.get('http://127.0.0.1:5000/api/v1/health')
print(f"\n1. Health Check: {r.json()['status']}")

# 2. Get alert history
r = requests.get('http://127.0.0.1:5000/api/v1/alerts/history')
print(f"\n2. Alert History ({r.status_code}):")
data = r.json()
print(f"   Total events: {data['data']['total']}")
if data['data']['events']:
    print(f"   Latest event: {data['data']['events'][-1]}")

# 3. Test alert sending
r = requests.post('http://127.0.0.1:5000/api/v1/alerts/test', 
                  json={'location': 'Test Location'})
print(f"\n3. Test Alert Sending ({r.status_code}):")
data = r.json()
print(f"   Alerts sent: {len(data.get('alerts_sent', []))}")
print(f"   Alerts failed: {len(data.get('alerts_failed', []))}")
if data.get('alerts_sent'):
    for alert in data['alerts_sent']:
        print(f"     ✓ {alert}")

# 4. Check updated history
r = requests.get('http://127.0.0.1:5000/api/v1/alerts/history')
data = r.json()
print(f"\n4. Updated History:")
print(f"   Total events: {data['data']['total']}")

print("\n" + "=" * 60)
print(" TEST COMPLETE")
print("=" * 60)
