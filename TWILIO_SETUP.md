# Twilio SMS Setup Guide

This guide will help you set up Twilio for sending SMS alerts to police and family members.

## Step 1: Create a Twilio Account

1. Go to https://www.twilio.com/
2. Sign up for a free account (trial account available)
3. Verify your email and phone number

## Step 2: Get Your Twilio Credentials

1. Log in to your Twilio Console: https://console.twilio.com/
2. Find your **Account SID** and **Auth Token** on the dashboard
3. Go to **Phone Numbers** → **Manage** → **Buy a number** (or use trial number)
4. Copy your Twilio phone number (format: +1234567890)

## Step 3: Configure Twilio in This Project

### Option A: Interactive Setup (Recommended)

Run the setup script:

```bash
python setup_twilio.py
```

This will:
- Ask for your Twilio credentials
- Test the connection
- Save credentials to `.env` file
- Create `load_env.py` helper script

### Option B: Manual Setup

1. Create a `.env` file in the project root:
```bash
TWILIO_ACCOUNT_SID=your_account_sid_here
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_FROM_NUMBER=+1234567890
```

2. Or set environment variables:
```bash
# Windows PowerShell
$env:TWILIO_ACCOUNT_SID="your_account_sid"
$env:TWILIO_AUTH_TOKEN="your_auth_token"
$env:TWILIO_FROM_NUMBER="+1234567890"

# Windows CMD
set TWILIO_ACCOUNT_SID=your_account_sid
set TWILIO_AUTH_TOKEN=your_auth_token
set TWILIO_FROM_NUMBER=+1234567890

# Linux/Mac
export TWILIO_ACCOUNT_SID="your_account_sid"
export TWILIO_AUTH_TOKEN="your_auth_token"
export TWILIO_FROM_NUMBER="+1234567890"
```

## Step 4: Test Twilio Setup

Test if everything is working:

```bash
python test_twilio.py
```

This will:
- Check if credentials are configured
- Test Twilio connection
- Send a test SMS to a phone number you specify

## Step 5: Update Alert Contacts

Edit `alert_contacts.json` and add phone numbers in E.164 format:

```json
{
    "police": ["+1234567890", "+0987654321"],
    "family": ["+1111111111", "+2222222222"]
}
```

**Important:** 
- Phone numbers must be in E.164 format: `+[country code][number]`
- Example: `+1234567890` (US), `+919876543210` (India)

## Step 6: Run the Distress Detection System

```bash
python detect_distress_voice.py
```

When distress is detected, SMS alerts will be sent automatically!

## Troubleshooting

### "Twilio credentials not configured"
- Make sure `.env` file exists and has correct values
- Or set environment variables manually
- Run `python setup_twilio.py` again

### "Phone number not verified" (Trial Account)
- Twilio trial accounts can only send SMS to verified numbers
- Verify numbers in Twilio Console → Phone Numbers → Verified Caller IDs
- Or upgrade to a paid account

### "Invalid phone number format"
- Use E.164 format: `+[country code][number]`
- No spaces, dashes, or parentheses
- Example: `+1234567890` ✅, `(123) 456-7890` ❌

### "Insufficient balance"
- Check your Twilio account balance
- Add credits in Twilio Console → Billing

## Twilio Trial Account Limitations

- Can only send SMS to verified phone numbers
- Limited number of messages per day
- Upgrade to paid account for production use

## Next Steps

- Set up email alerts (see README.md)
- Configure GPS location tracking
- Customize alert messages

