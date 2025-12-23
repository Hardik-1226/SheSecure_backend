#!/usr/bin/env python
"""Verify that required packages are installed"""
import sys

print("Python executable:", sys.executable)
print("Python version:", sys.version)
print()

# Check speech_recognition
try:
    import speech_recognition as sr
    print("✓ speech_recognition: INSTALLED")
    print(f"  Location: {sr.__file__}")
    print(f"  Version: {getattr(sr, '__version__', 'unknown')}")
except ImportError as e:
    print("✗ speech_recognition: NOT INSTALLED")
    print(f"  Error: {e}")
    print()
    print("Installing speech_recognition...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "SpeechRecognition==3.10.0"])
    print("Installation complete. Please run this script again to verify.")

print()

# Check pyaudio
try:
    import pyaudio
    print("✓ pyaudio: INSTALLED")
    print(f"  Location: {pyaudio.__file__}")
    print(f"  Version: {getattr(pyaudio, '__version__', 'unknown')}")
except ImportError as e:
    print("✗ pyaudio: NOT INSTALLED")
    print(f"  Error: {e}")
    print()
    print("Installing pyaudio...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pyaudio"])
    print("Installation complete. Please run this script again to verify.")

print()
print("=" * 60)
print("Verification complete!")
print("=" * 60)

