@echo off
echo ============================================
echo   Starting PortionBridge (Django + Daphne)
echo ============================================
echo.
set PYTHON_EXE=C:\Users\EMON\AppData\Local\Programs\Python\Python315\python.exe
if not exist "%PYTHON_EXE%" (
    set PYTHON_EXE=python
)
echo Starting live server with WebSocket support on http://localhost:8000 ...
"%PYTHON_EXE%" -m daphne -b 0.0.0.0 -p 8000 config.asgi:application
pause
