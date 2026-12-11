@echo off
chcp 65001 >nul
rem Diagnose fuer Azahar (3DS). Ergebnisse landen in daten\diagnose.
cd /d "%~dp0.."
set PY=python
where %PY% >nul 2>nul || set PY=py
echo Bitte zuerst Azahar mit dem Spiel starten, den Spielstand laden und unter Debug - Weiteres den RPC-Server aktivieren.
echo.
%PY% programm2\diagnose_citra.py
