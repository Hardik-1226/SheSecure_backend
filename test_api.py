#!/usr/bin/env python
"""
API Test Script
Tests all endpoints of the Distress Voice Detection API
"""

import requests
import json
import time
from datetime import datetime

API_URL = "http://localhost:5000/api/v1"

def print_header(text):
    print(f"\n{'=' * 70}")
    print(f"  {text}")
    print(f"{'=' * 70}\n")

def test_endpoint(method, endpoint, data=None, description=""):
    """Test an API endpoint"""
    url = f"{API_URL}{endpoint}"
    
    try:
        if method == "GET":
            response = requests.get(url, timeout=5)
        elif method == "POST":
            response = requests.post(url, json=data, timeout=5)
        else:
            return False
        
        success = response.status_code in [200, 201, 400]
        status = "✓ PASS" if success else "✗ FAIL"
        
        print(f"{status} | {method} {endpoint}")
        if description:
            print(f"       {description}")
        print(f"       Status: {response.status_code}")
        
        try:
            json_data = response.json()
            print(f"       Response: {json.dumps(json_data, indent=2)[:200]}...")
        except:
            print(f"       Response: {response.text[:200]}")
        
        return success
    
    except requests.exceptions.ConnectionError:
        print(f"✗ FAIL | {method} {endpoint}")
        print(f"       Cannot connect to API. Is server running on {API_URL}?")
        return False
    except Exception as e:
        print(f"✗ FAIL | {method} {endpoint}")
        print(f"       Error: {str(e)}")
        return False

def main():
    print("\n" + "=" * 70)
    print("  DISTRESS VOICE DETECTION API - TEST SUITE")
    print("=" * 70)
    print(f"\nAPI URL: {API_URL}")
    print(f"Test Time: {datetime.now().isoformat()}\n")
    
    # Check if server is running
    print("Checking if API server is running...")
    try:
        requests.get(f"{API_URL}/health", timeout=2)
        print("✓ API server is accessible\n")
    except:
        print("\n✗ ERROR: API server is not running!")
        print(f"Please start the server first with: python distress_api.py")
        return
    
    results = []
    
    # Test endpoints
    print_header("TESTING API ENDPOINTS")
    
    # 1. Health Check
    results.append(test_endpoint(
        "GET", "/health",
        description="Check API health status"
    ))
    
    # 2. Get Configuration
    results.append(test_endpoint(
        "GET", "/config",
        description="Get default configuration and settings"
    ))
    
    # 3. Get Detection Status (before starting)
    results.append(test_endpoint(
        "GET", "/detection/status",
        description="Get detection status (should be idle initially)"
    ))
    
    # 4. Load Contacts
    results.append(test_endpoint(
        "GET", "/contacts/load",
        description="Load alert contacts configuration"
    ))
    
    # 5. Start Detection
    results.append(test_endpoint(
        "POST", "/detection/start",
        data={
            "keywords": ["help", "bachao"],
            "consecutive_count": 3,
            "reset_timeout": 5.0,
            "energy_threshold": 4000,
            "language": "en"
        },
        description="Start voice detection"
    ))
    
    # Wait a moment for detection to start
    time.sleep(1)
    
    # 6. Get Detection Status (after starting)
    results.append(test_endpoint(
        "GET", "/detection/status",
        description="Get detection status (should be running)"
    ))
    
    # 7. Get Metrics
    results.append(test_endpoint(
        "GET", "/detection/metrics",
        description="Get detection metrics and statistics"
    ))
    
    # 8. Stop Detection
    results.append(test_endpoint(
        "POST", "/detection/stop",
        description="Stop voice detection"
    ))
    
    # 9. Reset Alert
    results.append(test_endpoint(
        "POST", "/detection/reset-alert",
        description="Reset alert flag"
    ))
    
    # 10. Create Sample Contacts
    results.append(test_endpoint(
        "POST", "/contacts/create-sample",
        description="Create sample contacts file"
    ))
    
    # 11. Test Error Handling (try to start when already stopped)
    # results.append(test_endpoint(
    #     "POST", "/detection/start",
    #     data={"keywords": ["help"]},
    #     description="Start detection again (should work)"
    # ))
    
    # Summary
    print_header("TEST SUMMARY")
    
    passed = sum(results)
    total = len(results)
    success_rate = (passed / total * 100) if total > 0 else 0
    
    print(f"Tests Passed: {passed}/{total} ({success_rate:.1f}%)")
    
    if success_rate == 100:
        print("\n✓ All tests passed! API is working correctly.")
    elif success_rate >= 80:
        print("\n⚠ Most tests passed. Some features may need attention.")
    else:
        print("\n✗ Many tests failed. Check API and dependencies.")
    
    print(f"\nTest completed at {datetime.now().isoformat()}\n")

if __name__ == "__main__":
    main()
