@echo off
cd /d "%~dp0"
chcp 65001 >nul
if not exist "dist\BeeHappy.exe" (
  echo Build first: dist\BeeHappy.exe not found.
  pause
  exit /b 1
)
set /p VER=New version (e.g. 1.0.1):
set /p URL=Direct download link of BeeHappy.exe (https):
set /p NOTES=What's new (one line, can be empty):
for /f %%H in ('powershell -NoProfile -Command "(Get-FileHash -Algorithm SHA256 'dist\BeeHappy.exe').Hash.ToLower()"') do set SHA=%%H
> "dist\version.json" echo {"version":"%VER%","url":"%URL%","sha256":"%SHA%","notes":"%NOTES%"}
echo.
echo Created dist\version.json
echo Upload BOTH dist\BeeHappy.exe and dist\version.json to your hosting.
pause
