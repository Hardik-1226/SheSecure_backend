"""
Distress Voice Detection API
Provides REST API endpoints for mobile frontend integration
Returns JSON responses for all operations
"""

from flask import Flask, jsonify, request
from detect_distress_voice import (
    detect_distress_voice_background,
    load_alert_contacts,
    create_sample_contacts_file
)
import json
import threading
from datetime import datetime
from typing import Dict, Any, Optional

app = Flask(__name__)

# Global state for detection
detection_state = {
    "status": "idle",  # idle, running, paused, distress_detected
    "thread": None,
    "alert_triggered": False,
    "last_detected_phrase": None,
    "detection_timestamp": None,
    "keyword_detected": None,
    "keyword_count": 0,
    "error": None,
    "alerts_sent": [],  # Track all alerts sent
    "alerts_failed": [],  # Track failed alert attempts
    "alert_events": [],  # Track all alert events
    "metrics": {
        "total_phrases": 0,
        "distress_alerts": 0,
        "alerts_sent_count": 0,
        "alerts_failed_count": 0,
        "start_time": None
    }
}

# Alert event counter
alert_event_counter = 0


def detection_callback(alerts_sent=None, alerts_failed=None):
    """Callback when distress is detected - updates state for API response"""
    global detection_state, alert_event_counter
    detection_state["alert_triggered"] = True
    detection_state["status"] = "distress_detected"
    detection_state["detection_timestamp"] = datetime.now().isoformat()
    detection_state["metrics"]["distress_alerts"] += 1
    
    # Create alert event
    alert_event_counter += 1
    alert_event = {
        "id": f"alert_{alert_event_counter:03d}",
        "type": "distress_voice",
        "level": "high",
        "timestamp": int(datetime.now().timestamp() * 1000),
        "coords": None,
        "alerts_sent": alerts_sent or [],
        "alerts_failed": alerts_failed or []
    }
    detection_state["alert_events"].append(alert_event)
    
    # Save to file
    try:
        with open('alert_events.json', 'r+') as f:
            events = json.load(f)
            events.append(alert_event)
            f.seek(0)
            json.dump(events, f, indent=2)
            f.truncate()
    except:
        with open('alert_events.json', 'w') as f:
            json.dump([alert_event], f, indent=2)
    
    # Track alert sending results
    if alerts_sent:
        detection_state["alerts_sent"].extend(alerts_sent)
        detection_state["metrics"]["alerts_sent_count"] += len(alerts_sent)
    if alerts_failed:
        detection_state["alerts_failed"].extend(alerts_failed)
        detection_state["metrics"]["alerts_failed_count"] += len(alerts_failed)
    
    print(f"📱 API: Distress alert callback triggered at {detection_state['detection_timestamp']}")
    print(f"   Event ID: {alert_event['id']}")
    if alerts_sent:
        print(f"   ✓ Alerts sent: {alerts_sent}")
    if alerts_failed:
        print(f"   ✗ Alerts failed: {alerts_failed}")


@app.route('/api/v1/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "ok",
        "service": "Distress Voice Detection API",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat()
    }), 200


@app.route('/api/v1/detection/status', methods=['GET'])
def get_detection_status():
    """Get current detection status"""
    return jsonify({
        "success": True,
        "data": {
            "status": detection_state["status"],
            "is_running": detection_state["thread"] is not None and detection_state["thread"].is_alive(),
            "alert_triggered": detection_state["alert_triggered"],
            "last_detected_phrase": detection_state["last_detected_phrase"],
            "keyword_detected": detection_state["keyword_detected"],
            "keyword_count": detection_state["keyword_count"],
            "detection_timestamp": detection_state["detection_timestamp"],
            "alerts_sent": detection_state["alerts_sent"],
            "alerts_failed": detection_state["alerts_failed"],
            "alert_events": detection_state["alert_events"][-10:],  # Last 10 events
            "metrics": detection_state["metrics"],
            "error": detection_state["error"]
        },
        "timestamp": datetime.now().isoformat()
    }), 200


