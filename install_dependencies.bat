@echo off
echo Installing dependencies for Distress Voice Detection...
echo.

REM Activate virtual environment and install packages
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install SpeechRecognition==3.10.0 pyaudio

echo.
echo Installation complete!
echo.
echo Testing imports...
python -c "import speech_recognition; import pyaudio; print('SUCCESS: All dependencies installed correctly!')"

pause

