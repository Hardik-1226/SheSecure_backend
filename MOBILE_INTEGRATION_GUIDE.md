# Distress Voice Detection - Mobile Frontend Integration Guide

## Overview
The Distress Voice Detection system now provides a REST API that outputs JSON responses, making it easy to integrate with your mobile application frontend.

## Setup

### 1. Install Required Dependencies
```bash
pip install flask
```

Or use the provided requirements:
```bash
pip install -r requirements.txt
```

### 2. Start the API Server
```bash
python distress_api.py
```

The server will start on `http://localhost:5000`

## API Endpoints

### 1. Health Check
**Endpoint:** `GET /api/v1/health`

**Description:** Check if the API is running

**Response:**
```json
{
  "status": "ok",
  "service": "Distress Voice Detection API",
  "version": "1.0.0",
  "timestamp": "2025-12-04T10:30:45.123456"
}
```

---

### 2. Get Detection Status
**Endpoint:** `GET /api/v1/detection/status`

**Description:** Get current status of voice detection

**Response:**
```json
{
  "success": true,
  "data": {
    "status": "running",
    "is_running": true,
    "alert_triggered": false,
    "last_detected_phrase": "hello world",
    "keyword_detected": null,
    "keyword_count": 0,
    "detection_timestamp": null,
    "metrics": {
      "total_phrases": 45,
      "distress_alerts": 2,
      "start_time": "2025-12-04T10:00:00.000000"
    },
    "error": null
  },
  "timestamp": "2025-12-04T10:30:45.123456"
}
```

---

### 3. Start Detection
**Endpoint:** `POST /api/v1/detection/start`

**Description:** Start listening for distress keywords

**Request Body (optional):**
```json
{
  "keywords": ["help", "bachao"],
  "consecutive_count": 3,
  "reset_timeout": 5.0,
  "energy_threshold": 4000,
  "play_sound_alert": true,
  "sound_repeat_count": 5,
  "location": "Room 101",
  "language": "en"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Detection started successfully",
  "status": "running",
  "configuration": {
    "keywords": ["help", "bachao"],
    "consecutive_count": 3,
    "reset_timeout": 5.0,
    "energy_threshold": 4000,
    "play_sound_alert": true,
    "language": "en",
    "location": "Room 101"
  },
  "timestamp": "2025-12-04T10:30:45.123456"
}
```

---

### 4. Stop Detection
**Endpoint:** `POST /api/v1/detection/stop`

**Description:** Stop listening for distress keywords

**Response:**
```json
{
  "success": true,
  "message": "Detection stopped successfully",
  "status": "idle",
  "timestamp": "2025-12-04T10:30:45.123456"
}
```

---

### 5. Reset Alert
**Endpoint:** `POST /api/v1/detection/reset-alert`

**Description:** Reset the alert flag after frontend acknowledges it (call this after showing alert to user)

**Response:**
```json
{
  "success": true,
  "message": "Alert flag reset",
  "status": "running",
  "timestamp": "2025-12-04T10:30:45.123456"
}
```

---

### 6. Get Metrics
**Endpoint:** `GET /api/v1/detection/metrics`

**Description:** Get detection statistics and metrics

**Response:**
```json
{
  "success": true,
  "data": {
    "total_phrases": 45,
    "distress_alerts": 2,
    "start_time": "2025-12-04T10:00:00.000000"
  },
  "timestamp": "2025-12-04T10:30:45.123456"
}
```

---

### 7. Load Alert Contacts
**Endpoint:** `GET /api/v1/contacts/load`

**Description:** Load emergency contacts configuration

**Response:**
```json
{
  "success": true,
  "contacts": {
    "police": ["+1234567890", "+0987654321"],
    "family": ["family@example.com", "+1111111111"]
  },
  "timestamp": "2025-12-04T10:30:45.123456"
}
```

---

### 8. Save Alert Contacts
**Endpoint:** `POST /api/v1/contacts/save`