@app.route('/api/v1/detection/start', methods=['POST'])
def start_detection():
    """Start distress voice detection"""
    global detection_state
    
    try:
        if detection_state["thread"] is not None and detection_state["thread"].is_alive():
            return jsonify({
                "success": False,
                "error": "Detection already running",
                "status": detection_state["status"],
                "timestamp": datetime.now().isoformat()
            }), 400
        
        # Load alert contacts
        alert_contacts = load_alert_contacts()
        
        # Get request parameters
        data = request.get_json() or {}
        keywords = data.get("keywords", ["help", "bachao"])
        consecutive_count = data.get("consecutive_count", 3)
        reset_timeout = data.get("reset_timeout", 5.0)
        energy_threshold = data.get("energy_threshold", 4000)
        play_sound_alert = data.get("play_sound_alert", True)
        sound_repeat_count = data.get("sound_repeat_count", 5)
        location = data.get("location", None)
        language = data.get("language", "en")
        
        # Reset alert flag and metrics
        detection_state["alert_triggered"] = False
        detection_state["status"] = "running"
        detection_state["error"] = None
        detection_state["metrics"]["start_time"] = datetime.now().isoformat()
        detection_state["metrics"]["total_phrases"] = 0
        
        # Start detection in background thread
        detection_state["thread"] = detect_distress_voice_background(
            callback=detection_callback,
            keywords=keywords,
            consecutive_count=consecutive_count,
            reset_timeout=reset_timeout,
            energy_threshold=energy_threshold,
            play_sound_alert=play_sound_alert,
            sound_repeat_count=sound_repeat_count,
            alert_contacts=alert_contacts,
            location=location,
            language=language,
            adjust_for_ambient_noise=True,
            return_alert_results=True  # Get alert sending results
        )
        
        return jsonify({
            "success": True,
            "message": "Detection started successfully",
            "status": "running",
            "configuration": {
                "keywords": keywords,
                "consecutive_count": consecutive_count,
                "reset_timeout": reset_timeout,
                "energy_threshold": energy_threshold,
                "play_sound_alert": play_sound_alert,
                "language": language,
                "location": location
            },
            "timestamp": datetime.now().isoformat()
        }), 200
        
    except Exception as e:
        detection_state["status"] = "error"
        detection_state["error"] = str(e)
        return jsonify({
            "success": False,
            "error": str(e),
            "status": "error",
            "timestamp": datetime.now().isoformat()
        }), 500


@app.route('/api/v1/detection/stop', methods=['POST'])
def stop_detection():
    """Stop distress voice detection"""
    global detection_state
    
    try:
        if detection_state["thread"] is None or not detection_state["thread"].is_alive():
            return jsonify({
                "success": False,
                "error": "Detection is not running",
                "status": detection_state["status"],
                "timestamp": datetime.now().isoformat()
            }), 400
        
        detection_state["status"] = "stopped"
        detection_state["thread"] = None
        
        return jsonify({
            "success": True,
            "message": "Detection stopped successfully",
            "status": "idle",
            "timestamp": datetime.now().isoformat()
        }), 200
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e),
            "status": "error",
            "timestamp": datetime.now().isoformat()
        }), 500


@app.route('/api/v1/detection/reset-alert', methods=['POST'])
def reset_alert():
    """Reset the alert flag after frontend acknowledges it"""
    global detection_state
    
    detection_state["alert_triggered"] = False
    detection_state["status"] = "running" if (detection_state["thread"] and detection_state["thread"].is_alive()) else "idle"
    
    return jsonify({
        "success": True,
        "message": "Alert flag reset",
        "status": detection_state["status"],
        "timestamp": datetime.now().isoformat()
    }), 200


@app.route('/api/v1/detection/metrics', methods=['GET'])
def get_metrics():
    """Get detection metrics and statistics"""
    return jsonify({
        "success": True,
        "data": detection_state["metrics"],
        "timestamp": datetime.now().isoformat()
    }), 200


@app.route('/api/v1/contacts/load', methods=['GET'])
def load_contacts():
    """Load alert contacts configuration"""
    try:
        contacts = load_alert_contacts()
        if contacts is None:
            return jsonify({
                "success": False,
                "error": "No contacts file found",
                "contacts": None,
                "timestamp": datetime.now().isoformat()
            }), 404
        
        return jsonify({
            "success": True,
            "contacts": contacts,
            "timestamp": datetime.now().isoformat()
        }), 200
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }), 500


@app.route('/api/v1/contacts/create-sample', methods=['POST'])
def create_sample():
    """Create sample contacts file"""
    try:
        create_sample_contacts_file()
        return jsonify({
            "success": True,
            "message": "Sample contacts file created",
            "file": "alert_contacts.json",
            "timestamp": datetime.now().isoformat()
        }), 201
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }), 500


@app.route('/api/v1/contacts/save', methods=['POST'])
def save_contacts():
    """Save alert contacts configuration"""
    try:
        data = request.get_json()
        
        if not data or "police" not in data or "family" not in data:
            return jsonify({
                "success": False,
                "error": "Invalid contact format. Required: {'police': [...], 'family': [...]}",
                "timestamp": datetime.now().isoformat()
            }), 400
        
        with open("alert_contacts.json", "w") as f:
            json.dump(data, f, indent=4)
        
        return jsonify({
            "success": True,
            "message": "Contacts saved successfully",
            "contacts": data,
            "timestamp": datetime.now().isoformat()
        }), 200
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }), 500


@app.route('/api/v1/config', methods=['GET'])
def get_config():
    """Get API configuration and defaults"""
    return jsonify({
        "success": True,
        "config": {
            "default_keywords": ["help", "bachao"],
            "default_consecutive_count": 3,
            "default_reset_timeout": 5.0,
            "default_energy_threshold": 4000,
            "default_language": "en",
            "supported_languages": ["en", "hi", "ur"],
            "default_play_sound_alert": True,
            "default_sound_repeat_count": 5
        },
        "timestamp": datetime.now().isoformat()
    }), 200


