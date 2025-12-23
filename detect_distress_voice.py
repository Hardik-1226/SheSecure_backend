"""
Distress Voice Detection Module

This module provides real-time voice recognition to detect distress keywords
("help" and "bachao") through microphone input. Designed for IoT and embedded
devices like Raspberry Pi.
"""

# Handle missing aifc module (part of Python standard library)
# This is a workaround for Python installations where aifc might be missing
# aifc was deprecated in Python 3.11 and removed in Python 3.13
try:
    import aifc  # type: ignore
except ImportError:
    # aifc is optional for speech_recognition, create a dummy module if missing
    import sys
    import types
    aifc_module = types.ModuleType('aifc')
    sys.modules['aifc'] = aifc_module

import speech_recognition as sr  # noqa: E402
import threading
import time
from typing import Callable, Optional, List, Dict
import platform
import json
import os

# Import sound alert functionality
# Detect platform and set appropriate sound method
if platform.system() == 'Windows':
    try:
        import winsound  # Windows built-in sound module
        SOUND_AVAILABLE = True
        SOUND_PLATFORM = 'windows'
    except ImportError:
        SOUND_AVAILABLE = False
        SOUND_PLATFORM = 'unknown'
else:
    # Unix/Linux/Mac: Use system bell
    SOUND_AVAILABLE = True
    SOUND_PLATFORM = 'unix'


def play_alert_sound(repeat_count: int = 5):
    """
    Play a loud alert sound to notify of distress detection.
    Works on Windows, Linux, and macOS.
    
    Args:
        repeat_count: Number of times to repeat the alert sound. Default: 5.
    """
    try:
        if SOUND_PLATFORM == 'windows':
            # Windows: Play loud system alert sound (higher frequency, longer duration)
            for _ in range(repeat_count):
                winsound.Beep(2000, 500)  # 2000 Hz for 500 ms (louder, higher pitch)
                time.sleep(0.05)
                winsound.Beep(1500, 500)  # Alternating frequencies for attention
                time.sleep(0.05)
        elif SOUND_PLATFORM == 'unix':
            # Unix/Linux/Mac: Use system bell multiple times
            for _ in range(repeat_count):
                for _ in range(3):
                    print('\a', end='', flush=True)  # ASCII bell character
                    time.sleep(0.05)
                time.sleep(0.2)
        else:
            # Fallback: Print alert message
            for _ in range(repeat_count):
                print("🔔🔔🔔 LOUD ALERT! 🔔🔔🔔")
                time.sleep(0.3)
    except Exception as e:
        print(f"⚠️ Could not play alert sound: {e}")


