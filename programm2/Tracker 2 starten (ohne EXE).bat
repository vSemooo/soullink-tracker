@echo off
chcp 65001 >nul
rem Startet den Tracker ohne EXE (Python noetig). Arbeitsordner = Tracker-Ordner, damit Updates den Ordner programm2 ersetzen koennen.
cd /d "%~dp0.."
set PY=python
where %PY% >nul 2>nul || set PY=py
%PY% programm2\bauen\start2.py
pause
