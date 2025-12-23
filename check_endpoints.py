import requests

endpoints = [
    '/api/v1/health',
    '/api/v1/alerts',
    '/api/v1/alerts?limit=10',
    '/api/v1/detection/status',
    '/api/v1/detection/start',
    '/api/v1/config',
    '/api/v1/contacts/load',
]

print("=" * 60)
print(" TESTING ALL MOBILE ENDPOINTS")
print("=" * 60)

base_url = "http://127.0.0.1:5000"

for endpoint in endpoints:
    try:
        if 'start' in endpoint:
            # POST endpoint
            r = requests.post(f"{base_url}{endpoint}", json={})
        else:
            # GET endpoint
            r = requests.get(f"{base_url}{endpoint}")
        
        status = "✓" if r.status_code == 200 else "✗"
        print(f"{status} {endpoint}: {r.status_code}")
    except Exception as e:
        print(f"✗ {endpoint}: ERROR - {str(e)[:50]}")

print("\n" + "=" * 60)
print("If you see 404 errors, please share the exact URL")
print("your mobile app is calling.")
print("=" * 60)