def send_alert_notifications(
    alert_contacts: Optional[Dict[str, List[str]]] = None,
    location: Optional[str] = None,
    detected_phrase: Optional[str] = None
) -> tuple:
    """
    Send alert notifications to police station and family members.
    Also saves alert to alert_events.json for API access.
    
    Args:
        alert_contacts: Dictionary with 'police' and 'family' keys containing lists of contact info.
                       Format: {'police': ['phone1', 'phone2'], 'family': ['email1', 'phone1']}
        location: Optional location information to include in alerts.
        detected_phrase: The phrase that triggered the alert.
    
    Returns:
        Tuple of (alerts_sent_list, alerts_failed_list)
    
    Note:
        This function provides a framework. You need to implement actual sending logic
        using SMS APIs (Twilio, AWS SNS), email (SMTP), or other notification services.
    """
    
    alerts_sent = []
    alerts_failed = []
    
    if alert_contacts is None:
        alert_contacts = {}
    
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    timestamp_ms = int(time.time() * 1000)  # Unix timestamp in milliseconds
    alert_message = f"🚨 DISTRESS ALERT 🚨\n"
    alert_message += f"Time: {timestamp}\n"
    alert_message += f"Status: Emergency distress signal detected\n"
    if location:
        alert_message += f"Location: {location}\n"
    alert_message += f"Action Required: Immediate assistance needed!"
    
    print("\n" + "=" * 60)
    print("SENDING ALERT NOTIFICATIONS...")
    print("=" * 60)
    
    # Try to import alert_sender for actual sending
    try:
        from alert_sender import send_alert_to_contact
        use_alert_sender = True
    except ImportError:
        use_alert_sender = False
        print("   ℹ️ alert_sender.py not found. Install dependencies and configure API credentials.")
        print("   For now, alerts will be logged only.\n")
    
    # Send to police station
    police_contacts = alert_contacts.get('police', [])
    if police_contacts:
        print(f"\n📞 Sending alert to {len(police_contacts)} police contact(s)...")
        for contact in police_contacts:
            try:
                if use_alert_sender:
                    result = send_alert_to_contact(contact, alert_message, method="auto")
                    if result:
                        alerts_sent.append(f"police:{contact}")
                    else:
                        alerts_failed.append(f"police:{contact}")
                else:
                    print(f"   📞 Would send to police: {contact}")
                    print(f"      Message: {alert_message[:50]}...")
                    alerts_sent.append(f"police:{contact} (logged)")
            except Exception as e:
                print(f"   ✗ Failed to send to {contact}: {e}")
                alerts_failed.append(f"police:{contact} ({str(e)})")
    else:
        print("   ⚠️ No police contacts configured")
    
    # Send to family members
    family_contacts = alert_contacts.get('family', [])
    if family_contacts:
        print(f"\n👨‍👩‍👧‍👦 Sending alert to {len(family_contacts)} family member(s)...")
        for contact in family_contacts:
            try:
                if use_alert_sender:
                    result = send_alert_to_contact(contact, alert_message, method="auto")
                    if result:
                        alerts_sent.append(f"family:{contact}")
                    else:
                        alerts_failed.append(f"family:{contact}")
                else:
                    print(f"   📧 Would send to family: {contact}")
                    print(f"      Message: {alert_message[:50]}...")
                    alerts_sent.append(f"family:{contact} (logged)")
            except Exception as e:
                print(f"   ✗ Failed to send to {contact}: {e}")
                alerts_failed.append(f"family:{contact} ({str(e)})")
    else:
        print("   ⚠️ No family contacts configured")
    
    print("=" * 60 + "\n")
    
    # Save alert event to JSON file for API access
    try:
        # Read existing events
        try:
            with open('alert_events.json', 'r') as f:
                events = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            events = []
        
        # Generate unique alert ID
        alert_id = f"alert_{len(events) + 1:03d}"
        
        # Create new alert event
        alert_event = {
            "id": alert_id,
            "type": "distress_voice",
            "level": "high",
            "timestamp": timestamp_ms,
            "coords": None,
            "detected_phrase": detected_phrase,
            "location": location,
            "alerts_sent": alerts_sent,
            "alerts_failed": alerts_failed
        }
        
        # Append and save
        events.append(alert_event)
        with open('alert_events.json', 'w') as f:
            json.dump(events, f, indent=2)
        
        print(f"✓ Alert event saved to alert_events.json (ID: {alert_id})")
        print(f"  Mobile app will receive this alert via API\n")
        
    except Exception as e:
        print(f"⚠️ Could not save alert event: {e}")
    
    return alerts_sent, alerts_failed


