# PowerShell script to install dependencies
Write-Host "Instivating dependencies for Distress Voice Detection..." -ForegroundColor Cyan
Write-Host ""

# Activate virtual environment and install packages
& .venv\Scripts\python.exe -m pip install --upgrade pip
& .venv\Scripts\python.exe -m pip install SpeechRecognition==3.10.0 pyaudio

Write-Host ""
Write-Host "Testing imports..." -ForegroundColor Yellow
& .venv\Scripts\python.exe -c "import speech_recognition; import pyaudio; print('SUCCESS: All dependencies installed correctly!')"

Write-Host ""
Write-Host "Installation complete!" -ForegroundColor Green

