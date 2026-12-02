# SoulLink-Tracker

Nuzlocke- und Soul-Link-Tracker für Pokémon Platin und Schwarz 2 (DE) in melonDS.

## Aufbau
- `start.py` – Starter. Wird **einmal** zur EXE gebaut (`EXE bauen.bat`).
  Bei jedem Start prüft er dieses Projekt auf GitHub und lädt eine neue Version
  des Ordners `programm` automatisch herunter.
- `programm/` – der eigentliche Tracker (Oberfläche, Regeln, Spielerkennung).
  **Updates landen nur hier.**
- Run-Dateien (`soullink_run.json`, `alte_runs/` …) liegen neben der EXE und
  werden vom Update nie angefasst.

## Benutzen
1. `EXE bauen.bat` einmal ausführen (braucht Python).
2. `SoulLink-Tracker.exe` in den Tracker-Ordner legen und starten.
3. Ab dann: einfach neu starten, um Updates zu bekommen.

Ohne Internet startet die zuletzt geladene Version.