def detect_distress_voice(
    callback: Optional[Callable[[], None]] = None,
    keywords: Optional[List[str]] = None,
    energy_threshold: int = 4000,
    pause_threshold: float = 0.8,
    phrase_threshold: float = 0.3,
    non_speaking_duration: float = 0.5,
    adjust_for_ambient_noise: bool = True,
    ambient_noise_duration: float = 1.0,
    language: str = "en",
    consecutive_count: int = 3,
    reset_timeout: float = 5.0,
    play_sound_alert: bool = True,
    alert_contacts: Optional[Dict[str, List[str]]] = None,
    location: Optional[str] = None,
    sound_repeat_count: int = 5
) -> None:
    """
    Continuously listens through the microphone and detects distress keywords
    in real-time. Triggers alert immediately when a keyword is detected 3 times
    consecutively within a single phrase (e.g., "help help help" said in one go).
    
    The phrase must be spoken within the reset_timeout period (default 5 seconds).
    Each phrase is evaluated independently - no counter persists across phrases.
    
    Args:
        callback: Optional callback function to execute when distress keyword
                  is detected 3 times consecutively in one phrase. Should be a function that takes no arguments.
        keywords: List of distress keywords to detect. Defaults to ["help", "bachao"].
        energy_threshold: Minimum energy level for speech detection (0-4000).
                         Lower values = more sensitive. Default: 4000.
        pause_threshold: Seconds of non-speaking audio before a phrase is
                         considered complete. Default: 0.8.
        phrase_threshold: Minimum seconds of speaking audio before we consider
                          the speaking audio a phrase. Default: 0.3.
        non_speaking_duration: Seconds of non-speaking audio to keep on both
                               sides of the recording. Default: 0.5.
        adjust_for_ambient_noise: Whether to adjust microphone sensitivity for
                                  ambient noise. Default: True.
        ambient_noise_duration: Seconds to sample ambient noise for adjustment.
                                Default: 1.0.
        language: Language code for speech recognition. Default: "en".
        consecutive_count: Number of consecutive keyword occurrences required
                          in one phrase to trigger alert. Default: 3.
        reset_timeout: Maximum time (seconds) allowed for a phrase to be spoken.
                      Also used as phrase_time_limit. Default: 5.0.
        play_sound_alert: Whether to play a sound alert when distress is detected.
                         Default: True.
        alert_contacts: Dictionary with 'police' and 'family' keys containing contact info.
                       Format: {'police': ['+1234567890'], 'family': ['email@example.com', '+0987654321']}
                       Default: None (no alerts sent).
        location: Optional location information to include in alert messages.
                 Default: None.
        sound_repeat_count: Number of times to repeat the alert sound. Default: 5.
    
    Returns:
        None (runs continuously until interrupted)
    
    Raises:
        OSError: If microphone is not found or not accessible.
        sr.UnknownValueError: If speech is unintelligible (handled internally).
        sr.RequestError: If speech recognition service is unavailable.
    
    Example:
        Say "help help help" in one phrase → Alert triggered immediately
        Say "help" → No alert (only 1 occurrence)
        Say "help help" → No alert (only 2 occurrences)
    """
    
    # Default distress keywords
    if keywords is None:
        keywords = ["help", "bachao"]
    
    # Convert keywords to lowercase for case-insensitive matching
    keywords_lower = [kw.lower() for kw in keywords]
    
    # Initialize the recognizer
    recognizer = sr.Recognizer()
    
    # Configure recognizer parameters for better accuracy
    recognizer.energy_threshold = energy_threshold
    recognizer.pause_threshold = pause_threshold
    recognizer.phrase_threshold = phrase_threshold
    recognizer.non_speaking_duration = non_speaking_duration
    
    # Use dynamic energy threshold adjustment for better noise handling
    recognizer.dynamic_energy_threshold = True
    
    print("🎤 Initializing microphone...")
    
    try:
        # Get the default microphone
        microphone = sr.Microphone()
        
        # Adjust for ambient noise if requested
        if adjust_for_ambient_noise:
            print(f"🔧 Adjusting for ambient noise (sampling {ambient_noise_duration}s)...")
            with microphone as source:
                try:
                    recognizer.adjust_for_ambient_noise(source, duration=ambient_noise_duration)
                    print(f"✅ Ambient noise adjustment complete. Energy threshold: {recognizer.energy_threshold}")
                except Exception as e:
                    print(f"⚠️ Warning: Could not adjust for ambient noise: {e}")
                    print("   Continuing with default settings...")
        
        print("👂 Listening for distress keywords...")
        print(f"   Keywords: {', '.join(keywords)}")
        print(f"   Required: {consecutive_count} times consecutively in one phrase")
        print(f"   Phrase time limit: {reset_timeout}s")
        print("   Example: 'help help help' or 'bachao bachao bachao'")
        print("   Press Ctrl+C to stop.\n")
        
        # Continuous listening loop
        while True:
            try:
                # Listen for audio input
                with microphone as source:
                    # Record audio with timeout and phrase time limit
                    # phrase_time_limit: Maximum seconds to wait for a phrase
                    audio = recognizer.listen(
                        source,
                        timeout=None,  # Wait indefinitely for speech
                        phrase_time_limit=reset_timeout  # Maximum time for phrase (default 5 seconds)
                    )
                
                # Recognize speech using Google Speech Recognition (free, no API key needed)
                try:
                    # For "bachao" (Hindi/Urdu), we might need to use a different language
                    # Try English first, then fallback to other languages if needed
                    text = recognizer.recognize_google(audio, language=language)
                    text_lower = text.lower()
                    
                    print(f"📝 Heard: {text}")
                    
                    # Check if any distress keyword appears multiple times consecutively in the phrase
                    detected_keyword = None
                    keyword_count = 0
                    
                    for keyword in keywords_lower:
                        # Count how many times the keyword appears consecutively in the phrase
                        # Split by whitespace and check for consecutive occurrences
                        words = text_lower.split()
                        count = 0
                        max_consecutive = 0
                        
                        for word in words:
                            # Check if word contains the keyword (handles partial matches)
                            if keyword in word:
                                count += 1
                                max_consecutive = max(max_consecutive, count)
                            else:
                                # Reset count if keyword sequence is broken
                                if count > 0:
                                    max_consecutive = max(max_consecutive, count)
                                count = 0
                        
                        # Also check final count
                        max_consecutive = max(max_consecutive, count)
                        
                        # Check for consecutive pattern like "help help help"
                        # Also check for pattern in the full text (handles cases without spaces)
                        consecutive_pattern = f"{keyword} {keyword} {keyword}"
                        if consecutive_pattern in text_lower or max_consecutive >= consecutive_count:
                            detected_keyword = keyword
                            keyword_count = max_consecutive
                            break
                    
                    if detected_keyword and keyword_count >= consecutive_count:
                        # Keyword detected 3+ times consecutively in one phrase
                        print(f"\n🚨🚨🚨 DISTRESS ALERT TRIGGERED! 🚨🚨🚨")
                        print(f"   Detected '{detected_keyword}' {keyword_count} times consecutively in one phrase!")
                        print(f"   Full phrase: '{text}'\n")
                        
                        # Play loud sound alert
                        if play_sound_alert:
                            print("🔊 Playing loud alert sound...")
                            play_alert_sound(repeat_count=sound_repeat_count)
                        
                        # Send alert notifications to police and family
                        alerts_sent = []
                        alerts_failed = []
                        if alert_contacts:
                            alerts_sent, alerts_failed = send_alert_notifications(
                                alert_contacts=alert_contacts, 
                                location=location,
                                detected_phrase=text
                            )
                        
                        # Trigger callback function if provided with alert results
                        if callback is not None:
                            try:
                                # Pass alert results to callback if it accepts them
                                import inspect
                                sig = inspect.signature(callback)
                                if 'alerts_sent' in sig.parameters or 'alerts_failed' in sig.parameters:
                                    callback(alerts_sent=alerts_sent, alerts_failed=alerts_failed)
                                else:
                                    callback()
                            except Exception as e:
                                print(f"❌ Error executing callback: {e}")
                    elif detected_keyword:
                        # Keyword detected but not enough times
                        print(f"⚠️ Keyword '{detected_keyword}' detected but only {keyword_count} time(s)")
                        print(f"   Need {consecutive_count} consecutive occurrences in one phrase")
                        print(f"   Example: '{detected_keyword} {detected_keyword} {detected_keyword}'\n")
                    else:
                        # No keyword detected
                        pass
                    
                except sr.UnknownValueError:
                    # Speech was unintelligible - this is normal, just continue listening
                    pass
                    
                except sr.RequestError as e:
                    # API was unavailable or unresponsive
                    print(f"⚠️ Speech recognition service error: {e}")
                    print("   Retrying in 2 seconds...")
                    time.sleep(2)
                    
            except KeyboardInterrupt:
                # User pressed Ctrl+C
                print("\n\n🛑 Stopping distress voice detection...")
                break
                
            except sr.WaitTimeoutError:
                # No speech detected within timeout - continue listening
                continue
                
            except Exception as e:
                # Handle any other unexpected errors
                print(f"❌ Unexpected error: {e}")
                print("   Retrying in 2 seconds...")
                time.sleep(2)
                
    except OSError as e:
        # Microphone not found or not accessible
        print(f"❌ Microphone error: {e}")
        print("   Please check that your microphone is connected and accessible.")
        raise
        
    except Exception as e:
        # Any other initialization error
        print(f"❌ Initialization error: {e}")
        raise


