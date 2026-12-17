@echo off
setlocal
chcp 65001 >nul
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
set PYTHONUNBUFFERED=1
cd /d "%~dp0"
title Telegram Arama Botu

echo ================================================================
echo   TELEGRAM ARAMA BOTU
echo   Bot sadece bu pencere ACIKKEN calisir. Kapatirsan bot durur.
echo ================================================================
echo.

rem ---- 1) Python var mi? ----
echo [1/4] Python kontrol ediliyor...
python -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>nul
if errorlevel 1 (
    echo.
    echo   [!] Python 3.10 veya ustu bulunamadi. Yapman gerekenler:
    echo     1. https://www.python.org/downloads/ adresinden Python'u indir.
    echo     2. Kurulumun ILK ekraninda "Add python.exe to PATH" kutusunu isaretle.
    echo     3. "Install Now" ile kur.
    echo     4. Bu pencereyi kapat ve run.bat'i yeniden calistir.
    goto end
)
echo   OK

rem ---- 2) Paketler ----
echo [2/4] Gerekli paketler hazirlaniyor (ilk seferde 1-2 dakika surebilir)...
if not exist .venv\Scripts\python.exe (
    python -m venv .venv || goto fail
)
.venv\Scripts\python -m pip install --quiet --disable-pip-version-check -r requirements.txt || goto fail
echo   OK

rem ---- 3) Ayarlar (.env) ----
echo [3/4] Ayarlar kontrol ediliyor...
.venv\Scripts\python kurulum.py || goto end

rem ---- 4) Bot ----
echo.
echo [4/4] Bot baslatiliyor...
.venv\Scripts\python bot.py
goto end

:fail
echo.
echo   [!] Paketler kurulamadi. Internet baglantini kontrol et ve run.bat'i tekrar calistir.
echo       Sorun devam ederse .venv klasorunu silip yeniden dene.

:end
echo.
echo Pencereyi kapatmak icin bir tusa bas...
pause >nul
