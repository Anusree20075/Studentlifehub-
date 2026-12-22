@echo off
cd /d "%~dp0"
if not exist .venv py -3 -m venv .venv || python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt || goto :fail
start "" http://127.0.0.1:5000
.venv\Scripts\python app.py
:fail
pause
