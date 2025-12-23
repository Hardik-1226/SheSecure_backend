#!/usr/bin/env python
"""
Test script for alert functionality through the API

This script demonstrates:
1. Starting voice detection with alerts
2. Testing alert sending endpoint
3. Monitoring alert status through API
"""

import requests
import json
import time
import sys

# API base URL
API_BASE = "http://localhost:5000/api/v1"

def print_section(title):
    """Print formatted section title"""
    print("\n" + "=" * 60)
    print(f" {title}")
    print("=" * 60)

def test_health():
    """Test health check endpoint"""
    print_section("1. HEALTH CHECK")
    try:
        response = requests.get(f"{API_BASE}/health", timeout=5)
        if response.status_code == 200:
            print("✓ API is online")
            print(json.dumps(response.json(), indent=2))
            return True
        else:
            print(f"✗ API returned status {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Cannot connect to API: {e}")
        print(f"  Make sure API is running: python distress_api.py")
        return False

def test_alert_endpoint():
    """Test alert sending endpoint"""
    print_section("2. TEST ALERT SENDING")
    try:
        payload = {
            "location": "Test Location - API Test",
            "contacts": {
                "police": ["+1234567890"],
                "family": ["test@example.com", "+0987654321"]
            }
        }
        
        print("Sending test alert with sample contacts...")
        print(f"Payload: {json.dumps(payload, indent=2)}")
        
        response = requests.post(
            f"{API_BASE}/alerts/test",
            json=payload,
            timeout=10
        )
        
        print(f"\nResponse Status: {response.status_code}")
        result = response.json()
        print(json.dumps(result, indent=2))
        
        if response.status_code == 200:
            print("\n✓ Alert test endpoint working!")
            if result.get('alerts_sent'):
                print(f"  Alerts sent: {result['alerts_sent']}")
            if result.get('alerts_failed'):
                print(f"  Alerts failed: {result['alerts_failed']}")
            return True
        else:
            print(f"\n✗ Alert test failed")
            return False
            
    except Exception as e:
        print(f"✗ Error testing alerts: {e}")
        return False

