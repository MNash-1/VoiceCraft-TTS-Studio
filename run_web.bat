@echo off
title VoiceCraft TTS Web Studio
cd /d "%~dp0"

echo Starting VoiceCraft TTS Web Server...
start "" "http://127.0.0.1:8000"

if exist "venv\Scripts\python.exe" (
    venv\Scripts\python.exe server.py
) else (
    python server.py
)
pause
