"""
Alert Sender Module

This module provides implementations for sending alerts via SMS and Email.
You need to configure API credentials for the services you want to use.

Supported Services:
- Twilio (SMS)
- AWS SNS (SMS)
- SMTP (Email - Gmail, Outlook, etc.)

Setup:
1. Install dependencies: pip install twilio (for SMS) or boto3 (for AWS SNS)
2. Run: python setup_twilio.py (for Twilio setup)
3. Configure contacts in alert_contacts.json
"""

import os
from typing import List, Optional

# Try to load environment variables from .env file
try:
    from load_env import *
except ImportError:
    pass


def send_sms_twilio(phone_number: str, message: str) -> bool:
    """
    Send SMS using Twilio API.
    
    Requirements:
        pip install twilio
    
    Environment Variables:
        TWILIO_ACCOUNT_SID: Your Twilio Account SID
        TWILIO_AUTH_TOKEN: Your Twilio Auth Token
        TWILIO_FROM_NUMBER: Your Twilio phone number
    
    Args:
        phone_number: Recipient phone number (E.164 format: +1234567890)
        message: Message to send
    
    Returns:
        True if sent successfully, False otherwise
    """
    try:
        from twilio.rest import Client
        
        account_sid = os.getenv('TWILIO_ACCOUNT_SID')
        auth_token = os.getenv('TWILIO_AUTH_TOKEN')
        from_number = os.getenv('TWILIO_FROM_NUMBER')
        
        if not all([account_sid, auth_token, from_number]):
            print("⚠️ Twilio credentials not configured. Set TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, and TWILIO_FROM_NUMBER")
            return False
        
        client = Client(account_sid, auth_token)
        message_obj = client.messages.create(
            body=message,
            from_=from_number,
            to=phone_number
        )
        print(f"   ✓ SMS sent via Twilio (SID: {message_obj.sid})")
        return True
    except ImportError:
        print("   ⚠️ Twilio not installed. Install with: pip install twilio")
        return False
    except Exception as e:
        print(f"   ✗ Twilio error: {e}")
        return False


def send_sms_aws_sns(phone_number: str, message: str) -> bool:
    """
    Send SMS using AWS SNS.
    
    Requirements:
        pip install boto3
    
    Environment Variables:
        AWS_ACCESS_KEY_ID: Your AWS Access Key
        AWS_SECRET_ACCESS_KEY: Your AWS Secret Key
        AWS_REGION: AWS region (e.g., 'us-east-1')
    
    Args:
        phone_number: Recipient phone number (E.164 format: +1234567890)
        message: Message to send
    
    Returns:
        True if sent successfully, False otherwise
    """
    try:
        import boto3
        
        region = os.getenv('AWS_REGION', 'us-east-1')
        sns_client = boto3.client('sns', region_name=region)
        
        response = sns_client.publish(
            PhoneNumber=phone_number,
            Message=message
        )
        print(f"   ✓ SMS sent via AWS SNS (MessageId: {response['MessageId']})")
        return True
    except ImportError:
        print("   ⚠️ boto3 not installed. Install with: pip install boto3")
        return False
    except Exception as e:
        print(f"   ✗ AWS SNS error: {e}")
        return False


def send_email_smtp(recipient: str, subject: str, message: str) -> bool:
    """
    Send email using SMTP.
    
    Environment Variables:
        SMTP_SERVER: SMTP server (e.g., 'smtp.gmail.com')
        SMTP_PORT: SMTP port (e.g., 587)
        SMTP_USERNAME: Your email address
        SMTP_PASSWORD: Your email password or app password
        SMTP_USE_TLS: Use TLS (True/False, default: True)
    
    Args:
        recipient: Recipient email address
        subject: Email subject
        message: Email body
    
    Returns:
        True if sent successfully, False otherwise
    """
    try:
        import smtplib
        from email.mime.text import MIMEText
        from email.mime.multipart import MIMEMultipart
        
        smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        smtp_port = int(os.getenv('SMTP_PORT', '587'))
        smtp_username = os.getenv('SMTP_USERNAME')
        smtp_password = os.getenv('SMTP_PASSWORD')
        use_tls = os.getenv('SMTP_USE_TLS', 'True').lower() == 'true'
        
        if not all([smtp_username, smtp_password]):
            print("⚠️ SMTP credentials not configured. Set SMTP_USERNAME and SMTP_PASSWORD")
            return False
        
        # Create message
        msg = MIMEMultipart()
        msg['From'] = smtp_username
        msg['To'] = recipient
        msg['Subject'] = subject
        msg.attach(MIMEText(message, 'plain'))
        
        # Send email
        server = smtplib.SMTP(smtp_server, smtp_port)
        if use_tls:
            server.starttls()
        server.login(smtp_username, smtp_password)
        server.send_message(msg)
        server.quit()
        
        print(f"   ✓ Email sent to {recipient}")
        return True
    except Exception as e:
        print(f"   ✗ SMTP error: {e}")
        return False


def send_alert_to_contact(contact: str, message: str, method: str = "auto") -> bool:
    """
    Send alert to a contact using the specified method.
    
    Args:
        contact: Contact information (phone number or email)
        message: Alert message
        method: 'auto', 'sms', 'email', 'twilio', 'aws_sns', 'smtp'
               'auto' detects based on contact format
    
    Returns:
        True if sent successfully, False otherwise
    """
    # Auto-detect method based on contact format
    if method == "auto":
        if "@" in contact:
            method = "email"
        elif contact.startswith("+") or contact.replace("-", "").replace(" ", "").isdigit():
            method = "sms"
        else:
            method = "email"
    
    # Send based on method
    if method == "sms" or method == "twilio":
        return send_sms_twilio(contact, message)
    elif method == "aws_sns":
        return send_sms_aws_sns(contact, message)
    elif method == "email" or method == "smtp":
        return send_email_smtp(contact, "🚨 DISTRESS ALERT", message)
    else:
        print(f"   ⚠️ Unknown method: {method}")
        return False