@app.route('/api/v1/alerts/test', methods=['POST'])
def test_alerts():
    """Test alert sending without requiring voice detection"""
    try:
        data = request.get_json() or {}
        alert_contacts = data.get("contacts") or load_alert_contacts()
        location = data.get("location", "Test Location")
        
        if not alert_contacts:
            return jsonify({
                "success": False,
                "error": "No alert contacts configured",
                "message": "Please configure alert_contacts.json with police and family numbers/emails",
                "timestamp": datetime.now().isoformat()
            }), 400
        
        # Import and send alerts
        from detect_distress_voice import send_alert_notifications
        alerts_sent, alerts_failed = send_alert_notifications(
            alert_contacts=alert_contacts,
            location=location
        )
        
        # Update global state
        detection_state["alerts_sent"].extend(alerts_sent)
        detection_state["alerts_failed"].extend(alerts_failed)
        detection_state["metrics"]["alerts_sent_count"] += len(alerts_sent)
        detection_state["metrics"]["alerts_failed_count"] += len(alerts_failed)
        
        return jsonify({
            "success": True,
            "message": "Test alert sent",
            "alerts_sent": alerts_sent,
            "alerts_failed": alerts_failed,
            "total_sent": len(alerts_sent),
            "total_failed": len(alerts_failed),
            "timestamp": datetime.now().isoformat()
        }), 200
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }), 500


@app.route('/api/v1/alerts', methods=['GET'])
def get_alerts():
    """Get recent alerts - mobile app compatible endpoint"""
    try:
        limit = request.args.get('limit', type=int, default=10)
        
        # Read from file
        try:
            with open('alert_events.json', 'r') as f:
                events = json.load(f)
        except:
            events = []
        
        # Return most recent alerts (reverse order)
        recent_events = list(reversed(events[-limit:]))
        
        return jsonify(recent_events), 200
        
    except Exception as e:
        return jsonify([]), 200  # Return empty array on error for mobile compatibility


@app.route('/api/v1/alerts/history', methods=['GET'])
def get_alert_history():
    """Get alert event history with full metadata"""
    try:
        limit = request.args.get('limit', type=int, default=100)
        offset = request.args.get('offset', type=int, default=0)
        
        # Read from file
        try:
            with open('alert_events.json', 'r') as f:
                events = json.load(f)
        except:
            events = []
        
        # Apply pagination
        total = len(events)
        paginated_events = events[offset:offset+limit]
        
        return jsonify({
            "success": True,
            "data": {
                "events": paginated_events,
                "total": total,
                "limit": limit,
                "offset": offset
            },
            "timestamp": datetime.now().isoformat()
        }), 200
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }), 500


@app.route('/api/v1/alerts/clear', methods=['POST'])
def clear_alert_history():
    """Clear alert event history"""
    try:
        with open('alert_events.json', 'w') as f:
            json.dump([], f)
        
        detection_state["alert_events"] = []
        
        return jsonify({
            "success": True,
            "message": "Alert history cleared",
            "timestamp": datetime.now().isoformat()
        }), 200
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }), 500


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        "success": False,
        "error": "Endpoint not found",
        "timestamp": datetime.now().isoformat()
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({
        "success": False,
        "error": "Internal server error",
        "timestamp": datetime.now().isoformat()
    }), 500


if __name__ == "__main__":
    print("=" * 70)
    print("Distress Voice Detection API")
    print("=" * 70)
    print("\nStarting Flask API server...")
    print("\nAvailable Endpoints:")
    print("  GET  /api/v1/health                    - Health check")
    print("  GET  /api/v1/detection/status          - Get detection status")
    print("  POST /api/v1/detection/start           - Start detection")
    print("  POST /api/v1/detection/stop            - Stop detection")
    print("  POST /api/v1/detection/reset-alert     - Reset alert flag")
    print("  GET  /api/v1/detection/metrics         - Get metrics")
    print("  GET  /api/v1/contacts/load             - Load contacts")
    print("  POST /api/v1/contacts/save             - Save contacts")
    print("  POST /api/v1/contacts/create-sample    - Create sample file")
    print("  GET  /api/v1/config                    - Get configuration")
    print("  GET  /api/v1/alerts?limit=10           - Get recent alerts (mobile)")
    print("  POST /api/v1/alerts/test               - Test alert sending")
    print("  GET  /api/v1/alerts/history            - Get alert event history")
    print("  POST /api/v1/alerts/clear              - Clear alert history")
    print("\n" + "=" * 70)
    print("Server running at http://localhost:5000")
    print("=" * 70 + "\n")
    
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False,
        threaded=True
    )
