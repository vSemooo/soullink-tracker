@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PY=python
where %PY% >nul 2>nul || set PY=py
echo === Baue SoulLink-Tracker-2.exe (nur einmal noetig - Updates kommen danach automatisch) ===
%PY% -m pip install --upgrade pyinstaller ndspy
echo (pywebview fuer das eigene Fenster - wenn das nicht klappt, nimmt der Tracker ein Edge-App-Fenster)
%PY% -m pip install --upgrade pywebview || echo pywebview nicht installiert - kein Problem.
%PY% -m PyInstaller --noconfirm --onefile --name SoulLink-Tracker-2 --icon SoulLink.ico --paths programm2 --add-data "programm2\ui.html;." --add-data "programm2\setup.html;." --add-data "programm2\overlay.html;." --add-data "programm2\gamedata_platin_de.json;." --add-data "programm2\gamedata_b2_de.json;." --add-data "programm2\gamedata_xy_de.json;." start2.py
if exist "dist\SoulLink-Tracker-2.exe" (
  copy /y "dist\SoulLink-Tracker-2.exe" "SoulLink-Tracker-2.exe" >nul
  echo.
  echo Fertig: SoulLink-Tracker-2.exe liegt in diesem Ordner.
  echo Kopiert sie in euren Tracker-Ordner neben die alte EXE ^(die alte bleibt wie sie ist^).
  echo Beim Start holt sie sich die neueste Version 2 selbst aus GitHub ^(Ordner programm2^).
) else (
  echo Bauen fehlgeschlagen - bitte die Meldungen oben pruefen.
)
pause
