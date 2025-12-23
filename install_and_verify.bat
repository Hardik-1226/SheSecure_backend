@echo off
echo Installing SpeechRecognition...
.venv\Scripts\python.exe -m pip install SpeechRecognition==3.10.0
echo.
echo Verifying installation...
.venv\Scripts\python.exe -c "import speech_recognition; print('SUCCESS: speech_recognition is installed'); print('Location:', speech_recognition.__file__)"
echo.
echo Done! If you see SUCCESS above, the package is installed.
pause

