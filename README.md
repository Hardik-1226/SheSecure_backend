# Distress Voice Detection System

A Python-based real-time voice recognition system that continuously monitors microphone input to detect distress keywords like "help" and "bachao".

## Features

- 🎤 Continuous real-time microphone monitoring
- 🔍 Keyword detection ("help", "bachao", and customizable)
- 🔊 **Loud sound alert** - Plays high-frequency beeps when distress is detected
- 📞 **Alert notifications** - Sends alerts to police station and family members via SMS/Email
- 🔢 **Consecutive detection** - Requires 3 consecutive keywords in one phrase (e.g., "help help help")
- 🔊 Automatic ambient noise adjustment
- 🧵 Background thread support for non-blocking operation
- ⚠️ Callback system for custom alert actions
- 🛡️ Robust error handling for microphone and recognition errors
- 📱 IoT/Embedded device compatible (Raspberry Pi, etc.)

## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. **Note for Raspberry Pi/Linux**: You may need to install additional system dependencies:
```bash
sudo apt-get update
sudo apt-get install portaudio19-dev python3-pyaudio
```

3. **Note for Windows**: PyAudio should install automatically via pip.

## Usage

### Basic Usage (Foreground)

```python
from detect_distress_voice import detect_distress_voice, send_alert

# Run detection (blocks until Ctrl+C)
detect_distress_voice(callback=send_alert)
```

### Background Thread Usage

```python
from detect_distress_voice import detect_distress_voice_background, send_alert

# Run in background thread (non-blocking)
thread = detect_distress_voice_background(callback=send_alert)

# Your other code can run here...
# The detection continues in the background

# Wait for thread (optional)
thread.join()
```

### Custom Callback Function

```python
def my_custom_alert():
    """Your custom alert logic"""
    print("Distress detected!")
    # Send SMS, email, location, etc.
    # send_sms("+1234567890", "Distress detected!")
    # send_location_to_server()

detect_distress_voice(callback=my_custom_alert)
```

### Custom Keywords

```python
# Detect custom keywords
detect_distress_voice(
    callback=send_alert,
    keywords=["help", "bachao", "emergency", "sos"]
)
```

### Advanced Configuration

```python
detect_distress_voice(
    callback=send_alert,
    keywords=["help", "bachao"],
    consecutive_count=3,  # Require 3 consecutive detections
    reset_timeout=5.0,  # Phrase time limit: 5 seconds
    play_sound_alert=True,  # Enable loud sound alert
    sound_repeat_count=5,  # Repeat sound 5 times
    energy_threshold=3000,  # Lower = more sensitive
    adjust_for_ambient_noise=True,
    ambient_noise_duration=2.0,  # Sample noise for 2 seconds
    language="en"  # Language code
)
```

### Alert Notifications Setup

1. **Create contacts file**: Copy `alert_contacts.json.example` to `alert_contacts.json`:
```bash
cp alert_contacts.json.example alert_contacts.json
```

2. **Edit contacts**: Open `alert_contacts.json` and add your contacts:
```json
{
    "police": ["+1234567890", "+0987654321"],
    "family": ["family@example.com", "+1111111111"]
}
```

3. **Configure SMS/Email** (Optional):
   - **For Twilio SMS**: Install `twilio` and set environment variables:
     ```bash
     pip install twilio
     export TWILIO_ACCOUNT_SID="your_account_sid"
     export TWILIO_AUTH_TOKEN="your_auth_token"
     export TWILIO_FROM_NUMBER="+1234567890"
     ```
   
   - **For AWS SNS SMS**: Install `boto3` and configure AWS credentials:
     ```bash
     pip install boto3
     export AWS_ACCESS_KEY_ID="your_access_key"
     export AWS_SECRET_ACCESS_KEY="your_secret_key"
     export AWS_REGION="us-east-1"
     ```
   
   - **For Email (SMTP)**: Set environment variables:
     ```bash
     export SMTP_SERVER="smtp.gmail.com"
     export SMTP_PORT="587"
     export SMTP_USERNAME="your_email@gmail.com"
     export SMTP_PASSWORD="your_app_password"
     ```

4. **Run with alerts**:
```python
from detect_distress_voice import detect_distress_voice_background, load_alert_contacts

# Load contacts from file
contacts = load_alert_contacts("alert_contacts.json")

detect_distress_voice_background(
    keywords=["help", "bachao"],
    consecutive_count=3,
    play_sound_alert=True,
    sound_repeat_count=5,  # Louder alert
    alert_contacts=contacts,
    location="Current Location"  # Add GPS location if available
)
```

## Parameters

- `callback`: Function to call when distress keyword is detected
- `keywords`: List of keywords to detect (default: ["help", "bachao"])
- `energy_threshold`: Microphone sensitivity (0-4000, default: 4000)
- `adjust_for_ambient_noise`: Auto-adjust for background noise (default: True)
- `ambient_noise_duration`: Seconds to sample ambient noise (default: 1.0)
- `language`: Language code for recognition (default: "en")

## Error Handling

The function handles:
- Microphone not found/not accessible
- Unintelligible speech (silently continues)
- Speech recognition service errors (retries automatically)
- Network connectivity issues

## Requirements

- Python 3.6+
- Microphone connected and accessible
- Internet connection (for Google Speech Recognition API)
- `speech_recognition` library
- `pyaudio` library

## Notes

- Uses Google Speech Recognition API (free, no API key required)
- Requires internet connection for speech recognition
- For offline use, consider using `recognize_sphinx()` (requires additional setup)
- Optimized for IoT devices with limited resources

## Troubleshooting

**Microphone not detected:**
- Check microphone permissions
- Verify microphone is connected
- On Linux: `sudo apt-get install portaudio19-dev`

**Poor recognition accuracy:**
- Adjust `energy_threshold` (lower = more sensitive)
- Increase `ambient_noise_duration` for better noise adjustment
- Speak clearly and reduce background noise

**Import errors:**
- Install system dependencies (portaudio19-dev on Linux)
- Reinstall: `pip install --upgrade pyaudio`

