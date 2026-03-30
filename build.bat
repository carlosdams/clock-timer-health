@echo off
REM Build script for Clock Timer Health
REM This script creates a standalone executable using PyInstaller

echo Building Clock Timer Health executable...
echo.

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install PyInstaller if not already installed
echo Checking PyInstaller installation...
pdm add --dev pyinstaller

REM Build the executable
echo Building executable...
pyinstaller clock_timer.spec

echo.
echo Build complete! The executable is in the 'dist' folder.
echo You can create a shortcut to: dist\Clock-Timer-Health.exe
echo.
pause
