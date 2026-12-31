"""Deelkaart 'NBA/NHL vannacht' (1200x630) met per tip beide teamlogo's, de tip, de wedstrijd met tijd en de odd.
Ontwerp: ~/bet-experts/deelkaarten/ontwerp.py (27-12-2026, het vorige staat in backups/deelkaarten-2026-12-27).
Data uit specials/<module>.py: TOP3 [(tijd, thuis, code, uit, code, tip, odd, kans)], OG_LIGA ("nhl"/"nba"), OG_EYEBROW_DATUM ("28 december"),
OG_KOP (optioneel), OG_NOOT {nummer: "Alleen als Wembanyama speelt"} (optioneel), SLUG, BOOKMAKER (CMS-id of naam: icoon naast de odd).
  ../superodd-agent/.venv/bin/python og_kaarten/nhl_top3.py <module> [uit.webp] -> og/nieuws/nieuws-<slug>.webp"""
import html, importlib, pathlib, re, sys
HIER = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HIER.parent.parent / "deelkaarten"), str(HIER.parent / "specials")]
import ontwerp as O
M = importlib.import_module(sys.argv[1]); LIGA = getattr(M, "OG_LIGA", "nhl"); NOOT = getattr(M, "OG_NOOT", {})
OUT = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else HIER.parent / "og" / "nieuws" / f"nieuws-{M.SLUG}.webp")
kaal = lambda t: html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t))).strip()
def logo(code):
    f = HIER / f"{LIGA}-{code}.png"
    if not f.exists(): sys.exit(f"logo ontbreekt: {f.name}")
    return f.as_uri()
n = len(M.TOP3); combi = 1.0
for t in M.TOP3: combi *= float(t[6].replace(",", "."))
E = getattr(M, "OG_EXTRA", ("", "")); combi = E[1] if "combi" in E[0].lower() else f"{combi:.2f}".replace(".", ",")      # de combi-odd uit het artikel gaat voor
rijen = [([logo(ha), logo(ua)], tip, f"{h} – {u}, {tijd} uur" + (f". {NOOT[i]}" if i in NOOT else ""), odd, getattr(M, "BOOKMAKER", "")) for i, (tijd, h, ha, u, ua, tip, odd, _) in enumerate(M.TOP3, 1)]
titel = kaal(getattr(M, "OG_KOP", f"{LIGA.upper()} vannacht: {n} wedtips"))
titel, _, rest = (x.strip() for x in titel.partition(":")); sub = ", ".join(x for x in (rest or (f"{n} wedtips" if n > 1 else "Wedtip met uitleg"), M.OG_EYEBROW_DATUM) if x)
O.maak(O.lijst({"kleur": {"nba": "#1D428A", "nhl": "#0B3C6F"}.get(LIGA, "#169A47"), "merk": (HIER / f"{LIGA}-{LIGA}.png").as_uri(), "titel": titel,
                "sport": LIGA, "samen": combi if n > 1 else "", "sub": sub, "voet": f"{n} wedtips met uitleg" if n > 1 else "Wedtip met uitleg", "rijen": rijen}), OUT)
print(OUT, f"{OUT.stat().st_size // 1024} KB")
