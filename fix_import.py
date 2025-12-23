import subprocess
import sys
import os

print("=" * 60)
print("Installing SpeechRecognition package...")
print("=" * 60)

# Install SpeechRecognition
result = subprocess.run(
    [sys.executable, "-m", "pip", "install", "SpeechRecognition==3.10.0"],
    capture_output=True,
    text=True
)

print(result.stdout)
if result.stderr:
    print("STDERR:", result.stderr)

if result.returncode == 0:
    print("\n✓ Installation successful!")
    
    # Test import
    print("\nTesting import...")
    try:
        import speech_recognition as sr
        print(f"✓ Import successful!")
        print(f"  Module location: {sr.__file__}")
    except ImportError as e:
        print(f"✗ Import failed: {e}")
        sys.exit(1)
else:
    print("\n✗ Installation failed!")
    sys.exit(1)

print("\n" + "=" * 60)
print("All done! The import error should be fixed.")
print("=" * 60)

