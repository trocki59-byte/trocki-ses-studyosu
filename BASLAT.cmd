@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Once KUR.cmd dosyasini calistirin.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" app.py
if errorlevel 1 (
  echo Uygulama acilamadi. Yukaridaki hatayi kontrol edin.
  echo 7860 portu doluysa uygulamanin diger penceresini kapatin.
  pause
  exit /b 1
)