**Description:** Save or update emergency contacts

**Request Body:**
```json
{
  "police": ["+911", "+1234567890"],
  "family": ["mom@email.com", "+1111111111", "dad@email.com"]
}
```

**Response:**
```json
{
  "success": true,
  "message": "Contacts saved successfully",
  "contacts": {
    "police": ["+911", "+1234567890"],
    "family": ["mom@email.com", "+1111111111", "dad@email.com"]
  },
  "timestamp": "2025-12-04T10:30:45.123456"
}
```

---

### 9. Create Sample Contacts
**Endpoint:** `POST /api/v1/contacts/create-sample`

**Description:** Create a sample contacts file for configuration

**Response:**
```json
{
  "success": true,
  "message": "Sample contacts file created",
  "file": "alert_contacts.json",
  "timestamp": "2025-12-04T10:30:45.123456"
}
```

---

### 10. Get Configuration
**Endpoint:** `GET /api/v1/config`

**Description:** Get API configuration and default values

**Response:**
```json
{
  "success": true,
  "config": {
    "default_keywords": ["help", "bachao"],
    "default_consecutive_count": 3,
    "default_reset_timeout": 5.0,
    "default_energy_threshold": 4000,
    "default_language": "en",
    "supported_languages": ["en", "hi", "ur"],
    "default_play_sound_alert": true,
    "default_sound_repeat_count": 5
  },
  "timestamp": "2025-12-04T10:30:45.123456"
}
```

---

## Mobile Frontend Integration Examples

### React Native Example
```javascript
const API_URL = 'http://your-server:5000/api/v1';

// Start detection
async function startDetection() {
  try {
    const response = await fetch(`${API_URL}/detection/start`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        keywords: ['help', 'bachao'],
        consecutive_count: 3,
        location: 'Current Location'
      })
    });
    const data = await response.json();
    console.log('Detection started:', data);
  } catch (error) {
    console.error('Error:', error);
  }
}

// Check status periodically
async function checkStatus() {
  try {
    const response = await fetch(`${API_URL}/detection/status`);
    const data = await response.json();
    
    if (data.data.alert_triggered) {
      // Show alert to user
      Alert.alert('🚨 DISTRESS ALERT', 'Emergency signal detected!', [
        {
          text: 'OK',
          onPress: () => resetAlert()
        }
      ]);
    }
    
    return data.data;
  } catch (error) {
    console.error('Error:', error);
  }
}

// Reset alert after user acknowledges
async function resetAlert() {
  try {
    const response = await fetch(`${API_URL}/detection/reset-alert`, {
      method: 'POST'
    });
    const data = await response.json();
    console.log('Alert reset:', data);
  } catch (error) {
    console.error('Error:', error);
  }
}

// Stop detection
async function stopDetection() {
  try {
    const response = await fetch(`${API_URL}/detection/stop`, {
      method: 'POST'
    });
    const data = await response.json();
    console.log('Detection stopped:', data);
  } catch (error) {
    console.error('Error:', error);
  }
}
```

### Flutter Example
```dart
import 'package:http/http.dart' as http;
import 'dart:convert';

const String API_URL = 'http://your-server:5000/api/v1';

Future<void> startDetection() async {
  try {
    final response = await http.post(
      Uri.parse('$API_URL/detection/start'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({
        'keywords': ['help', 'bachao'],
        'consecutive_count': 3,
        'location': 'Current Location'
      }),
    );

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      print('Detection started: ${data['message']}');
    }
  } catch (e) {
    print('Error: $e');
  }
}

Future<Map<String, dynamic>> checkStatus() async {
  try {
    final response = await http.get(
      Uri.parse('$API_URL/detection/status'),
    );

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      
      if (data['data']['alert_triggered']) {
        showAlert('🚨 DISTRESS ALERT', 'Emergency signal detected!');
        resetAlert();
      }
      
      return data['data'];
    }
  } catch (e) {
    print('Error: $e');
  }
  return {};
}

Future<void> stopDetection() async {
  try {
    final response = await http.post(
      Uri.parse('$API_URL/detection/stop'),
    );

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      print('Detection stopped: ${data['message']}');
    }
  } catch (e) {
    print('Error: $e');
  }
}
```

