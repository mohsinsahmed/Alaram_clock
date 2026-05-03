@echo off
setlocal

cd /d "%~dp0"

python --version >nul 2>nul
if %errorlevel%==0 (
    python -m unittest test_alarms.py
    goto :end
)

py -3 --version >nul 2>nul
if %errorlevel%==0 (
    py -3 -m unittest test_alarms.py
    goto :end
)

set "CODEX_PYTHON=C:\Users\Salah Ahmed\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
if exist "%CODEX_PYTHON%" (
    "%CODEX_PYTHON%" -m unittest test_alarms.py
    goto :end
)

echo Python was not found.
echo Install Python 3.10 or higher, then run: python -m unittest test_alarms.py

:end
pause
