# SoulLink-Tracker

Nuzlocke- und Soul-Link-Tracker für randomisierte Pokémon-Spiele (deutsche Versionen).
Liest das laufende Spiel live aus dem Emulator und trägt Begegnungen, Fänge, Tode,
Orden und Level-Caps automatisch ein – für beide Spieler gleichzeitig.

## Unterstützte Spiele

| Gen | Spiele | Emulator |
|---|---|---|
| 3 | Smaragd, Feuerrot, Blattgrün | mGBA (ab 0.10, mit Skript `programm2/mgba/soullink_mgba.lua`) |
| 4 | Platin, HeartGold, SoulSilver | melonDS |
| 5 | Schwarz 2 | melonDS |
| 6 | X, Y, Omega Rubin, Alpha Saphir | Azahar (RPC-Server an) |
| 7 | Ultra Sonne, Ultra Mond | Azahar (RPC-Server an) |

## Aufbau
- `programm2/` – der Tracker (Startfenster, Oberfläche, Regeln, Spielerkennung, Overlay).
- `programm2/bauen/` – Starter `start2.py` und `EXE 2 bauen.bat`. Die EXE wird **einmal** gebaut und
  lädt bei jedem Start den aktuellen Ordner `programm2` von hier herunter.
- `programm2/covers/` – Cover- und Konsolen-Bilder fürs Startfenster (siehe `LIESMICH.txt` dort).
- Runs, Einstellungen und Diagnose-Abzüge liegen im Ordner `daten/` neben der EXE und werden von
  Updates nie angefasst.

## Benutzen
1. `programm2/bauen/EXE 2 bauen.bat` einmal ausführen (braucht Python) → `SoulLink-Tracker-2.exe`.
2. Emulator mit dem Spiel starten, Spielstand laden.
3. EXE starten, Konsole und Spiel wählen, „Host“, „Beitreten“ oder „Solo“.

Ohne EXE: `programm2/Tracker 2 starten (ohne EXE).bat`.
Fehlersuche: auf der Seite **Run** → „Speicherabzug für Fehlersuche“ (Host kann auch beim Partner auslösen).
