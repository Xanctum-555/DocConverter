@echo off
REM DocConverter Launcher
REM   docconv web          → open web app
REM   docconv [args]       → CLI mode

"%~dp0backend\.venv\Scripts\python.exe" "%~dp0backend\run.py" %*
