@echo off
cd /d "%~dp0"
set TESS=C:\Program Files\Tesseract-OCR

if not exist "%TESS%\tesseract.exe" (
  echo Tesseract OCR not found at: %TESS%
  echo Install Tesseract first, or edit this file so TESS points to its folder.
  pause
  exit /b 1
)
if not exist "BeeHappy.py" (
  echo BeeHappy.py not found in this folder.
  pause
  exit /b 1
)
if not exist "BeeHappy_Gif.gif" (
  echo BeeHappy_Gif.gif not found in this folder.
  pause
  exit /b 1
)
if not exist "BeeHappy.ico" (
  echo BeeHappy.ico not found in this folder.
  pause
  exit /b 1
)

rem ---- close the old exe if it is still running (otherwise it can't be overwritten)
taskkill /f /im BeeHappy.exe >nul 2>&1

rem ---- delete OLD build so we never end up with the old exe
echo [0/3] Cleaning old build...
if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"
if exist "BeeHappy.spec" del /q "BeeHappy.spec"
if exist "dist\BeeHappy.exe" (
  echo *** Cannot delete old dist\BeeHappy.exe - close BeeHappy and try again. ***
  pause
  exit /b 1
)

echo.
echo [1/3] Installing PyInstaller...
python -m pip install --upgrade pyinstaller
if errorlevel 1 (
  echo *** FAILED to install PyInstaller. Scroll up to read the error. ***
  pause
  exit /b 1
)

echo.
echo [2/3] Installing other packages...
python -m pip install pyautogui mss pytesseract opencv-python pillow numpy pypresence
if errorlevel 1 (
  echo *** FAILED to install required packages. Scroll up to read the error. ***
  pause
  exit /b 1
)
python -m pip install pywin32
if errorlevel 1 (
  echo [warning] pywin32 could not be installed. "window mode" will be unavailable.
)


echo.
echo [3/3] Building BeeHappy.exe (takes a few minutes, file is large because Tesseract is bundled)...
python -m PyInstaller --clean -y --onefile --noconsole --uac-admin --name "BeeHappy" --icon "BeeHappy.ico" --add-data "BeeHappy_Gif.gif;." --add-data "BeeHappy.ico;." --add-data "%TESS%;Tesseract-OCR" --hidden-import PIL.ImageTk --hidden-import cv2 --hidden-import pypresence BeeHappy.py

if not exist "dist\BeeHappy.exe" (
  echo *** Build FAILED. Scroll up to read the error. ***
  pause
  exit /b 1
)

echo.
echo Done! Your NEW program: %~dp0dist\BeeHappy.exe
echo Build time: %date% %time%
echo You can send this single file to friends. No Python or Tesseract needed on their PC.
echo (Send only dist\BeeHappy.exe - do not send the old copy from another folder.)
pause
