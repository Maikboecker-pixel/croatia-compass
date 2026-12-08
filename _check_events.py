"""Prüft events.json für Croatia Compass. Aufruf: python _check_events.py events.json
Bricht mit Fehlermeldung ab, wenn etwas nicht stimmt. Nichts committen, solange es Fehler gibt."""
import json, re, sys
from datetime import date, timedelta

CATS = {"events": {"art": {"musik", "kultur", "stadtfest", "tradition", "advent", "sport"}, "kids": {"ja", "nein"}, "preis": {"frei", "egal"}},
        "theater": {"sparte": {"oper", "ballett", "konzert", "schauspiel", "kinder"}}}
ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")
err = []

def six(v, where):
    if not (isinstance(v, list) and len(v) == 6 and all(isinstance(x, str) and x.strip() for x in v)):
        err.append(f"{where}: braucht genau 6 nicht-leere Texte (de, en, hr, it, pl, cs)")

def url(v, where):
    if not (isinstance(v, str) and v.startswith("https://")):
        err.append(f"{where}: Link muss mit https:// beginnen")

j = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "events.json", encoding="utf-8"))
if not re.match(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}$", j.get("stand", "")):
    err.append("stand: Format JJJJ-MM-TTTHH:MM")
ids = set()
for i, e in enumerate(j.get("events", [])):
    w = f"events[{i}] {e.get('id')}"
    if not e.get("id") or e["id"] in ids: err.append(f"{w}: id fehlt oder doppelt")
    ids.add(e.get("id"))
    if e.get("cat") not in CATS: err.append(f"{w}: cat muss events oder theater sein")
    six(e.get("n"), w + ".n"); six(e.get("x"), w + ".x")
    if not isinstance(e.get("lat"), (int, float)) or not 42 < e["lat"] < 46.6 or not isinstance(e.get("lon"), (int, float)) or not 13 < e["lon"] < 19.5:
        err.append(f"{w}: lat/lon fehlen oder liegen nicht in Kroatien")
    dd = e.get("dd")
    if not dd or not all(isinstance(r, list) and len(r) == 2 and ISO.match(r[0]) and ISO.match(r[1]) and r[0] <= r[1] for r in dd):
        err.append(f"{w}: dd muss [[von,bis],...] im Format JJJJ-MM-TT sein")
    for k in ("web", "tix", "plan"):
        if k in e: url(e[k], f"{w}.{k}")
    if "at" in e and not re.match(r"^\d{2}:\d{2}$", e["at"]): err.append(f"{w}.at: Format HH:MM")
    for k, vs in (e.get("a") or {}).items():
        allowed = CATS.get(e.get("cat"), {}).get(k)
        if allowed is None or not set(vs) <= allowed: err.append(f"{w}.a.{k}: unbekannte Werte {vs}")
nids = set()
for i, n in enumerate(j.get("news", [])):
    w = f"news[{i}] {n.get('id')}"
    if not n.get("id") or n["id"] in nids: err.append(f"{w}: id fehlt oder doppelt")
    nids.add(n.get("id"))
    if not ISO.match(n.get("d", "")): err.append(f"{w}.d: Format JJJJ-MM-TT")
    if "bis" in n and not ISO.match(n["bis"]): err.append(f"{w}.bis: Format JJJJ-MM-TT")
    if not n.get("src"): err.append(f"{w}: src (Quellenname) fehlt")
    url(n.get("url"), w + ".url"); six(n.get("x"), w + ".x")
    for t in n.get("x") or []:
        if len(t) > 400: err.append(f"{w}: Zusammenfassung zu lang (max. 400 Zeichen, keine Artikel kopieren)")
if err:
    print("FEHLER:\n- " + "\n- ".join(err)); sys.exit(1)
print(f"ok: {len(j['events'])} Events, {len(j['news'])} Meldungen")
