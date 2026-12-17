@echo off
setlocal
cd /d "%~dp0"

if not exist .venv\Scripts\python.exe (
    echo Sanal ortam olusturuluyor...
    python -m venv .venv || goto fail
    .venv\Scripts\python -m pip install --quiet -r requirements.txt || goto fail
)

if not exist .env (
    echo .env dosyasi yok. .env.example dosyasini .env olarak kopyalayip doldur.
    exit /b 1
)

.venv\Scripts\python bot.py
exit /b %errorlevel%

:fail
echo Kurulum basarisiz.
exit /b 1
