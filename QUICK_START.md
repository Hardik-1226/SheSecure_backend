# Quick Start Guide - Distress Voice Detection System

## 30-Second Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt flask requests

# 2. Verify setup
python test_import.py

# 3. Start API server
python distress_api.py
```

Server is now running at: `http://localhost:5000/api/v1`

---

## Most Used Commands

### Start Voice Detection
```bash
python detect_distress_voice.py
```
Say "help help help" or "bachao bachao bachao" → Alert triggers

### Start REST API
```bash
python distress_api.py
```
API endpoints ready for mobile app integration

### Test Setup
```bash
python test_import.py
python test_api_simple.py
```

---

## Key Files

| File | Purpose |
|------|---------|
| `detect_distress_voice.py` | Core detection engine |
| `distress_api.py` | REST API server |
| `alert_contacts.json` | Emergency contacts (edit with your numbers) |
| `alert_sender.py` | Send SMS/Email alerts |

---

## API Usage Examples

### Check API Health
```bash
curl http://localhost:5000/api/v1/health
```

### Start Detection
```bash
curl -X POST http://localhost:5000/api/v1/detection/start \
  -H "Content-Type: application/json" \
  -d '{"keywords": ["help", "bachao"]}'
```

### Check Status
```bash
curl http://localhost:5000/api/v1/detection/status
```

### Stop Detection
```bash
curl -X POST http://localhost:5000/api/v1/detection/stop
```

---

## Common Settings

### Energy Threshold (Microphone Sensitivity)
- **2000** = Very sensitive (might catch whispers)
- **3000** = Sensitive (good for quiet rooms)
- **4000** = Normal (default, balanced)
- **5000** = Less sensitive (good for noisy environments)

### Consecutive Count (How many times keyword must be repeated)
- **2** = Lenient (less strict)
- **3** = Normal (default, "help help help")
- **5** = Strict (very strict)

### Reset Timeout (Phrase time limit in seconds)
- **3.0** = Short (quick phrases only)
- **5.0** = Normal (default)
- **10.0** = Long (allow longer phrases)

---

## Emergency Contacts Configuration

Edit `alert_contacts.json`:

```json
{
    "police": [
        "+911",              // Police emergency
        "+1-555-123-4567"    // Local station
    ],
    "family": [
        "mom@email.com",     // Email alert
        "+1-555-999-8888"    // SMS alert
    ]
}
```

---

## Python Code Examples

### Run Detection in Your Code
```python
from detect_distress_voice import detect_distress_voice

# Simple usage
detect_distress_voice()

# With custom keywords
detect_distress_voice(
    keywords=["help", "emergency"],
    consecutive_count=2,
    play_sound_alert=True
)
```

### Background Thread Usage
```python
from detect_distress_voice import detect_distress_voice_background

# Runs in background, doesn't block
thread = detect_distress_voice_background(keywords=["help", "bachao"])

# Do other work here...
# Thread continues running in background
```

### Custom Alert Callback
```python
def my_alert():
    print("DISTRESS DETECTED!")
    # Send email, SMS, location, etc.

detect_distress_voice(callback=my_alert)
```

---

## Mobile App Integration

### React Native Example
```javascript
const API = 'http://your-server:5000/api/v1';

// Start detection
await fetch(`${API}/detection/start`, { method: 'POST' });

// Check status
const status = await fetch(`${API}/detection/status`).then(r => r.json());

if (status.data.alert_triggered) {
  Alert.alert('EMERGENCY', 'Distress signal detected!');
}
```

### Flutter Example
```dart
final response = await http.post(
  Uri.parse('http://your-server:5000/api/v1/detection/start'),
  body: jsonEncode({'keywords': ['help', 'bachao']})
);
```

### JavaScript Example
```javascript
// Polling method
setInterval(async () => {
  const resp = await fetch('http://localhost:5000/api/v1/detection/status');
  const data = await resp.json();
  
  if (data.data.alert_triggered) {
    showAlert('DISTRESS DETECTED!');
  }
}, 1000);
```

---

## API Endpoints Reference

```
Health & Config:
  GET  /api/v1/health                    Health check
  GET  /api/v1/config                    Get configuration

Detection Control:
  GET  /api/v1/detection/status          Current status
  POST /api/v1/detection/start           Start listening
  POST /api/v1/detection/stop            Stop listening
  POST /api/v1/detection/reset-alert     Reset alert flag
  GET  /api/v1/detection/metrics         Get statistics

Contacts:
  GET  /api/v1/contacts/load             Load contacts
  POST /api/v1/contacts/save             Save contacts
  POST /api/v1/contacts/create-sample    Create sample file
```

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| "Microphone not found" | Check microphone is connected, not muted |
| "Speech not recognized" | Speak more clearly, reduce background noise |
| "Keywords not detected" | Lower `energy_threshold`, increase ambient noise duration |
| "API won't start" | Check port 5000 is free, or use different port |
| "Connection refused" | Make sure `distress_api.py` is running |

---

## Testing Workflow

1. **Verify installation:**
   ```bash
   python test_import.py
   ```

2. **Test with voice detection:**
   ```bash
   python detect_distress_voice.py
   # Say "help help help" → Should trigger alert
   ```

3. **Test API:**
   ```bash
   python distress_api.py
   # In another terminal: python test_api_simple.py
   ```

4. **Integrate with mobile app**
   - Update API URL in mobile app
   - Test endpoints with Postman or curl
   - Implement alert UI

---

## Network Configuration

### Local Testing
- Server: `http://localhost:5000`
- Client: Same machine

### Network Testing
- Find server IP: `ipconfig` (Windows) or `ifconfig` (Linux/Mac)
- Server: `http://<SERVER_IP>:5000`
- Client: Different machine on same network

### Internet Testing
- Use ngrok or similar to expose: `ngrok http 5000`
- Server: `https://<ngrok-url>`
- Client: Mobile app on internet

---

## Performance Tips

1. **Reduce CPU usage:**
   - Increase `energy_threshold` to skip silent audio
   - Use smaller `consecutive_count`

2. **Improve accuracy:**
   - Run `adjust_for_ambient_noise=True` (default)
   - Increase `ambient_noise_duration` to 2-3 seconds

3. **Faster response:**
   - Reduce `reset_timeout` to 3-4 seconds
   - Lower `energy_threshold` for quicker detection

---

## Next Steps

1. Follow **DEPLOYMENT_GUIDE.md** for complete setup
2. Check **MOBILE_INTEGRATION_GUIDE.md** for app integration
3. Customize `alert_contacts.json` with your emergency numbers
4. Test with real voice input
5. Deploy to production (see DEPLOYMENT_GUIDE.md)

---

**For detailed documentation, see:**
- `README.md` - Full project documentation
- `DEPLOYMENT_GUIDE.md` - Complete deployment steps
- `MOBILE_INTEGRATION_GUIDE.md` - Mobile app integration examples
