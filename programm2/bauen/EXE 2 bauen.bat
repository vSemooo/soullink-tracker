@echo off
chcp 65001 >nul
rem Baut SoulLink-Tracker-2.exe und legt sie in den Tracker-Ordner (zwei Ebenen über diesem Ordner).
cd /d "%~dp0"
set PY=python
where %PY% >nul 2>nul || set PY=py
set BAU=%TEMP%\soullink_tracker2_bau
echo === Baue SoulLink-Tracker-2.exe (nur einmal noetig - Updates kommen danach automatisch) ===
%PY% -m pip install --upgrade pyinstaller ndspy
echo (pywebview fuer das eigene Fenster - wenn das nicht klappt, nimmt der Tracker ein Edge-App-Fenster)
%PY% -m pip install --upgrade pywebview || echo pywebview nicht installiert - kein Problem.
set P=%~dp0..
%PY% -m PyInstaller --noconfirm --onefile --name SoulLink-Tracker-2 --icon "%~dp0SoulLink.ico" --paths "%P%" --workpath "%BAU%\build" --distpath "%BAU%\dist" --specpath "%BAU%" --add-data "%P%\ui.html;." --add-data "%P%\setup.html;." --add-data "%P%\overlay.html;." --add-data "%P%\gamedata_platin_de.json;." --add-data "%P%\gamedata_b2_de.json;." --add-data "%P%\gamedata_xy_de.json;." "%~dp0start2.py"
if exist "%BAU%\dist\SoulLink-Tracker-2.exe" (
  copy /y "%BAU%\dist\SoulLink-Tracker-2.exe" "%~dp0..\..\SoulLink-Tracker-2.exe" >nul && (
    echo.
    echo Fertig: SoulLink-Tracker-2.exe liegt jetzt im Tracker-Ordner.
    echo Beim Start holt sie sich die neueste Version selbst aus GitHub.
  ) || echo Konnte die EXE nicht ersetzen - ist der Tracker noch offen? Bitte schliessen und nochmal bauen.
) else (
  echo Bauen fehlgeschlagen - bitte die Meldungen oben pruefen.
)
rmdir /s /q "%BAU%" 2>nul
pause
