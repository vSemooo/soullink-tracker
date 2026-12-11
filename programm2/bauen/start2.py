"""SoulLink-Tracker 2 – Starter mit automatischem Update aus GitHub.

Diese Datei wird zur EXE gebaut und muss danach (fast) nie mehr geändert werden.
Beim Start:
  1. Fragt GitHub, ob es im Projekt eine neue Version gibt.
  2. Wenn ja: lädt den Ordner "programm" herunter und legt ihn neben die EXE.
  3. Startet den Tracker aus diesem Ordner. Ohne Internet: zuletzt geladene Version,
     und wenn es die noch nicht gibt, die in der EXE mitgelieferte.
Runs und Einstellungen liegen im Ordner „daten“ neben der EXE und werden beim Update nie angefasst.
"""
import importlib.machinery
import io
import json
import os
import shutil
import sys
import urllib.request
import zipfile

REPO = "vSemooo/soullink-tracker"
BRANCH = "main"
SUBDIR = "programm2"

FROZEN = getattr(sys, "frozen", False)
APP_DIR = os.path.dirname(os.path.abspath(sys.executable if FROZEN else __file__))
if not FROZEN and os.path.basename(APP_DIR) == "bauen":          # ohne EXE: programm2/bauen/start2.py
    APP_DIR = os.path.dirname(os.path.dirname(APP_DIR))
CODE = os.path.join(APP_DIR, SUBDIR)
VERSION_FILE = os.path.join(CODE, ".version")
UA = {"User-Agent": "SoulLink-Tracker"}


def _get(url, timeout=8, headers=None):
    req = urllib.request.Request(url, headers={**UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def local_version():
    try:
        return open(VERSION_FILE, encoding="utf-8").read().strip()
    except OSError:
        return None


def update():
    """Gibt einen kurzen Text zurück, was passiert ist. Wirft nie."""
    try:
        sha = _get(f"https://api.github.com/repos/{REPO}/commits/{BRANCH}",
                   headers={"Accept": "application/vnd.github.sha"}).decode().strip()
    except Exception as e:
        return f"Update-Prüfung nicht möglich ({e.__class__.__name__}) – starte vorhandene Version."
    if len(sha) != 40:
        return "Update-Prüfung lieferte nichts Brauchbares – starte vorhandene Version."
    if sha == local_version() and os.path.isfile(os.path.join(CODE, "soullink.py")):
        return f"Tracker ist aktuell (Version {sha[:7]})."
    try:
        data = _get(f"https://codeload.github.com/{REPO}/zip/{sha}", timeout=60)
        zf = zipfile.ZipFile(io.BytesIO(data))
        new = CODE + ".neu"
        shutil.rmtree(new, ignore_errors=True)
        os.makedirs(new)
        n = 0
        for info in zf.infolist():
            parts = info.filename.split("/")
            # Aufbau im Zip: <repo>-<sha>/programm/<datei>
            if len(parts) < 3 or parts[1] != SUBDIR or info.is_dir():
                continue
            rel = parts[2:]
            if any(p in ("", "..") for p in rel):
                continue
            dst = os.path.join(new, *rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            with open(dst, "wb") as f:
                f.write(zf.read(info))
            n += 1
        if not os.path.isfile(os.path.join(new, "soullink.py")):
            shutil.rmtree(new, ignore_errors=True)
            return "Download unvollständig – starte vorhandene Version."
        open(os.path.join(new, ".version"), "w", encoding="utf-8").write(sha)
        old = CODE + ".alt"
        shutil.rmtree(old, ignore_errors=True)
        if os.path.isdir(CODE):
            os.rename(CODE, old)
        os.rename(new, CODE)
        shutil.rmtree(old, ignore_errors=True)
        return f"Update geladen: Version {sha[:7]} ({n} Dateien)."
    except Exception as e:
        return f"Update fehlgeschlagen ({e}) – starte vorhandene Version."


class _CodeFirst:
    """Module aus dem Ordner 'programm2' haben Vorrang vor den in der EXE mitgelieferten."""

    @classmethod
    def find_spec(cls, name, path=None, target=None):
        if "." in name:
            return None
        return importlib.machinery.PathFinder.find_spec(name, [CODE])


def main():
    os.environ["SOULLINK_APP_DIR"] = APP_DIR      # Run-Dateien liegen neben der EXE, nie im Ordner "programm"
    if "--offline" not in sys.argv:
        print(update(), flush=True)
    else:
        sys.argv.remove("--offline")
    if os.path.isfile(os.path.join(CODE, "soullink.py")):
        sys.meta_path.insert(0, _CodeFirst)
        sys.path.insert(0, CODE)
    else:
        print("Starte mitgelieferte Version.", flush=True)
    import soullink
    soullink.main()


if __name__ == "__main__":
    main()


# Nur für PyInstaller: diese Importe sorgen dafür, dass alles Nötige in die EXE kommt
# (auch als Notfall-Version, falls nie ein Download geklappt hat).
if False:  # noqa
    import soullink, launcher, memreader, romdata, runs, rules, b2_mem, platin_mem, pkm4, pkm5, pkm6, xy_mem, azahar, diagnose, diagnose_citra  # noqa
    import webview  # noqa
    import ndspy.rom, ndspy.narc, ndspy.code, ndspy.lz10  # noqa
    import json, ctypes, ctypes.wintypes, http.server, socketserver, email, argparse, uuid, queue, webbrowser, hashlib, zipfile, socket, re, glob, datetime, random, math, itertools, functools, collections, base64, csv, html, ipaddress, subprocess, tempfile, traceback  # noqa
