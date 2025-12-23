#!/usr/bin/env python
"""
Twilio Setup Helper Script

This script helps you configure Twilio for SMS alerts.
You'll need a Twilio account and credentials from https://www.twilio.com/
"""

import os
import sys

def setup_twilio():
    """Interactive setup for Twilio credentials"""
    print("=" * 60)
    print("Twilio SMS Setup")
    print("=" * 60)
    print()
    print("To use Twilio SMS alerts, you need:")
    print("1. A Twilio account (sign up at https://www.twilio.com/)")
    print("2. Account SID (found in Twilio Console)")
    print("3. Auth Token (found in Twilio Console)")
    print("4. A Twilio phone number (purchased from Twilio)")
    print()
    
    # Get credentials from user
    account_sid = input("Enter your Twilio Account SID: ").strip()
    auth_token = input("Enter your Twilio Auth Token: ").strip()
    from_number = input("Enter your Twilio phone number (E.164 format, e.g., +1234567890): ").strip()
    
    if not all([account_sid, auth_token, from_number]):
        print("\n❌ Error: All fields are required!")
        return False
    
    # Test Twilio connection
    print("\n" + "=" * 60)
    print("Testing Twilio connection...")
    print("=" * 60)
    
    try:
        from twilio.rest import Client
        
        client = Client(account_sid, auth_token)
        # Try to fetch account info to verify credentials
        account = client.api.accounts(account_sid).fetch()
        print(f"✓ Twilio connection successful!")
        print(f"  Account Name: {account.friendly_name}")
        print(f"  Status: {account.status}")
    except ImportError:
        print("❌ Twilio package not installed!")
        print("   Install it with: pip install twilio")
        return False
    except Exception as e:
        print(f"❌ Twilio connection failed: {e}")
        print("   Please check your credentials and try again.")
        return False
    
    # Save to environment file
    print("\n" + "=" * 60)
    print("Saving credentials...")
    print("=" * 60)
    
    env_file = ".env"
    env_content = []
    
    # Read existing .env if it exists
    if os.path.exists(env_file):
        with open(env_file, 'r') as f:
            env_content = f.readlines()
    
    # Remove old Twilio entries
    env_content = [line for line in env_content 
                   if not line.startswith('TWILIO_')]
    
    # Add new Twilio entries
    env_content.append(f"TWILIO_ACCOUNT_SID={account_sid}\n")
    env_content.append(f"TWILIO_AUTH_TOKEN={auth_token}\n")
    env_content.append(f"TWILIO_FROM_NUMBER={from_number}\n")
    
    # Write to .env file
    try:
        with open(env_file, 'w') as f:
            f.writelines(env_content)
        print(f"✓ Credentials saved to {env_file}")
    except Exception as e:
        print(f"⚠️ Could not save to .env file: {e}")
        print("\nPlease set these environment variables manually:")
        print(f"export TWILIO_ACCOUNT_SID={account_sid}")
        print(f"export TWILIO_AUTH_TOKEN={auth_token}")
        print(f"export TWILIO_FROM_NUMBER={from_number}")
        return False
    
    # Create .env loader script
    print("\n" + "=" * 60)
    print("Creating environment loader...")
    print("=" * 60)
    
    loader_content = """# Load Twilio credentials from .env file
import os
from pathlib import Path

env_file = Path(__file__).parent / '.env'
if env_file.exists():
    with open(env_file, 'r') as f:
        for line in f:
            if '=' in line and not line.strip().startswith('#'):
                key, value = line.strip().split('=', 1)
                os.environ[key] = value
"""
    
    try:
        with open('load_env.py', 'w') as f:
            f.write(loader_content)
        print("✓ Created load_env.py helper script")
    except Exception as e:
        print(f"⚠️ Could not create loader: {e}")
    
    print("\n" + "=" * 60)
    print("Setup Complete!")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Test SMS sending with: python test_twilio.py")
    print("2. Update alert_contacts.json with phone numbers")
    print("3. Run detect_distress_voice.py")
    print()
    
    return True


def test_twilio_sms():
    """Test sending an SMS via Twilio"""
    print("=" * 60)
    print("Testing Twilio SMS")
    print("=" * 60)
    
    # Load environment variables from .env file
    env_file = ".env"
    if os.path.exists(env_file):
        with open(env_file, 'r') as f:
            for line in f:
                if '=' in line and not line.strip().startswith('#'):
                    key, value = line.strip().split('=', 1)
                    os.environ[key] = value
    
    account_sid = os.getenv('TWILIO_ACCOUNT_SID')
    auth_token = os.getenv('TWILIO_AUTH_TOKEN')
    from_number = os.getenv('TWILIO_FROM_NUMBER')
    
    if not all([account_sid, auth_token, from_number]):
        print("❌ Twilio credentials not found!")
        print("   Run: python setup_twilio.py")
        return False
    
    try:
        from twilio.rest import Client
        
        client = Client(account_sid, auth_token)
        
        # Get test phone number
        test_number = input("\nEnter a phone number to test (E.164 format, e.g., +1234567890): ").strip()
        if not test_number:
            print("❌ Phone number required for test")
            return False
        
        test_message = "🧪 Test message from Distress Voice Detection System"
        
        print(f"\nSending test SMS to {test_number}...")
        message = client.messages.create(
            body=test_message,
            from_=from_number,
            to=test_number
        )
        
        print(f"✓ SMS sent successfully!")
        print(f"  Message SID: {message.sid}")
        print(f"  Status: {message.status}")
        print(f"\nCheck your phone for the test message!")
        
        return True
        
    except ImportError:
        print("❌ Twilio package not installed!")
        print("   Install it with: pip install twilio")
        return False
    except Exception as e:
        print(f"❌ Error sending SMS: {e}")
        return False


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        test_twilio_sms()
    else:
        setup_twilio()

