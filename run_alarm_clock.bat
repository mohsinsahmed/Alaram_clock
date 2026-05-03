@echo off
setlocal

cd /d "%~dp0"

python --version >nul 2>nul
if %errorlevel%==0 (
    python main.py
    goto :end
)

py -3 --version >nul 2>nul
if %errorlevel%==0 (
    py -3 main.py
    goto :end
)

set "CODEX_PYTHON=C:\Users\Salah Ahmed\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
if exist "%CODEX_PYTHON%" (
    "%CODEX_PYTHON%" main.py
    goto :end
)

echo Python was not found.
echo Install Python 3.10 or higher, then run: python main.py

:end
pause
