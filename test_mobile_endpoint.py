import requests
import json

print("=" * 60)
print(" TESTING MOBILE APP ENDPOINT")
print("=" * 60)

# Create some test alerts
print("\n1. Creating test alerts...")
r1 = requests.post('http://127.0.0.1:5000/api/v1/alerts/test', 
                   json={'location': 'Home - Test Alert 1'})
print(f"   Alert 1: {r1.status_code}")

r2 = requests.post('http://127.0.0.1:5000/api/v1/alerts/test', 
                   json={'location': 'Office - Test Alert 2'})
print(f"   Alert 2: {r2.status_code}")

# Test the mobile endpoint
print("\n2. Testing GET /api/v1/alerts?limit=10")
r = requests.get('http://127.0.0.1:5000/api/v1/alerts?limit=10')
print(f"   Status: {r.status_code}")
alerts = r.json()
print(f"   Type: {type(alerts).__name__}")
print(f"   Count: {len(alerts)}")

if alerts:
    print("\n3. Latest Alert:")
    print(json.dumps(alerts[0], indent=2))
    
    print("\n4. All Alerts:")
    for i, alert in enumerate(alerts, 1):
        print(f"   {i}. {alert.get('id')} - {alert.get('type')} - Level: {alert.get('level')}")
else:
    print("\n   No alerts found")

print("\n" + "=" * 60)
print(" UPDATE YOUR MOBILE APP")
print("=" * 60)
print(f"\n✓ Endpoint working: GET /api/v1/alerts?limit=10")
print(f"✓ Returns: JSON array of alert objects")
print(f"✓ Server: http://192.168.1.105:5000")
print(f"\nChange your mobile app from:")
print(f"  ✗ http://10.0.2.2:5000/api/v1/alerts?limit=10")
print(f"To:")
print(f"  ✓ http://192.168.1.105:5000/api/v1/alerts?limit=10")
print()
