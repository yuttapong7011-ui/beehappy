@echo off
cd /d "%~dp0"
python -m pip install pyautogui mss pytesseract opencv-python pillow pywin32 pypresence >nul 2>&1
python BeeHappy.py
if errorlevel 1 pause
