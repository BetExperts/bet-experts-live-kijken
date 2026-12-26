# -*- coding: utf-8 -*-
"""Aangeleverd tv-schema -> data/tv_wedstrijden.json, gematcht op API-Football (ook Championship, League Two, Saudi Pro League).

  set -a; . ../superodd-agent/.env; set +a; python3 tools/tv_week_api.py data/tv_schema_week53.txt [--schrijf]
Regelformaat: datum|tijd|thuis|uit|competitie|zender1;zender2 (NL-tijd). Eén API-aanroep per speeldag.
"""
import datetime as dt, json, os, re, shutil, sys, unicodedata, urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo
H = Path(__file__).resolve().parent.parent; NL = ZoneInfo("Europe/Amsterdam"); DATA = H / "data" / "tv_wedstrijden.json"
LG = {"jupiler-pro-league": 144, "premier-league": 39, "primeira-liga": 94, "championship": 40, "league-one": 41, "league-two": 42, "saudi-pro-league": 307, "serie-a": 135, "la-liga": 140, "ligue-1": 61, "bundesliga": 78,
      "eredivisie": 88, "eerste-divisie": 89, "knvb-beker": 90, "champions-league": 2, "europa-league": 3, "conference-league": 848, "efl-cup": 48, "fa-cup": 45, "copa-del-rey": 143, "coppa-italia": 137, "2-bundesliga": 79, "dfb-pokal": 81}
NAAM = {"jupiler-pro-league": "Jupiler Pro League", "premier-league": "Premier League", "primeira-liga": "Liga Portugal", "championship": "EFL Championship", "league-one": "League One", "league-two": "League Two", "saudi-pro-league": "Saudi Pro League", "serie-a": "Serie A", "la-liga": "La Liga", "ligue-1": "Ligue 1", "bundesliga": "Bundesliga",
        "eredivisie": "Eredivisie", "eerste-divisie": "Keuken Kampioen Divisie", "knvb-beker": "KNVB Beker", "champions-league": "Champions League", "europa-league": "Europa League", "conference-league": "Conference League", "efl-cup": "EFL Cup", "fa-cup": "FA Cup", "copa-del-rey": "Copa del Rey", "coppa-italia": "Coppa Italia", "2-bundesliga": "2. Bundesliga", "dfb-pokal": "DFB-Pokal"}
WEG = {"fc", "sc", "cf", "ac", "as", "afc", "cd", "rc", "ssc", "ss", "us", "ogc", "sco", "ca", "ud", "al", "club", "city", "united", "utd", "town", "cp", "real", "de"}
def w(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return [x for x in re.sub(r"[^a-z0-9]+", " ", s).split()]
def gelijk(a, b):
    x, y = [i for i in w(a) if i not in WEG] or w(a), [i for i in w(b) if i not in WEG] or w(b)
    return any(i == j or (len(i) > 4 and len(j) > 4 and i[:5] == j[:5]) for i in x for j in y)
bron = Path([a for a in sys.argv[1:] if not a.startswith("--")][0]); R = [[p.strip() for p in l.split("|")] for l in bron.read_text().splitlines() if l.strip() and not l.startswith("#")]
FX = {}
for d in sorted({r[0] for r in R}):
    q = urllib.request.Request(f"https://v3.football.api-sports.io/fixtures?date={d}&timezone=Europe/Amsterdam", headers={"x-apisports-key": os.environ["APISPORTS_KEY"]})
    FX[d] = json.load(urllib.request.urlopen(q, timeout=40))["response"]
D = json.loads(DATA.read_text(encoding="utf-8")); n = g = z = 0; mis = []
for d, t, h, a, c, tv in R:
    k = [f for f in FX[d] if f["league"]["id"] == LG[c] and (gelijk(h, f["teams"]["home"]["name"]) and gelijk(a, f["teams"]["away"]["name"]))]
    if len(k) != 1: mis.append((d, t, h, a, c, [(f["teams"]["home"]["name"], f["teams"]["away"]["name"]) for f in FX[d] if f["league"]["id"] == LG[c]][:12])); continue
    f = k[0]; ko = dt.datetime.fromisoformat(f["fixture"]["date"]).astimezone(NL)
    if f"{ko:%H:%M}" != t: print(f"  ? tijd: gids {t}, API {ko:%H:%M}  {h} - {a}")
    e = {"wedstrijd": f"{f['teams']['home']['name']} - {f['teams']['away']['name']}", "tv": " en ".join(", ".join(tv.split(";")).rsplit(", ", 1)), "datum": d, "aftrap": f"{ko:%Y-%m-%dT%H:%M}", "comp": NAAM[c], "teams": [f["teams"]["home"]["id"], f["teams"]["away"]["id"]], "bron": f"weekgids {bron.stem} (Jasper)"}
    i = str(f["fixture"]["id"]); o = D.get(i)
    if o is None: n += 1
    elif o.get("tv") != e["tv"]: g += 1; print(f"  ~ {i} {e['wedstrijd']}: {o.get('tv')} -> {e['tv']}")
    else: z += 1
    D[i] = {**(o or {}), **e}
print(f"{len(R)} regels: {n} nieuw, {g} gewijzigd, {z} zelfde, {len(mis)} niet gevonden"); [print("  !", m) for m in mis]
for e in D.values():
    if isinstance(e, dict) and e.get("comp") in NAAM: e["comp"] = NAAM[e["comp"]]
if "--schrijf" in sys.argv:
    shutil.copy(DATA, H / "data" / f"tv_wedstrijden.backup-{dt.datetime.now():%Y%m%d-%H%M%S}.json"); DATA.write_text(json.dumps(D, ensure_ascii=False, indent=1), encoding="utf-8"); print("geschreven")
