#!/usr/bin/env python
"""
Test Twilio SMS Sending

This script tests if Twilio is properly configured and can send SMS.
"""

import os
import sys

# Load environment variables from .env file
env_file = ".env"
if os.path.exists(env_file):
    with open(env_file, 'r') as f:
        for line in f:
            if '=' in line and not line.strip().startswith('#'):
                key, value = line.strip().split('=', 1)
                os.environ[key] = value

def test_twilio():
    """Test Twilio configuration and send a test SMS"""
    print("=" * 60)
    print("Twilio SMS Test")
    print("=" * 60)
    print()
    
    # Check if Twilio is installed
    try:
        from twilio.rest import Client
    except ImportError:
        print("❌ Twilio package not installed!")
        print("   Install it with: pip install twilio")
        return False
    
    # Get credentials from environment
    account_sid = os.getenv('TWILIO_ACCOUNT_SID')
    auth_token = os.getenv('TWILIO_AUTH_TOKEN')
    from_number = os.getenv('TWILIO_FROM_NUMBER')
    
    if not account_sid:
        print("❌ TWILIO_ACCOUNT_SID not set!")
        print("   Run: python setup_twilio.py")
        return False
    
    if not auth_token:
        print("❌ TWILIO_AUTH_TOKEN not set!")
        print("   Run: python setup_twilio.py")
        return False
    
    if not from_number:
        print("❌ TWILIO_FROM_NUMBER not set!")
        print("   Run: python setup_twilio.py")
        return False
    
    print("✓ Twilio credentials found")
    print(f"  Account SID: {account_sid[:10]}...")
    print(f"  From Number: {from_number}")
    print()
    
    # Test connection
    try:
        client = Client(account_sid, auth_token)
        account = client.api.accounts(account_sid).fetch()
        print(f"✓ Twilio connection successful!")
        print(f"  Account: {account.friendly_name}")
        print()
    except Exception as e:
        print(f"❌ Twilio connection failed: {e}")
        return False
    
    # Test SMS sending
    test_number = input("Enter phone number to send test SMS (E.164 format, e.g., +1234567890): ").strip()
    if not test_number:
        print("❌ Phone number required")
        return False
    
    test_message = "🧪 Test: Distress Voice Detection System is working!"
    
    try:
        print(f"\nSending test SMS to {test_number}...")
        message = client.messages.create(
            body=test_message,
            from_=from_number,
            to=test_number
        )
        
        print(f"✓ SMS sent successfully!")
        print(f"  Message SID: {message.sid}")
        print(f"  Status: {message.status}")
        print(f"  To: {message.to}")
        print(f"\n✅ Check your phone for the test message!")
        return True
        
    except Exception as e:
        print(f"❌ Error sending SMS: {e}")
        print("\nCommon issues:")
        print("1. Phone number not verified (if using trial account)")
        print("2. Invalid phone number format (must be E.164: +1234567890)")
        print("3. Insufficient Twilio account balance")
        return False


if __name__ == "__main__":
    success = test_twilio()
    sys.exit(0 if success else 1)

