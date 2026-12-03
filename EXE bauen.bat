@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PY=python
where %PY% >nul 2>nul || set PY=py
echo === Baue SoulLink-Tracker.exe (nur einmal noetig - Updates kommen danach automatisch) ===
%PY% -m pip install --upgrade pyinstaller ndspy
%PY% -m PyInstaller --noconfirm --onefile --name SoulLink-Tracker --icon SoulLink.ico --paths programm --add-data "programm\ui.html;." --add-data "programm\setup.html;." --add-data "programm\gamedata_platin_de.json;." --add-data "programm\gamedata_b2_de.json;." start.py
if exist "dist\SoulLink-Tracker.exe" (
  copy /y "dist\SoulLink-Tracker.exe" "SoulLink-Tracker.exe" >nul
  echo.
  echo Fertig: SoulLink-Tracker.exe liegt in diesem Ordner.
  echo Kopiert sie in euren Tracker-Ordner ^(dorthin, wo euer Run liegt^).
  echo Beim Start holt sie sich die neueste Version selbst aus GitHub.
) else (
  echo Bauen fehlgeschlagen - bitte die Meldungen oben pruefen.
)
pause
