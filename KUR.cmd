@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"
echo.
echo Trocki Ses Studyosu - Ilk kurulum
echo Python 3.11 veya 3.12 (64 bit) gereklidir.
echo.
if exist ".venv\Scripts\python.exe" goto install
py -3.11 -c "import sys; assert sys.maxsize.bit_length() == 63" >nul 2>&1
if not errorlevel 1 (
  py -3.11 -m venv .venv
  goto check
)
py -3.12 -c "import sys; assert sys.maxsize.bit_length() == 63" >nul 2>&1
if not errorlevel 1 (
  py -3.12 -m venv .venv
  goto check
)
python -c "import sys; assert sys.version_info[:2] in [(3,11),(3,12)] and sys.maxsize.bit_length() == 63" >nul 2>&1
if errorlevel 1 goto python_missing
python -m venv .venv
:check
if not exist ".venv\Scripts\python.exe" goto failure
:install
".venv\Scripts\python.exe" -m pip install --upgrade pip
if errorlevel 1 goto failure
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto failure
echo.
echo Kurulum tamam. BASLAT.cmd dosyasina cift tiklayin.
if /I "%~1"=="--no-pause" exit /b 0
pause
exit /b 0
:python_missing
echo Python 3.11 veya 3.12 64-bit bulunamadi.
echo https://www.python.org/downloads/windows/ adresinden kurun.
echo Kurulumda "Add python.exe to PATH" secenegini isaretleyin.
goto failure
:failure
echo.
echo Kurulum tamamlanamadi. Yukaridaki hata mesajini kontrol edin.
if /I "%~1"=="--no-pause" exit /b 1
pause
exit /b 1
