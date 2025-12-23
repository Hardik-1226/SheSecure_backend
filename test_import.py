#!/usr/bin/env python
"""Test script to verify dependencies are installed"""
import sys

try:
    import speech_recognition as sr
    print("✓ SpeechRecognition imported successfully")
    print(f"  Version: {sr.__version__ if hasattr(sr, '__version__') else 'unknown'}")
except ImportError as e:
    print(f"✗ Failed to import SpeechRecognition: {e}")
    sys.exit(1)

try:
    import pyaudio
    print("✓ PyAudio imported successfully")
    print(f"  Version: {pyaudio.__version__ if hasattr(pyaudio, '__version__') else 'unknown'}")
except ImportError as e:
    print(f"✗ Failed to import PyAudio: {e}")
    sys.exit(1)

print("\n✓ All dependencies are installed correctly!")
print("You can now run detect_distress_voice.py")

