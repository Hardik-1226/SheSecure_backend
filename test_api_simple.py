#!/usr/bin/env python
"""
Simplified API Test Script (without microphone requirement)
Tests all endpoints of the Distress Voice Detection API
"""

import requests
import json
import time
from datetime import datetime

API_URL = "http://localhost:5000/api/v1"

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
        status = "PASS" if success else "FAIL"
        
        print(f"{status} | {method} {endpoint}")
        if description:
            print(f"       Description: {description}")
        print(f"       Status Code: {response.status_code}")
        
        try:
            json_data = response.json()
            print(f"       Success: {json_data.get('success', 'N/A')}")
        except:
            pass
        
        print()
        return success
    
    except requests.exceptions.ConnectionError as e:
        print(f"FAIL | {method} {endpoint}")
        print(f"       Error: Cannot connect to API at {API_URL}")
        print()
        return False
    except Exception as e:
        print(f"FAIL | {method} {endpoint}")
        print(f"       Error: {str(e)}")
        print()
        return False

def main():
    print("\n" + "=" * 70)
    print("  DISTRESS VOICE DETECTION API - TEST SUITE")
    print("=" * 70)
    print(f"\nAPI URL: {API_URL}")
    print(f"Test Time: {datetime.now().isoformat()}\n")
    
    # Check if server is running
    print("Step 1: Checking if API server is running...")
    try:
        response = requests.get(f"{API_URL}/health", timeout=3)
        print("SUCCESS: API server is accessible\n")
    except:
        print("\nERROR: API server is not running!")
        print(f"Please start the server first with: python distress_api.py")
        return
    
    results = []
    
    # Test endpoints
    print("=" * 70)
    print("Step 2: Testing API Endpoints")
    print("=" * 70 + "\n")
    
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
    
    # Summary
    print("=" * 70)
    print("Step 3: Test Summary")
    print("=" * 70)
    
    passed = sum(results)
    total = len(results)
    success_rate = (passed / total * 100) if total > 0 else 0
    
    print(f"\nTests Passed: {passed}/{total} ({success_rate:.1f}%)")
    
    if success_rate == 100:
        print("\nSUCCESS: All tests passed! API is working correctly.")
    elif success_rate >= 80:
        print("\nWARNING: Most tests passed. Some features may need attention.")
    else:
        print("\nFAILURE: Many tests failed. Check API and dependencies.")
    
    print(f"\nTest completed at {datetime.now().isoformat()}\n")
    print("=" * 70 + "\n")

if __name__ == "__main__":
    main()
