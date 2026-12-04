"""Startfenster (im Browser) für den Soul-Link-Tracker: anklicken statt Kommandozeile."""
import json
import os
import socket
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import runs
import soullink as sl

LOGS = []
STATE = {"session": None, "error": "", "rom_info": ""}


def log(msg):
    line = time.strftime("%H:%M:%S ") + str(msg)
    print(line)
    LOGS.append(line)
    del LOGS[:-200]


def local_ips():
    ips = set()
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ips.add(info[4][0])
    except OSError:
        pass
    return sorted(ip for ip in ips if not ip.startswith("127."))


def start_session(cfg):
    if STATE["session"]:
        return "Tracker läuft bereits."
    try:
        STATE["session"] = sl.Session(cfg, log=log).start()
        STATE["error"] = ""
        log("Tracker gestartet.")
        return ""
    except Exception as e:
        STATE["error"] = str(e)
        log(f"Fehler: {e}")
        return str(e)


def public_settings(cfg):
    return {k: cfg.get(k, "") for k in ("mode", "name", "code", "host", "port", "rom_name", "autostart", "values", "game")}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _json(self, obj, status=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            page = open(os.path.join(sl.HERE, "setup.html"), "rb").read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(page)))
            self.end_headers()
            self.wfile.write(page)
        elif self.path.startswith("/api/state"):
            s = STATE["session"]
            from urllib.parse import urlparse, parse_qs
            q = parse_qs(urlparse(self.path).query)
            want = q.get("mode", [""])[0]
            wantg = q.get("game", [""])[0]
            runs.migrate(sl.APP_DIR)
            try:
                cfg_now = dict(sl.load_settings(), **({"mode": want} if want else {}), **({"game": wantg} if wantg else {}))
                if s and s.store:
                    with s.store.lock:
                        runs.ensure_numbers(sl.APP_DIR, s.store.run.s)
                else:
                    runs.ensure_numbers(sl.APP_DIR, None, runs.run_path(sl.APP_DIR, cfg_now))
            except Exception:
                pass
            self._json({
                "settings": public_settings(sl.load_settings()),
                "running": bool(s), "mode": s.mode if s else None,
                "ui_url": s.ui_url if s else None,
                "link": s.link if s else "", "link_ok": s.link_ok if s else False,
                "game": s.game if s else "", "game_ok": bool(s and s.game.startswith("verbunden")),
                "run": runs.summary(s.store.run.s) if s and s.store else
                runs.current(sl.APP_DIR, dict(sl.load_settings(), **({"mode": want} if want else {}),
                                              **({"game": wantg} if wantg else {}))),
                "solo": (s.mode if s else (want or sl.load_settings().get("mode"))) == "solo",
                "runs": runs.list_archived(sl.APP_DIR, (s.cfg.get("game") if s else None) or wantg
                                           or sl.load_settings().get("game")),
                "error": STATE["error"], "logs": LOGS[-40:], "ips": local_ips(),
            })
        else:
            self._json({"error": "nicht gefunden"}, 404)

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        if self.path.startswith("/api/rom"):
            data = self.rfile.read(n)
            try:
                from romdata import read_rom_bytes
                rd = read_rom_bytes(data)
                code, types = rd["code"], rd["types"]
            except ImportError:
                return self._json({"error": "Zum Lesen der ROM fehlt das Paket ndspy (pip install ndspy)."})
            except Exception as e:
                return self._json({"error": f"ROM konnte nicht gelesen werden: {e}"})
            from urllib.parse import unquote
            name = unquote(self.headers.get("X-File-Name", "ROM"))[:120]
            path = os.path.join(sl.APP_DIR, "soullink_rom.json")
            json.dump(rd, open(path, "w", encoding="utf-8"))
            game = sl.GAME_OF_CODE.get(code[:3], "platin")
            ref = sl.GAMEDATAS[game]
            changed = sum(1 for a, b in zip(types, ref["types"]) if a != b)
            cfg = sl.load_settings()
            cfg.update({"rom_name": name, "rom": ""})
            sl.save_settings(cfg)
            log(f"ROM gelesen: {name} ({ref['title']}, {code}), {changed} Arten mit geänderten Typen.")
            return self._json({"ok": True, "name": name, "code": code, "changed": changed})
        try:
            body = json.loads(self.rfile.read(min(n, 100000)) or b"{}")
        except Exception:
            return self._json({"error": "ungültige Anfrage"}, 400)
        if self.path == "/api/start":
            cfg = sl.load_settings()
            if body.get("values") in ("original", "custom"):
                cfg["values"] = body["values"]
            if body.get("game") in ("platin", "b2"):
                cfg["game"] = body["game"]
            if cfg.get("game") not in ("platin", "b2"):
                return self._json({"error": "Bitte das Spiel auswählen: Platin oder Schwarz 2."})
            for k in ("mode", "name", "code", "host", "autostart"):
                if k in body:
                    cfg[k] = body[k]
            cfg["port"] = int(body.get("port") or cfg.get("port") or sl.DEFAULT_PORT)
            if cfg.get("mode") not in ("host", "join", "solo"):
                return self._json({"error": "Bitte auswählen: hosten, mitspielen oder allein spielen."})
            if not (cfg.get("name") or "").strip():
                return self._json({"error": "Bitte einen Namen eingeben."})
            sl.save_settings(cfg)
            err = start_session(cfg)
            return self._json({"error": err} if err else {"ok": True})
        if self.path in ("/api/new_run", "/api/restore_run"):
            s = STATE["session"]
            if s and s.mode == "join":
                return self._json({"error": "Den Run verwaltet der Host – bitte bei ihm anlegen."})
            store = s.store if s else None
            cfg = sl.load_settings()
            if s:
                cfg["mode"] = s.mode
                cfg["game"] = s.cfg.get("game") or cfg.get("game")
            else:
                if body.get("mode") in ("host", "join", "solo"):
                    cfg["mode"] = body["mode"]
                if body.get("game") in ("platin", "b2"):
                    cfg["game"] = body["game"]
            try:
                if self.path == "/api/new_run":
                    fn = runs.new_run(sl.APP_DIR, cfg, store)
                    log("Neuer Run gestartet." + (f" Alter Run archiviert als {fn}." if fn else ""))
                else:
                    fn = runs.restore(sl.APP_DIR, cfg, str(body.get("file", "")), store)
                    log(f"Run wiederhergestellt: {fn}")
            except Exception as e:
                return self._json({"error": f"Ging nicht: {e}"})
            return self._json({"ok": True})
        if self.path == "/api/forget_rom":
            cfg = sl.load_settings()
            for k in ("types_file", "rom_name", "rom"):
                cfg.pop(k, None)
            sl.save_settings(cfg)
            for fn in ("soullink_rom.json", "soullink_typen.json", "soullink_basiswerte.json"):
                try:
                    os.remove(os.path.join(sl.APP_DIR, fn))
                except OSError:
                    pass
            return self._json({"ok": True})
        if self.path == "/api/quit":
            self._json({"ok": True})
            threading.Timer(0.3, lambda: os._exit(0)).start()
            return
        self._json({"error": "nicht gefunden"}, 404)


def run():
    srv = None
    for port in range(8766, 8776):
        try:
            srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
            break
        except OSError:
            continue
    if srv is None:
        print("Kein freier Port für das Startfenster gefunden.")
        return
    url = f"http://localhost:{srv.server_address[1]}"
    log(f"Startfenster: {url}")
    cfg = sl.load_settings()
    if cfg.get("autostart") and cfg.get("mode") and cfg.get("name"):
        log("Automatischer Start mit gespeicherten Einstellungen …")
        start_session(cfg)
    if "--kein-browser" not in sys.argv:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    print("Dieses Fenster offen lassen, solange ihr spielt. Schließen beendet den Tracker.")
    srv.serve_forever()
