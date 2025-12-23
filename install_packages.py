#!/usr/bin/env python
"""Install required packages for distress voice detection"""
import subprocess
import sys

def install_package(package):
    """Install a package using pip"""
    print(f"Installing {package}...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package], 
                            stdout=sys.stdout, stderr=sys.stderr)
        print(f"✓ Successfully installed {package}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed to install {package}: {e}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("Installing dependencies for Distress Voice Detection")
    print("=" * 60)
    print()
    
    packages = ["SpeechRecognition==3.10.0", "pyaudio"]
    
    success = True
    for package in packages:
        if not install_package(package):
            success = False
    
    print()
    if success:
        print("=" * 60)
        print("Testing imports...")
        print("=" * 60)
        try:
            import speech_recognition as sr
            print("✓ speech_recognition imported successfully")
        except ImportError as e:
            print(f"✗ Failed to import speech_recognition: {e}")
            success = False
        
        try:
            import pyaudio
            print("✓ pyaudio imported successfully")
        except ImportError as e:
            print(f"✗ Failed to import pyaudio: {e}")
            success = False
        
        if success:
            print()
            print("=" * 60)
            print("✓ All dependencies installed successfully!")
            print("=" * 60)
        else:
            print()
            print("=" * 60)
            print("✗ Some dependencies failed to install")
            print("=" * 60)
            sys.exit(1)
    else:
        print()
        print("=" * 60)
        print("✗ Installation failed")
        print("=" * 60)
        sys.exit(1)

