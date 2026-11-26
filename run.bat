@echo off
title Python Text-to-Speech
cd /d "%~dp0"
if exist "venv\Scripts\python.exe" (
    venv\Scripts\python.exe main.py %*
) else (
    python main.py %*
)
pause
