#!/usr/bin/env python
"""Check if aifc module is available and fix if needed"""
import sys

print("Python version:", sys.version)
print("Python executable:", sys.executable)
print()

# Check if aifc is available
try:
    import aifc
    print("✓ aifc module is available")
    print(f"  Location: {aifc.__file__}")
except ImportError as e:
    print(f"✗ aifc module is NOT available: {e}")
    print()
    print("aifc is part of Python's standard library.")
    print("If it's missing, your Python installation may be incomplete.")
    print()
    print("Checking standard library location...")
    import os
    stdlib_path = os.path.dirname(os.__file__)
    print(f"Standard library path: {stdlib_path}")
    
    # Check if aifc.py exists
    aifc_path = os.path.join(stdlib_path, "aifc.py")
    if os.path.exists(aifc_path):
        print(f"✓ aifc.py found at: {aifc_path}")
    else:
        print(f"✗ aifc.py NOT found at: {aifc_path}")

print()
print("Testing speech_recognition import...")
try:
    import speech_recognition as sr
    print("✓ speech_recognition imported successfully")
except Exception as e:
    print(f"✗ speech_recognition import failed: {e}")
    import traceback
    traceback.print_exc()