def get_status():
    """Get detection status"""
    print_section("3. CHECK DETECTION STATUS")
    try:
        response = requests.get(f"{API_BASE}/detection/status", timeout=5)
        if response.status_code == 200:
            data = response.json().get('data', {})
            print(f"Status: {data.get('status')}")
            print(f"Running: {data.get('is_running')}")
            print(f"Alert Triggered: {data.get('alert_triggered')}")
            
            alerts_sent = data.get('alerts_sent', [])
            alerts_failed = data.get('alerts_failed', [])
            
            if alerts_sent:
                print(f"\n✓ Alerts Sent ({len(alerts_sent)}):")
                for alert in alerts_sent:
                    print(f"  - {alert}")
            
            if alerts_failed:
                print(f"\n✗ Alerts Failed ({len(alerts_failed)}):")
                for alert in alerts_failed:
                    print(f"  - {alert}")
            
            metrics = data.get('metrics', {})
            print(f"\nMetrics:")
            print(f"  Total Alerts Sent: {metrics.get('alerts_sent_count', 0)}")
            print(f"  Total Alerts Failed: {metrics.get('alerts_failed_count', 0)}")
            
            return True
        else:
            print(f"✗ Status request failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"✗ Error getting status: {e}")
        return False

def start_detection():
    """Start detection with alert contacts"""
    print_section("4. START DETECTION WITH ALERTS")
    try:
        # Load alert contacts from file
        try:
            with open('alert_contacts.json', 'r') as f:
                alert_contacts = json.load(f)
        except:
            alert_contacts = {
                "police": ["+1234567890"],
                "family": ["family@example.com", "+0987654321"]
            }
        
        payload = {
            "keywords": ["help", "bachao"],
            "consecutive_count": 3,
            "reset_timeout": 5.0,
            "energy_threshold": 4000,
            "play_sound_alert": True,
            "sound_repeat_count": 5,
            "location": "Test Detection"
        }
        
        print("Starting detection with alert contacts...")
        print(f"Alert contacts loaded: {len(alert_contacts.get('police', []))} police + {len(alert_contacts.get('family', []))} family")
        print(f"Keywords: {payload['keywords']}")
        print(f"Required consecutive: {payload['consecutive_count']}")
        
        response = requests.post(
            f"{API_BASE}/detection/start",
            json=payload,
            timeout=5
        )
        
        print(f"\nResponse Status: {response.status_code}")
        result = response.json()
        
        if response.status_code == 200:
            print("✓ Detection started successfully!")
            print("\nNow say: 'help help help' or 'bachao bachao bachao'")
            print("The system will:")
            print("  1. Detect the keyword phrase")
            print("  2. Play alert sound")
            print("  3. Send alerts to configured contacts")
            print("  4. Return alert status in API response")
            return True
        else:
            print(f"✗ Failed to start detection")
            print(json.dumps(result, indent=2))
            return False
            
    except Exception as e:
        print(f"✗ Error starting detection: {e}")
        return False

def monitor_detection(duration=30):
    """Monitor detection status"""
    print_section(f"5. MONITORING DETECTION ({duration}s)")
    start_time = time.time()
    alert_found = False
    
    try:
        while time.time() - start_time < duration:
            response = requests.get(f"{API_BASE}/detection/status", timeout=5)
            if response.status_code == 200:
                data = response.json().get('data', {})
                
                if data.get('alert_triggered') and not alert_found:
                    alert_found = True
                    print(f"\n🚨 ALERT DETECTED!")
                    print(f"  Detected phrase: {data.get('last_detected_phrase')}")
                    print(f"  Keyword: {data.get('keyword_detected')}")
                    print(f"  Count: {data.get('keyword_count')}")
                    print(f"  Time: {data.get('detection_timestamp')}")
                    
                    alerts_sent = data.get('alerts_sent', [])
                    alerts_failed = data.get('alerts_failed', [])
                    
                    if alerts_sent:
                        print(f"\n✓ Alerts Sent:")
                        for alert in alerts_sent:
                            print(f"    - {alert}")
                    
                    if alerts_failed:
                        print(f"\n✗ Alerts Failed:")
                        for alert in alerts_failed:
                            print(f"    - {alert}")
                
                # Print status every 5 seconds
                if int(time.time() - start_time) % 5 == 0:
                    status = "🟢 RUNNING" if data.get('is_running') else "⚫ IDLE"
                    print(f"  [{int(time.time() - start_time)}s] {status} | Alert: {data.get('alert_triggered')}", end='\r')
            
            time.sleep(1)
        
        print("\n\nMonitoring complete.")
        
        # Get final status
        response = requests.get(f"{API_BASE}/detection/status", timeout=5)
        if response.status_code == 200:
            data = response.json().get('data', {})
            metrics = data.get('metrics', {})
            print(f"\nFinal Metrics:")
            print(f"  Total Distress Alerts: {metrics.get('distress_alerts', 0)}")
            print(f"  Total Alerts Sent: {metrics.get('alerts_sent_count', 0)}")
            print(f"  Total Alerts Failed: {metrics.get('alerts_failed_count', 0)}")
        
        return alert_found
        
    except KeyboardInterrupt:
        print("\n\nMonitoring stopped by user")
        return alert_found

def main():
    """Run all tests"""
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 58 + "║")
    print("║" + "   DISTRESS VOICE DETECTION - ALERT TESTING".center(58) + "║")
    print("║" + " " * 58 + "║")
    print("╚" + "=" * 58 + "╝")
    
    # Check API health
    if not test_health():
        print("\n❌ API is not running. Start it with:")
        print("   python distress_api.py")
        sys.exit(1)
    
    # Test alert endpoint
    test_alert_endpoint()
    
    # Get initial status
    get_status()
    
    # Ask user if they want to start detection
    print("\n" + "=" * 60)
    print(" NEXT STEPS")
    print("=" * 60)
    response = input("\nWould you like to start voice detection with alerts? (y/n): ").strip().lower()
    
    if response == 'y':
        if start_detection():
            duration = input("Monitor for how many seconds? (default 30): ").strip()
            try:
                duration = int(duration) if duration else 30
            except:
                duration = 30
            
            monitor_detection(duration)
    
    print("\n" + "=" * 60)
    print(" TEST COMPLETE")
    print("=" * 60)
    print("\nTo configure real alerts:")
    print("  1. Edit alert_contacts.json with your actual contacts")
    print("  2. Configure alert_sender.py with API credentials (Twilio/SMTP)")
    print("  3. Test with: python test_alerts_api.py")
    print("\n")

if __name__ == "__main__":
    main()
