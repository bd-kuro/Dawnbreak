@echo off
cd /d "%~dp0"
echo Starting Dawnbreak with errors shown. Close this window to quit the app.
"runtime\python.exe" -m kuroladder.qt
echo.
echo The app stopped.
pause