def detect_distress_voice_background(
    callback: Optional[Callable[[], None]] = None,
    keywords: Optional[List[str]] = None,
    **kwargs
) -> threading.Thread:
    """
    Run detect_distress_voice() in a background thread.
    
    This allows the function to run continuously without blocking the main program.
    
    Args:
        callback: Optional callback function to execute when distress keyword is detected.
        keywords: List of distress keywords to detect.
        **kwargs: Additional arguments to pass to detect_distress_voice().
    
    Returns:
        Thread object running the detection function.
    
    Example:
        >>> def send_alert():
        ...     print("Sending alert...")
        >>> thread = detect_distress_voice_background(callback=send_alert)
        >>> # Do other work here...
        >>> thread.join()  # Wait for thread to finish
    """
    def run_detection():
        detect_distress_voice(callback=callback, keywords=keywords, **kwargs)
    
    thread = threading.Thread(target=run_detection, daemon=True)
    thread.start()
    return thread


# Example callback function
def send_alert():
    """
    Example callback function that can be customized for sending alerts,
    notifications, or location data.
    """
    print("🚨 ALERT: Distress detected! Taking action...")
    # Add your custom alert logic here:
    # - Send SMS/email notification
    # - Send location data
    # - Trigger emergency response
    # - etc.


def load_alert_contacts(config_file: str = "alert_contacts.json") -> Optional[Dict[str, List[str]]]:
    """
    Load alert contacts from a JSON configuration file.
    
    Args:
        config_file: Path to JSON file containing contact information.
    
    Returns:
        Dictionary with 'police' and 'family' keys, or None if file doesn't exist.
    
    Example JSON format:
        {
            "police": ["+1234567890", "+0987654321"],
            "family": ["family@example.com", "+1111111111"]
        }
    """
    if os.path.exists(config_file):
        try:
            with open(config_file, 'r') as f:
                contacts = json.load(f)
                return contacts
        except Exception as e:
            print(f"⚠️ Error loading contacts from {config_file}: {e}")
            return None
    return None


