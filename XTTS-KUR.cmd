@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"
echo.
echo Trocki Ses Studyosu - Istege bagli XTTS kurulumu
echo Uygulamayi once kapatin. Bu kurulum birkac GB indirebilir.
echo Python 3.11 veya 3.12, 64-bit Windows gerekir.
echo.
if /I not "%~1"=="--no-pause" pause
if not exist ".venv\Scripts\python.exe" (
  echo Once KUR.cmd dosyasini calistirin.
  goto failure
)
".venv\Scripts\python.exe" -m pip install torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cpu
if errorlevel 1 goto failure
".venv\Scripts\python.exe" -m pip install -r requirements-xtts.txt
if errorlevel 1 goto failure
echo.
echo XTTS kuruldu. BASLAT.cmd ile uygulamayi yeniden acin.
echo XTTS v2 secin, model lisansini okuyup kabul ederek modeli indirin.
if /I "%~1"=="--no-pause" exit /b 0
pause
exit /b 0
:failure
echo XTTS kurulumu tamamlanamadi. Piper secenegini kullanabilirsiniz.
if /I "%~1"=="--no-pause" exit /b 1
pause
exit /b 1
