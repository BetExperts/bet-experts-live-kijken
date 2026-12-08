# -*- coding: utf-8 -*-
"""Zet de exacte zender uit data/tv_wedstrijden.json in state/live-kijken.json (veld tv_sig).

Waarom dit nodig is (8-12-2026): de live-kijken-hub leest per wedstrijd data-tv, en die zet
cloudflare-live-kijken-zenders-worker.js op basis van tv_sig uit state/live-kijken.json (van GitHub raw).
Webflow zelf zet geen data-tv op de .lk-data-elementen, dus het CMS-veld 'tv-zender' bereikt de hub NIET.
Staat er een artikel eerder dan het tv-schema, dan blijft tv_sig op de competitiezender ('Ziggo Sport')
staan en toont de hub nooit 'Ziggo Sport 6'. Dit script trekt beide weer gelijk.

  python3 tools/tv_sig_bij.py            # proef
  python3 tools/tv_sig_bij.py --schrijf  # schrijven (maakt een back-up)
Daarna state/live-kijken.json committen en pushen; de Worker cachet hem 5 minuten.
Alleen wedstrijden die nog moeten beginnen; hub-items en concepten blijven ongemoeid.
"""
import json, shutil, sys, datetime as dt
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path("/Users/jaspervandenboogaard/bet-experts/live-kijken-agent")
sys.path.insert(0, str(HERE))
from lk_config import LEAGUES, tv_match, tv_for

STATE = HERE / "state" / "live-kijken.json"
NL = ZoneInfo("Europe/Amsterdam")
SCHRIJF = "--schrijf" in sys.argv
CFG = {l["worker_slug"]: l for l in LEAGUES}

st = json.loads(STATE.read_text())
vandaag = dt.datetime.now(NL).date()
gezet = gelijk = geen = oud = 0

for fid, e in st.items():
    if fid.startswith("hub:") or not isinstance(e, dict) or e.get("hub") or not e.get("tv_sig"):
        continue
    try:                                   # alleen wat nog komt (date = YYYY-MM-DD)
        if dt.date.fromisoformat(e.get("date", "")) < vandaag:
            oud += 1
            continue
    except ValueError:
        continue
    lg = CFG.get(e.get("league")) or {}
    zender = (tv_match(fid) or {}).get("tv") or lg.get("tv") or tv_for(lg.get("naam", ""))
    if not zender:
        geen += 1
        continue
    delen = e["tv_sig"].split("|")
    if delen[0] == zender:
        gelijk += 1
        continue
    print(f"  {str(e.get('slug'))[:46]:<48} {delen[0]!r} -> {zender!r}")
    delen[0] = zender
    e["tv_sig"] = "|".join(delen)
    gezet += 1

print(f"\n{gezet} bijgewerkt | {gelijk} stond al goed | {geen} geen zender bekend | {oud} wedstrijd voorbij")
if SCHRIJF and gezet:
    bak = STATE.with_name(f"live-kijken.backup-{dt.datetime.now():%Y%m%d-%H%M%S}.json")
    shutil.copy(STATE, bak)
    STATE.write_text(json.dumps(st, ensure_ascii=False, indent=2))
    print(f"geschreven: {STATE} (back-up {bak.name})")
elif not SCHRIJF:
    print("(proef, niets geschreven; voeg --schrijf toe)")
