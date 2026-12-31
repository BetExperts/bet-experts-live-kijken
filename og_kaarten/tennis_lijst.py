"""Deelkaart voor tenniswedtips (1200x630) met landenvlaggen (bewust geen spelersfoto's: er staan odds op). Ontwerp: ~/bet-experts/deelkaarten/ontwerp.py (lijst).
KAART in specials/<module>.py: {merk (bestand in og_kaarten), titel, sub, merk_donker, samen, sport (standaard tennis), rijen [((land, land), tip, onder, odd[, bookmaker-id])]}, BOOKMAKER.
  ../superodd-agent/.venv/bin/python og_kaarten/tennis_lijst.py <module> [uit.webp]"""
import importlib, pathlib, sys
HIER = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HIER.parent.parent / "deelkaarten"), str(HIER.parent / "specials")]
import ontwerp as O
M = importlib.import_module(sys.argv[1]); K = M.KAART
OUT = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else HIER.parent / "og" / "nieuws" / f"nieuws-{M.SLUG}.webp")
vlag = lambda c: f"https://media.api-sports.io/flags/{c}.svg"
# 31-12: ontwerp.py regelt het donkere logovlak (merk_donker), de combi-odd (samen) en het sportmotief zelf; een rij mag een eigen bookmaker-id als vijfde waarde hebben
body = O.lijst({"merk": (HIER / K["merk"]).as_uri(), "titel": K["titel"], "sub": K["sub"], "samen": K.get("samen", ""), "sport": K.get("sport", "tennis"), "merk_donker": K.get("merk_donker"),
                "rijen": [([vlag(x) for x in r[0]], r[1], r[2], r[3], r[4] if len(r) > 4 else M.BOOKMAKER) for r in K["rijen"]]})
O.maak(body, OUT)
print(OUT, f"{OUT.stat().st_size // 1024} KB")
