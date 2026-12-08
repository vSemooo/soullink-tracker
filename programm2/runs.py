"""Runs verwalten: aktuellen Run archivieren, neuen anfangen, alten wiederherstellen."""
import json
import os
import re
import shutil
import time

import rules

TITLES = {"platin": "Platin", "b2": "Schwarz 2", "x": "X", "y": "Y"}


def run_path(app_dir, cfg):
    if cfg.get("run"):
        return cfg["run"]
    base = "nuzlocke_solo" if cfg.get("mode") == "solo" else "soullink_run"
    return os.path.join(app_dir, base + ("_" + cfg["game"] if cfg.get("game") in ("b2", "x", "y") else "") + ".json")


def migrate(app_dir):
    """Alte Run-Dateien ohne Spiel im Namen: ein Schwarz-2-Run bekommt seine eigene Datei."""
    for base in ("nuzlocke_solo", "soullink_run"):
        old, new = os.path.join(app_dir, base + ".json"), os.path.join(app_dir, base + "_b2.json")
        st = load(old) if os.path.exists(old) else None
        if st and st.get("game") == "b2" and not os.path.exists(new):
            try:
                os.replace(old, new)
            except OSError:
                pass


def archive_dir(app_dir):
    d = os.path.join(app_dir, "alte_runs")
    os.makedirs(d, exist_ok=True)
    return d


def summary(state):
    areas = state.get("areas", {}).values()
    paare = sum(1 for a in areas if a.get("p1") and a.get("p2") and a["p1"].get("result") == "gefangen"
                and a["p2"].get("result") == "gefangen")
    tote = sum(1 for a in areas if any(a.get(k) and a[k].get("dead") for k in ("p1", "p2")))
    names = [p.get("name", "?") for p in state.get("players", {}).values()]
    last = max([state.get("created") or 0] + [l.get("t", 0) for l in state.get("log", [])[-1:]])
    if state.get("solo"):
        paare = sum(1 for a in areas if a.get("p1") and a["p1"].get("result") == "gefangen")
    return {"game": TITLES.get(state.get("game"), "Spiel noch offen"), "players": names, "paare": paare, "tote": tote,
            "solo": bool(state.get("solo")),
            "gebiete": len(state.get("areas", {})), "created": state.get("created"), "last": last,
            "gameover": bool(state.get("gameover")), "nr": state.get("nr"),
            "orden": max([p.get("badges") or 0 for p in state.get("players", {}).values()] or [0])}


def load(path):
    try:
        return json.load(open(path, encoding="utf-8"))
    except Exception:
        return None


def current(app_dir, cfg):
    st = load(run_path(app_dir, cfg))
    return summary(st) if st else None


def ensure_numbers(app_dir, cur_state=None, cur_path=None):
    """Jeder Run bekommt eine feste Nummer (Run 1, Run 2 …): ältere zuerst, neue Runs die nächste freie."""
    d = archive_dir(app_dir)
    items = []
    for fn in os.listdir(d):
        if fn.endswith(".json"):
            st = load(os.path.join(d, fn))
            if st is not None:
                items.append((st, os.path.join(d, fn)))
    if cur_state is not None:
        items.append((cur_state, None))            # läuft gerade: wird vom Tracker selbst gespeichert
    elif cur_path and os.path.exists(cur_path):
        st = load(cur_path)
        if st is not None:
            items.append((st, cur_path))
    missing = [x for x in items if not x[0].get("nr")]
    if not missing:
        return
    nxt = max([x[0].get("nr") or 0 for x in items] + [0]) + 1
    for st, path in sorted(missing, key=lambda x: x[0].get("created") or 0):
        st["nr"] = nxt
        nxt += 1
        if path:
            try:
                json.dump(st, open(path, "w", encoding="utf-8"), ensure_ascii=False)
            except OSError:
                pass


def list_archived(app_dir, game=None):
    d = archive_dir(app_dir)
    out = []
    for fn in os.listdir(d):
        if fn.endswith(".json"):
            st = load(os.path.join(d, fn))
            if st and (game is None or st.get("game") in (None, game)):
                out.append({"file": fn, **summary(st)})
    out.sort(key=lambda r: (r.get("nr") or 0, r.get("created") or 0), reverse=True)
    return out


def _archive(app_dir, cfg, state=None):
    """Aktuellen Run ins Archiv verschieben (Name mit Datum, Spiel und Spielern)."""
    src = run_path(app_dir, cfg)
    if state is None:
        state = load(src)
    if not state or not (state.get("areas") or state.get("players")):
        if os.path.exists(src):
            os.remove(src)
        return None
    sm = summary(state)
    tag = "_".join([time.strftime("%Y-%m-%d_%H-%M"), "Solo" if sm["solo"] else "SoulLink",
                    sm["game"].replace(" ", "")] + sm["players"])
    fn = re.sub(r"[^\w\-]+", "-", tag)[:80] + ".json"
    dst = os.path.join(archive_dir(app_dir), fn)
    json.dump(state, open(dst, "w", encoding="utf-8"), ensure_ascii=False)
    if os.path.exists(src):
        os.remove(src)
    return fn


def new_run(app_dir, cfg, store=None):
    """Aktuellen Run archivieren und leer neu anfangen. Mit store: live im laufenden Tracker."""
    if store is not None:
        with store.lock:
            old = store.run.s
        name = _archive(app_dir, cfg, old)
        ns = rules.new_state(solo=cfg.get("mode") == "solo")
        if cfg.get("game"):
            ns["game"] = cfg["game"]
        store.replace_state(ns)
    else:
        name = _archive(app_dir, cfg)
    return name


def restore(app_dir, cfg, fn, store=None):
    d = archive_dir(app_dir)
    fn = os.path.basename(fn)
    path = os.path.join(d, fn)
    st = load(path)
    if st is None:
        raise ValueError("Run nicht gefunden.")
    if store is not None:
        with store.lock:
            old = store.run.s
        _archive(app_dir, cfg, old)
        os.remove(path)
        store.replace_state(st)
    else:
        _archive(app_dir, cfg)
        shutil.move(path, run_path(app_dir, cfg))
    return fn
