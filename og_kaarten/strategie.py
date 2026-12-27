# -*- coding: utf-8 -*-
"""Deelkaarten (1200x630) voor de uitleg-/strategie-artikelen (specials/strategie_<key>.py).
Leest OG_KOP, OG_EYEBROW, OG_CHIPS, OG_MOTIEF en OG_DATA uit het artikelscript en schrijft og/nieuws/strategie-<key>.webp.
  ../superodd-agent/.venv/bin/python og_kaarten/strategie.py <key> [<key> ...]"""
import sys, pathlib, importlib, html
sys.path.insert(0, "/Users/jaspervandenboogaard/bet-experts/deelkaarten")
HIER = pathlib.Path(__file__).parent
sys.path.insert(0, str(HIER)); sys.path.insert(0, str(HIER.parent)); sys.path.insert(0, str(HIER.parent / "specials"))
import ontwerp as O
from playwright.sync_api import sync_playwright

UIT = HIER.parent / "og" / "nieuws"


def kaart_body(m, prefix):
    """27-12-2026: nieuw ontwerp (deelkaarten/ontwerp.py, functie gids). Geen BetCity op kaarten."""
    rijen = [d for d in m.OG_DATA if not str(d).lower().startswith("betcity")]
    return O.gids({"kop": m.OG_KOP, "sub": "\n".join(html.unescape(c) for c in m.OG_CHIPS[:2]), "rijen": [html.unescape(str(d)) for d in rijen], "staven": m.OG_MOTIEF == "reeks",
                   "voet": getattr(m, "OG_VOET", None) or ("bet-experts.nl/wedgids" if prefix in ("wedgids", "strategie") else "bet-experts.nl")})


def render(keys):
    return render_objs({k: importlib.import_module(f"strategie_{k}") for k in keys}, "strategie")


def render_objs(objs, prefix):
    """objs: {key: object met OG_KOP, OG_EYEBROW, OG_CHIPS, OG_MOTIEF, OG_DATA} -> og/nieuws/<prefix>-<key>.webp"""
    UIT.mkdir(parents=True, exist_ok=True); uit = {}; kerst, O.KERST = O.KERST, O.KERST and prefix == "nieuws"
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", args=["--font-render-hinting=none"])
        for key, m in objs.items(): uit[key] = UIT / f"{prefix}-{key}.webp"; O.maak(kaart_body(m, prefix), uit[key], b)
        b.close()
    O.KERST = kerst
    for k, v in uit.items(): print(k, v)
    return uit


if __name__ == "__main__":
    render(sys.argv[1:])