### Vue.js Example
```javascript
<template>
  <div>
    <button @click="startDetection">Start Detection</button>
    <button @click="stopDetection">Stop Detection</button>
    <div v-if="alertTriggered" class="alert">
      🚨 DISTRESS ALERT - Emergency signal detected!
      <button @click="resetAlert">Acknowledge</button>
    </div>
    <p>Status: {{ detectionStatus }}</p>
  </div>
</template>

<script>
export default {
  data() {
    return {
      apiUrl: 'http://localhost:5000/api/v1',
      detectionStatus: 'idle',
      alertTriggered: false,
      statusCheckInterval: null
    }
  },
  methods: {
    async startDetection() {
      try {
        const response = await fetch(`${this.apiUrl}/detection/start`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            keywords: ['help', 'bachao'],
            consecutive_count: 3
          })
        });
        const data = await response.json();
        this.detectionStatus = 'running';
        this.startStatusCheck();
      } catch (error) {
        console.error('Error:', error);
      }
    },
    
    async stopDetection() {
      try {
        const response = await fetch(`${this.apiUrl}/detection/stop`, {
          method: 'POST'
        });
        const data = await response.json();
        this.detectionStatus = 'idle';
        this.stopStatusCheck();
      } catch (error) {
        console.error('Error:', error);
      }
    },
    
    async checkStatus() {
      try {
        const response = await fetch(`${this.apiUrl}/detection/status`);
        const data = await response.json();
        this.alertTriggered = data.data.alert_triggered;
        this.detectionStatus = data.data.status;
      } catch (error) {
        console.error('Error:', error);
      }
    },
    
    async resetAlert() {
      try {
        const response = await fetch(`${this.apiUrl}/detection/reset-alert`, {
          method: 'POST'
        });
        const data = await response.json();
        this.alertTriggered = false;
      } catch (error) {
        console.error('Error:', error);
      }
    },
    
    startStatusCheck() {
      this.statusCheckInterval = setInterval(() => {
        this.checkStatus();
      }, 1000); // Check every second
    },
    
    stopStatusCheck() {
      if (this.statusCheckInterval) {
        clearInterval(this.statusCheckInterval);
      }
    }
  },
  beforeUnmount() {
    this.stopStatusCheck();
  }
}
</script>
```

---

## Error Handling

All API responses include a `success` boolean flag. Always check this before processing:

```javascript
if (response.success) {
  // Process successful response
  console.log(response.data);
} else {
  // Handle error
  console.error('Error:', response.error);
}
```

---

## Important Notes

1. **Microphone Access**: The backend requires microphone access to function
2. **API Server**: Keep the Flask server running at all times
3. **Network**: Ensure your mobile app can reach the API server (same network or exposed endpoint)
4. **CORS**: For web-based frontends, you may need to enable CORS
5. **Status Polling**: Implement regular status checks (every 1-2 seconds) to detect alerts
6. **Error Handling**: Always handle network errors gracefully

---

## Troubleshooting

### Can't reach API from mobile
- Ensure API server is running
- Check if mobile device can reach the server IP/hostname
- Use `0.0.0.0` as host to accept connections from any interface

### Microphone not working
- Check microphone permissions in system settings
- Ensure microphone is not in use by another application
- Test microphone with system audio settings

### Alert not triggering
- Check if keywords match what is being said
- Verify consecutive count is being met (e.g., "help help help")
- Check microphone energy threshold settings

---

## Next Steps

1. Update API server IP/port in mobile app configuration
2. Implement UI for starting/stopping detection
3. Add alert notifications and handlers
4. Configure emergency contacts
5. Test with real microphone input
