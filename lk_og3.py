# -*- coding: utf-8 -*-
"""Deelafbeeldingen live kijken, ontwerp 3 (27-12-2026): zelfde stijl als de voorbeschouwingen, uit deelkaart/ontwerp.py
(kopie van ~/bet-experts/deelkaarten, bijwerken met verspreid.py daar; nooit hier aanpassen).
  wedstrijd(ctx, cfg) -> webp-bytes      clubs, zender of bookmaker en aftrap (lk_og.make)
  hub(info)           -> webp-bytes      speelronde op tv (speelronde.py, info = og_info(h))
Heeft Python 3.12 nodig. Bij een fout vallen lk_og.make en speelronde.py terug op het vorige ontwerp."""
import base64, io, os, re, shutil, sys, tempfile
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(BASE, "deelkaart"))
ZENDERS = os.path.join(BASE, "assets", "zenders")
import ontwerp as O

def _maak(body):
    from playwright.sync_api import sync_playwright
    tmp = tempfile.mkdtemp(prefix="lk3-"); uit = os.path.join(tmp, "kaart.webp"); vlag = ["--font-render-hinting=none"]
    try:
        with sync_playwright() as pw:
            try: b = pw.chromium.launch(args=vlag)
            except Exception: b = pw.chromium.launch(channel="chrome", args=vlag)     # op de Mac
            O.maak(body, uit, b); b.close()
        return open(uit, "rb").read()
    finally: shutil.rmtree(tmp, ignore_errors=True)
def _uri(im):
    if im is None: return ""
    k = im.getchannel("A").point(lambda v: 255 if v > 12 else 0).getbbox(); im = im.crop(k) if k else im; u = io.BytesIO(); im.save(u, "PNG"); return "data:image/png;base64," + base64.b64encode(u.getvalue()).decode()

def wedstrijd(ctx, cfg):
    import lk_og2
    if lk_og2.DIR not in sys.path: sys.path.append(lk_og2.DIR)                        # banner.py (korte namen)
    tmp = tempfile.mkdtemp(prefix="lk3-")
    try: d = lk_og2.gegevens(ctx, cfg, tmp)
    finally: shutil.rmtree(tmp, ignore_errors=True)
    T = "https://media.api-sports.io/football/teams/%s.png"; lid = cfg.get("league_id") or ((ctx.get("fx") or {}).get("league") or {}).get("id") or ctx.get("league_id")
    zl = d["zender_logo"]; boven = {"LIVE OP TV": "Live op tv", "GRATIS LIVESTREAM": "Gratis livestream", "NIET LIVE OP TV": "Niet live op tv"}[d["eyebrow"]]
    if not zl and d["eyebrow"] == "GRATIS LIVESTREAM":
        p = os.path.join(ZENDERS, re.sub(r"[^a-z0-9]", "", d["zender_tekst"].lower()) + ".webp"); zl = p if os.path.exists(p) and not p.endswith("711.webp") else None    # 711 is wit op wit
    dt = ctx["dt"]
    return _maak(O.kijken({"h": ctx["homeN"], "a": ctx["awayN"], "hi": ctx.get("homeId"), "ai": ctx.get("awayId"), "hl": T % ctx["homeId"], "al": T % ctx["awayId"],
        "cl": f"https://media.api-sports.io/football/leagues/{lid}.png" if lid else None, "comp": d["comp"], "wanneer": O.wanneer(dt, False), "boven": boven, "zender": O.knip(zl) if zl else "",
        "kanaal": d["kanaal"] if zl else "", "zendertekst": d["zender_tekst"], "tijd": d["tijd"], "voet": d["badge"].replace("● ", "")}))

def _zenders(tv):
    """["Viaplay", "Viaplay TV", "Viaplay en Prime Video"] -> ["Viaplay", "Prime Video"]: elk merk een keer"""
    return list(dict.fromkeys(re.sub(r"\s+TV$", "", x.strip()) for t in tv for x in re.split(r" en | & |, ", t) if x.strip()))

def hub(info):
    en = lambda L: ", ".join(L[:-1]) + " en " + L[-1] if len(L) > 1 else "".join(L)
    ronde = (re.findall(r"SPEELRONDE \d+", info.get("eyebrow", "")) or [""])[0].capitalize(); per = info.get("pill", "").lower().replace(" t/m ", " t/m ")
    if info.get("dagen"):
        rijen = [(dag[:1].upper() + dag[1:], ", ".join(t.replace("–", "-") for t in tijden)) for dag, tijden in info["dagen"]]; onder = ("Livestream via" if info.get("live_label") else "Live op", info.get("live_op", "").replace(" & ", " en "))
    else:
        tv = [t for t, _ in info.get("chips", []) if not t.endswith(" livestream")]; st = [t[:-11] for t, _ in info.get("chips", []) if t.endswith(" livestream")]
        rijen = ([("Wedstrijden", str(info["aantal"]))] if info.get("aantal") else []) + ([("Eerste aftrap", info["eerste"])] if info.get("eerste") else []) + ([("Livestream", en(st[:2]))] if st else []); onder = ("Live op", en(_zenders(tv)[:4])) if tv else ("Livestream via", en(st[:3]))
    return _maak(O.tegel({"naam": f"{info['comp']} op tv", "sub": " · ".join(x for x in (ronde, per) if x), "rijen": rijen, "logo": _uri(info.get("logo")), "onder": onder, "voet": "bet-experts.nl/live-kijken"}))
