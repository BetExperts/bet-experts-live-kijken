# -*- coding: utf-8 -*-
"""Handmatig aangeleverd tv-schema matchen op onze eigen fixtures en in data/tv_wedstrijden.json zetten.

Regelformaat: datum|tijd|thuis|uit|worker_slug|zender1;zender2   (NL-tijd)
Draai eerst zonder --schrijf.
"""
import json, re, sys, unicodedata, shutil, datetime as dt
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path("/Users/jaspervandenboogaard/bet-experts/live-kijken-agent")
sys.path.insert(0, str(HERE))
import lk_api

DATA = HERE / "data" / "tv_wedstrijden.json"
NL = ZoneInfo("Europe/Amsterdam")
SCHRIJF = "--schrijf" in sys.argv
BRON = Path([a for a in sys.argv[1:] if not a.startswith("--")][0])

WOORD = {"munchen": "munich", "monchengladbach": "gladbach", "koln": "koeln",
         "praag": "prague", "praha": "prague", "luik": "liege", "sint": "st",
         "internazionale": "inter", "venlo": "venlo", "pilsen": "plzen"}
ALIAS = {"stade rennais": "rennes", "top oss": "oss", "roda jc kerkrade": "roda",
         "rkc waalwijk": "waalwijk", "mvv maastricht": "mvv"}


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\b(fc|sc|sv|vfb|vfl|ac|as|afc|cf|cd|rc|ca|ss|ssc|us|bsc|sk|sl|sg|club|calcio|1909|1907|1995|1999|f\.c\.|j\.k\.)\b", " ", s)
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    s = " ".join(WOORD.get(w, w) for w in s.split())
    return ALIAS.get(s, s)


def lijkt(a, b):
    a, b = norm(a), norm(b)
    if not a or not b:
        return False
    return a == b or a in b or b in a


regels = []
for ln in BRON.read_text().splitlines():
    ln = ln.strip()
    if not ln or ln.startswith("#"):
        continue
    datum, tijd, thuis, uit, slug, zender = [p.strip() for p in ln.split("|")]
    aftrap = dt.datetime.fromisoformat(f"{datum} {tijd}").replace(tzinfo=NL)
    regels.append({"aftrap": aftrap, "thuis": thuis, "uit": uit, "slug": slug,
                   "tv": zender.replace(";", " en ")})

slugs = sorted({r["slug"] for r in regels})
fx = {}
for s in slugs:
    f = lk_api.fixtures(s) or {}
    rows = (f.get("upcoming") or []) + (f.get("recent") or [])
    fx[s] = rows
    print(f"{s}: {len(rows)} fixtures")

bestand = json.loads(DATA.read_text())
nieuw = wijzig = zelfde = mist = 0
niet_gematcht = []
gevonden = {}

for r in regels:
    kandidaten = []
    for g in fx.get(r["slug"], []):
        d = dt.datetime.fromisoformat(g["fixture"]["date"])
        if abs((d - r["aftrap"]).total_seconds()) > 45 * 60:
            continue
        if lijkt(r["thuis"], g["teams"]["home"]["name"]) and lijkt(r["uit"], g["teams"]["away"]["name"]):
            kandidaten.append(g)
    if not kandidaten:
        for g in fx.get(r["slug"], []):
            d = dt.datetime.fromisoformat(g["fixture"]["date"]).astimezone(NL)
            if d.date() != r["aftrap"].date():
                continue
            if lijkt(r["thuis"], g["teams"]["home"]["name"]) and lijkt(r["uit"], g["teams"]["away"]["name"]):
                print(f"  ? tijdverschil: gids {r['aftrap']:%H:%M}, onze API {d:%H:%M} "
                      f"({g['teams']['home']['name']} - {g['teams']['away']['name']})")
                kandidaten.append(g)
                break
    if not kandidaten:
        mist += 1
        niet_gematcht.append(f"{r['aftrap']:%d-%m %H:%M} {r['thuis']} - {r['uit']} ({r['slug']})")
        continue
    g = kandidaten[0]
    fid = str(g["fixture"]["id"])
    wed = f"{g['teams']['home']['name']} - {g['teams']['away']['name']}"
    gevonden[fid] = (g, r["slug"])
    oud = bestand.get(fid)
    if oud is None:
        bestand[fid] = {"wedstrijd": wed, "tv": r["tv"]}
        nieuw += 1
        print(f"  + {fid} {wed} -> {r['tv']}")
    elif oud.get("tv") != r["tv"]:
        print(f"  ~ {fid} {wed}: {oud.get('tv')!r} -> {r['tv']!r}")
        oud["tv"] = r["tv"]
        oud["wedstrijd"] = wed
        wijzig += 1
    else:
        zelfde += 1

print(f"\n{len(regels)} regels | {nieuw} nieuw | {wijzig} gewijzigd | {zelfde} ongewijzigd | {mist} niet gematcht")
# datum, aftrap, competitie en ploeg-id's: nodig voor het weekschema op /live-kijken en /zenders (2-1-2027, stond eerst los)
COMP = {"eerste-divisie": "Keuken Kampioen Divisie", "primeira-liga": "Liga Portugal", "jupiler-pro-league": "Jupiler Pro League", "fa-cup": "FA Cup", "efl-cup": "EFL Cup", "copa-del-rey": "Copa del Rey", "mls": "MLS"}


def vul_aan(e, g, slug):
    k = dt.datetime.fromisoformat(g["fixture"]["date"]).astimezone(NL)
    e.update(datum=f"{k:%Y-%m-%d}", aftrap=f"{k:%Y-%m-%dT%H:%M}", comp=COMP.get(slug) or slug.replace("-", " ").title(),
             bron=f"weekgids {BRON.stem} (Jasper)", teams=[g["teams"]["home"]["id"], g["teams"]["away"]["id"]])


for f, (g, slug) in gevonden.items():
    vul_aan(bestand[f], g, slug)
for n in niet_gematcht:
    print("  ! ", n)

if SCHRIJF:
    bak = HERE / "data" / f"tv_wedstrijden.backup-{dt.datetime.now():%Y%m%d-%H%M%S}.json"
    shutil.copy(DATA, bak)
    DATA.write_text(json.dumps(bestand, ensure_ascii=False, indent=1))
    print(f"geschreven: {DATA} (back-up {bak.name})")
else:
    print("(proef, niets geschreven; voeg --schrijf toe)")
