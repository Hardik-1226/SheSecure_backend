# Alert Configuration Guide

## Current Status
✅ Voice detection is working - "Chinese ladki" was detected as distress
✅ Alert system is triggering correctly
⚠️ Alerts are being LOGGED but not SENT (no API credentials configured)

## Your Options

### Option 1: Keep Logging Only (Current Setup)
- Alerts are logged to console and `alert_events.json`
- No actual SMS/Email sent
- Good for testing and development
- **No configuration needed**

### Option 2: Enable Real SMS Alerts (Twilio)
1. Sign up at https://www.twilio.com/try-twilio (free trial available)
2. Get your credentials:
   - Account SID
   - Auth Token
   - Twilio phone number
3. Create `.env` file in `d:\secure\`:
   ```
   TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxx
   TWILIO_AUTH_TOKEN=your_auth_token
   TWILIO_FROM_NUMBER=+1234567890
   ```
4. Restart the API

### Option 3: Enable Real Email Alerts (Gmail)
1. Use your Gmail account
2. Generate App Password:
   - Go to Google Account → Security → 2-Step Verification → App passwords
   - Generate password for "Mail"
3. Create `.env` file in `d:\secure\`:
   ```
   SMTP_SERVER=smtp.gmail.com
   SMTP_PORT=587
   SMTP_USERNAME=your_email@gmail.com
   SMTP_PASSWORD=your_app_password_here
   SMTP_USE_TLS=True
   ```
4. Restart the API

## Quick Setup (Choose One)

### For SMS Only:
```bash
# Copy example file
cp .env.example .env

# Edit .env and add your Twilio credentials
notepad .env

# Restart API
python distress_api.py
```

### For Email Only:
```bash
# Copy example file
cp .env.example .env

# Edit .env and add your Gmail credentials
notepad .env

# Restart API
python distress_api.py
```

## Testing

After configuring credentials, test with:
```bash
python -c "from alert_sender import send_sms_twilio; send_sms_twilio('+1234567890', 'Test message')"
```

Or:
```bash
python -c "from alert_sender import send_email_smtp; send_email_smtp('test@example.com', 'Test', 'Test message')"
```

## Current Behavior (Without Credentials)

When distress is detected:
1. ✅ Voice detection works
2. ✅ Alert callback triggered
3. ✅ Alert event created in `alert_events.json`
4. ✅ Alert logged to console
5. ✅ Mobile app receives alert via API
6. ⚠️ SMS/Email NOT sent (marked as "logged")

## What You're Seeing Now

```
⚠️ Twilio credentials not configured
⚠️ SMTP credentials not configured
```

This is **NORMAL** if you haven't configured API credentials yet. 
The system is still working - alerts are being tracked and your mobile app is receiving them!

## Do You Need Real SMS/Email?

**NO** - If you only need alerts in your mobile app (which you already have working)
**YES** - If you want to alert police/family who don't have your mobile app

Your choice depends on your use case!
