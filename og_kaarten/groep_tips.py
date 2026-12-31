"""Staande deelkaart (1080x1350) voor de Telegram-groep met de tips uit een of twee artikelen, in dezelfde standaard als de scanner- en live-kaart (31-12-2026).
  ../superodd-agent/.venv/bin/python og_kaarten/groep_tips.py <naam> "Titel" "Onderregel" "hoek rechtsboven" <module> [module]   -> og/nieuws/nieuws-<naam>.webp
Modules als bij nhl_top3.py (TOP3, OG_LIGA, OG_EXTRA, OG_NOOT, BOOKMAKER)."""
import importlib, pathlib, sys
HIER = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HIER.parent.parent / "deelkaarten"), str(HIER.parent / "specials")]
import ontwerp as O
naam, titel, sub, hoek, *mods = sys.argv[1:]; G = []
for m in mods:
    M = importlib.import_module(m); L = getattr(M, "OG_LIGA", "nhl"); NOOT = getattr(M, "OG_NOOT", {}); logo = lambda c: (HIER / f"{L}-{c}.png").as_uri(); E = getattr(M, "OG_EXTRA", ("", ""))
    G.append({"merk": logo(L), "kop": L.upper(), "samen": E[1] if len(M.TOP3) > 1 else "", "rijen": [([logo(ha), logo(ua)], tip, f"{h} – {u}, {tijd} uur" + (f". {NOOT[i]}" if i in NOOT else ""), odd, getattr(M, "BOOKMAKER", "")) for i, (tijd, h, ha, u, ua, tip, odd, _) in enumerate(M.TOP3, 1)]})
uit = HIER.parent / "og/nieuws" / f"nieuws-{naam}.webp"; O.maak(O.lijst_staand({"titel": titel, "sub": sub, "hoek": hoek, "groepen": G}), uit); print(uit)