def create_sample_contacts_file(config_file: str = "alert_contacts.json"):
    """
    Create a sample alert contacts configuration file.
    
    Args:
        config_file: Path to JSON file to create.
    """
    sample_contacts = {
        "police": [
            "+1234567890",  # Replace with actual police emergency number
            "+0987654321"   # Replace with local police station number
        ],
        "family": [
            "family1@example.com",  # Replace with family member email
            "+1111111111",          # Replace with family member phone
            "family2@example.com"    # Add more contacts as needed
        ]
    }
    
    try:
        with open(config_file, 'w') as f:
            json.dump(sample_contacts, f, indent=4)
        print(f"✓ Created sample contacts file: {config_file}")
        print("  Please edit this file with your actual contact information.")
    except Exception as e:
        print(f"✗ Error creating contacts file: {e}")


# Example usage
if __name__ == "__main__":
    print("=" * 60)
    print("Distress Voice Detection System")
    print("=" * 60)
    print()
    
    # Example 1: Run in foreground (blocks until Ctrl+C)
    # detect_distress_voice(callback=send_alert)
    
    # Load alert contacts from file (if exists)
    alert_contacts = load_alert_contacts()
    if alert_contacts is None:
        print("⚠️ No alert contacts file found. Creating sample file...")
        create_sample_contacts_file()
        print("  Please edit 'alert_contacts.json' with your actual contacts.\n")
    else:
        print("✓ Loaded alert contacts from configuration file\n")
    
    # Example 2: Run in background thread
    print("Starting background detection thread...")
    print("Say 'help help help' or 'bachao bachao bachao' to trigger alert!\n")
    thread = detect_distress_voice_background(
        callback=send_alert,
        keywords=["help", "bachao"],
        consecutive_count=3,  # Require 3 consecutive detections
        reset_timeout=5.0,  # Phrase time limit: 5 seconds
        play_sound_alert=True,  # Play loud sound alert when triggered
        sound_repeat_count=5,  # Repeat sound 5 times for louder alert
        alert_contacts=alert_contacts,  # Send alerts to police and family
        location="Current Location",  # Replace with actual GPS location if available
        adjust_for_ambient_noise=True,
        ambient_noise_duration=1.0
    )
    
    # Keep main thread alive
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\nShutting down...")

