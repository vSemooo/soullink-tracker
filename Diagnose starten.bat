@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PY=python
where %PY% >nul 2>nul || set PY=py
%PY% programm\diagnose.py
pause
