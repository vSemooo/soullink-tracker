@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PY=python
where %PY% >nul 2>nul || set PY=py
echo Bitte zuerst Citra mit Pokemon Y starten und den Spielstand laden.
echo.
%PY% programm\diagnose_citra.py
