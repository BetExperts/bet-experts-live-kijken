# -*- coding: utf-8 -*-
"""Deelafbeeldingen (1200x630) en Instagram-verhalen (1080x1920) van Bet-Experts, ontwerp 27-12-2026 (akkoord Jasper: "perfect").
Elke wedstrijd in de kleuren van de twee clubs, gescheiden door de schuine vouw uit ons logo; groot en weinig tekst.
BRON: ~/bet-experts/deelkaarten/ontwerp.py. Kopieen in andere mappen en repo's komen van verspreid.py: daar nooit los aanpassen.

  import ontwerp as O
  O.wedstrijd(d) O.tips(d) O.lijst(d) O.hoelaat(d) O.pagina(d) O.club(d)     deelafbeelding 1200x630
  O.s_wedstrijd(d) O.s_overzicht(d)                                         verhaal 1080x1920
  O.document(body) -> volledige HTML, openen vanuit de map met fonts.css     O.maak(body, "uit.webp") -> meteen een bestand

Regels: geen gloed, geen hoofdletterlabels, geen stip-labels, komma in odds, kleinste letter 19px (leesbaar op telefoon)."""
import datetime, html, json, os, re
from pathlib import Path
E = html.escape
HIER = Path(__file__).resolve().parent
ASSETS = HIER / "assets"
def kerst_actief(vandaag=None):
    """1 december t/m 6 januari: logo met kerstmuts. BX_KERST=1 of 0 forceert."""
    f = os.environ.get("BX_KERST", "").strip(); d = vandaag or datetime.date.today()
    return f == "1" if f in ("0", "1") else d.month == 12 or (d.month == 1 and d.day <= 6)
KERST = kerst_actief()
SVG = (ASSETS / "logo.svg").read_text(encoding="utf-8")
_st = lambda svg, h: svg.replace("<svg ", f'<svg style="height:{h}px;width:auto;display:block;flex:none" ', 1)
def LOGO(h):
    """logo op een donker vlak; in de kersttijd met muts (die steekt boven het woordmerk uit, dus het woordmerk blijft even groot)"""
    if not KERST: return _st(SVG, h)
    k = (ASSETS / "logo-kerst.svg").read_text(encoding="utf-8")
    return f'<span style="display:block;flex:none;height:{h}px;margin-top:-{round(h * .02)}px">{_st(k, round(h * 214 / 138)).replace("display:block", f"display:block;margin:-{round(h * 76 / 138)}px 0 0 -{round(h * 6 / 138)}px", 1)}</span>'
LOGO1 = lambda h, kleur="#fff": _st(re.sub(r"fill=\"(#169a47|#F5F9FA|url[^\"]+)\"", f'fill="{kleur}"', SVG), h)      # een kleur, voor op een clubkleur
MERK = re.sub(r'viewBox="[^"]+"', 'viewBox="0 0 122 138"', re.sub(r'<g fill="#F5F9FA">.*?</g>', "", SVG, flags=re.S))        # alleen de B
MERK1 = lambda kleur: re.sub(r'fill="[^"]+"', f'fill="{kleur}"', MERK)

# ------------------------------------------------------------------ kleur
INKT, WIT = (10, 16, 23), (255, 255, 255)
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
hx = lambda c: "#%02X%02X%02X" % tuple(round(x) for x in c)
meng = lambda a, b, t: tuple(x + (y - x) * t for x, y in zip(a, b))
def lum(c):
    v = [(x / 255 / 12.92 if x / 255 <= .03928 else ((x / 255 + .055) / 1.055) ** 2.4) for x in c]
    return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]
con = lambda a, b: (max(lum(a), lum(b)) + .05) / (min(lum(a), lum(b)) + .05)
def ver(a, b):
    r = (a[0] + b[0]) / 2; d = [x - y for x, y in zip(a, b)]
    return ((2 + r / 256) * d[0] ** 2 + 4 * d[1] ** 2 + (2 + (255 - r) / 256) * d[2] ** 2) ** .5
geel = lambda c: c[0] > 195 and c[1] > 125 and c[2] < 120                                             # geel blijft geel, met donkere letters
def veld(c, eis=3.7):
    """clubkleur zo donker dat grote witte letters goed leesbaar zijn; geel blijft zoals het is"""
    if geel(c): return meng(c, (228, 172, 20), .45) if c[1] > 225 else c                               # citroengeel iets warmer
    import colorsys
    h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in c))
    if s > .86 and .52 < h < .8: s = .74                                                               # fel blauw en paars iets rustiger
    x = tuple(v * 255 for v in colorsys.hls_to_rgb(h, l, s))
    while con(x, WIT) < eis and l > .05: l -= .01; x = tuple(v * 255 for v in colorsys.hls_to_rgb(h, l, s))
    return x
letter = lambda k: "#0A1017" if con(k, WIT) < 2.6 else "#fff"
try: KLEUR = json.loads((ASSETS / "clubkleuren.json").read_text(encoding="utf-8"))
except Exception: KLEUR = {}
VAST = {"34": "#2A2A2C", "47": "#132257", "50": "#6CABDD"}                       # alleen op de kaart anders dan op de site
_logo, _ruw, _dim, _byt, _groot = {}, {}, {}, {}, {}
def punten(logo):
    """pixels van een logo (klein), voor de kleur en het contrast"""
    if logo not in _logo:
        import hashlib, io, urllib.request
        from PIL import Image
        try:
            b = urllib.request.urlopen(urllib.request.Request(logo, headers={"User-Agent": "image-fetch/1.0"}), timeout=15).read() if logo.startswith("http") else (Path(logo) if logo.startswith("/") else ASSETS / logo).read_bytes()
            _byt[logo] = b; _ruw[logo] = hashlib.md5(b).hexdigest()[:10]; im = Image.open(io.BytesIO(b)).convert("RGBA"); im.thumbnail((90, 90)); _dim[logo] = im.size; _logo[logo] = [im.getpixel((x, y)) for y in range(im.height) for x in range(im.width)]
        except Exception: _logo[logo] = []
    return _logo[logo]
def uit_logo(logo):
    """clubkleur uit het logo zelf (zelfde rekenwijze als nieuws-ssr/clubkleur.py), voor clubs die nog niet in de lijst staan"""
    import colorsys
    vak, tot, zw = {}, 0, 0
    for r, g, b, a in punten(logo):
        if a < 230: continue
        tot += 1; h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        if v < .25: zw += 1; continue
        if s >= .35: vak.setdefault(int(h * 18 + .5) % 18, []).append((s * v, .3 if 20 / 360 < h < 56 / 360 and s < .72 else 1, r, g, b))
    if not vak or zw / max(1, tot) > .45: return "#25292E" if zw / max(1, tot) > .08 else "#4A5661"
    w = sorted(max(vak.values(), key=lambda w: sum(x[1] for x in w)), reverse=True); w = w[:max(1, len(w) // 2)]
    return hx(tuple(sorted(x[i] for x in w)[len(w) // 2] for i in (2, 3, 4)))
def clubkleur(team, logo="", kleur=None):
    k = kleur or VAST.get(str(team or "")) or KLEUR.get(str(team or "")) or (uit_logo(logo) if logo else "#33424E")
    return rgb(k if isinstance(k, str) else k[0])
def paar(h, a):
    """twee veldkleuren die van elkaar verschillen; botsen ze, dan krijgt de uitclub een donkere versie van de eigen kleur"""
    H, A = veld(h), veld(a)
    if ver(H, A) > 150: return H, A
    if geel(a): return H, (38, 43, 49)                                         # donker geel wordt modderig: dan antraciet
    if lum(A) > .03: return H, meng(A, INKT, .62)
    return (H, (66, 78, 90)) if lum(H) < .05 else (H, meng(A, INKT, .5))
# ------------------------------------------------------------------ hoort de naam bij het logo? Zo niet, dan komt er geen kaart (eis Jasper 27-12-2026)
try: NAMEN = json.loads((ASSETS / "clubnamen.json").read_text(encoding="utf-8"))          # team-id -> [naam in het CMS, naam bij API-Football, Nederlandse naam]
except Exception: NAMEN = {}
_KLEIN = set("fc cf sc ac afc cd ud sd ca rc kv ksc krc kaa sk fk nk if bk ssc as ss us sv vfl vfb tsv tsg de al el club the los la le jk ks mks 1 04 05 09".split())
_GEWOON = _KLEIN | set("united city town real sporting athletic atletico deportivo union racing dynamo dinamo rangers wanderers rovers county sport jong stade olympique borussia eintracht fortuna new saint st sint".split())
def _woorden(n):
    import unicodedata
    n = unicodedata.normalize("NFKD", str(n).translate(str.maketrans("øØıłŁđ", "oOilLd")))
    return re.findall(r"[a-z0-9]+", "".join(c for c in n if not unicodedata.combining(c)).lower())
def lijkt(a, b):
    """zijn dit twee schrijfwijzen van dezelfde club ("Man United" en "Manchester United", "PSG" en "Paris Saint Germain")"""
    A, B = _woorden(a), _woorden(b); jong = lambda n, T: bool(T) and (T[0] == "jong" or bool(re.search(r"\bU-?(19|20|21|23)\b", str(n)))); vrouw = lambda n: bool(re.search(r"\(V\)|\bW$|Women|Vrouwen", str(n)))
    if jong(a, A) != jong(b, B) or vrouw(a) != vrouw(b): return False
    if A == B: return True
    X, Y = ([x for x in T if x not in _GEWOON and len(x) > 1] for T in (A, B)); n = lambda x, y: min(len(x), len(y))
    if any(x == y or (n(x, y) > 2 and (x.startswith(y) or y.startswith(x))) or (n(x, y) > 4 and x[:4] == y[:4]) for x in X for y in Y): return True
    kort = lambda T: "".join(t[0] for t in T)
    if any(len("".join(p)) > 1 and "".join(p) in (kort(q), kort([t for t in q if t not in _KLEIN])) for p, q in ((A, B), (B, A))): return True
    return (not X or not Y) and bool(set(A) & set(B))
def controle(*clubs):
    """clubs = (team-id, logo, naam). Fout als het logo van een ander team is dan de naam."""
    for i, logo, naam in clubs:
        m = re.search(r"/teams/(\d+)\.png|clubs/(\d+)\.png", logo or ""); l = m and (m[1] or m[2]); i = str(i or "") or l
        if l and i and l != i: raise ValueError(f"logo {l} hoort niet bij team {i} ({naam})")
        if i and i in NAMEN and not any(lijkt(naam, x) for x in NAMEN[i]): raise ValueError(f"naam '{naam}' hoort niet bij team {i} ({NAMEN[i][0]})")
def kl(d):
    controle((d.get("hi"), d["hl"], d["h"]), (d.get("ai"), d["al"], d["a"]))
    return paar(clubkleur(d.get("hi"), bron(d["hl"]), d.get("kh")), clubkleur(d.get("ai"), bron(d["al"]), d.get("ka")))
def rand(logo, k):
    """valt het logo weg tegen het vlak: een logo van een kleur wordt helemaal wit (Liverpool, Forest), een ander logo krijgt een dunne witte rand"""
    P = [p[:3] for p in punten(logo) if p[3] > 140]; n = len(P)
    if not n: return ""
    weg, zwak = sum(con(p, k) < 1.75 for p in P) / n, sum(con(p, k) < 3 for p in P) / n; m = tuple(sorted(p[i] for p in P)[n // 2] for i in (0, 1, 2))
    een = sum(ver(p, m) < 150 for p in P) / n                                    # deel van het logo in dezelfde kleur
    if een > .78 and con(m, k) < (3.7 if een > .92 else 3): return " zw" if con(k, WIT) < 2.6 else " wt"
    return " om" if weg > .33 or zwak > .8 else ""
ZELFDE = {"21939": "201", "21940": "207", "8211": "1118"}                       # vrouwen- en jeugdploegen zonder eigen logo bij API-Football
LEEG = ("a3208b6176", "68ac0d5773", "fbe651acfa")                              # md5 van de plaatshouders van API-Football ("image not available", "official logo soon")
def bron(logo):
    """het logo dat we echt gebruiken: eigen bestand in assets/clubs, logo van de hoofdploeg, of "" als er geen (goed) logo is"""
    logo = re.sub(r"/teams/(\d+)\.png", lambda m: f"/teams/{ZELFDE.get(m[1], m[1])}.png", logo or ""); m = re.search(r"/teams/(\d+)\.png", logo)
    if m and (ASSETS / "clubs" / f"{m[1]}.png").exists(): logo = f"clubs/{m[1]}.png"
    return logo if logo and any(p[3] > 60 for p in punten(logo)) and _ruw.get(logo) not in LEEG else ""
def groter(logo, zacht=False):
    """De logo's zijn 150x150 en worden groot getoond. Hier 4x vergroot met gladde randen in plaats van blokjes; zacht = de schim op de achtergrond, licht vervaagd."""
    if not punten(logo) or not _byt.get(logo): return logo
    if (logo, zacht) not in _groot:
        import base64, io
        from PIL import Image, ImageFilter
        im = Image.open(io.BytesIO(_byt[logo])).convert("RGBA"); m = max(im.size); f = max(1, round(600 / m))
        if f > 1:
            im = im.resize((im.width * f, im.height * f), Image.BICUBIC).convert("RGBa").filter(ImageFilter.GaussianBlur(f * .42)).convert("RGBA"); a = im.getchannel("A").point(lambda v: max(0, min(255, round((v - 128) * 2.1 + 128))))
            im = im.convert("RGB").filter(ImageFilter.UnsharpMask(f * .8, 170, 2)); im.putalpha(a)
        if zacht: im.thumbnail((520, 520), Image.LANCZOS); q = Image.new("RGBA", (im.width + 24, im.height + 24)); q.paste(im, (12, 12)); im = q.convert("RGBa").filter(ImageFilter.GaussianBlur(2.6)).convert("RGBA")
        u = io.BytesIO(); im.save(u, "PNG"); _groot[logo, zacht] = "data:image/png;base64," + base64.b64encode(u.getvalue()).decode()
    return _groot[logo, zacht]
def vlag(logo):
    """een rechthoekig beeld (landenvlag) is te hard als schim op de achtergrond"""
    P = punten(logo) if logo else []; b = _dim.get(logo, (1, 1))[0]; V = [(i % b, i // b) for i, p in enumerate(P) if p[3] > 200]
    if not V: return False
    x, y = [v[0] for v in V], [v[1] for v in V]; return len(V) / ((max(x) - min(x) + 1) * (max(y) - min(y) + 1)) > .97
def beeld(logo, naam, maat, k=None, stijl=""):
    """het clublogo; is er geen, dan een wit schild met de eerste letters"""
    logo = bron(logo)
    if not logo:
        w = [x for x in re.findall(r"[^\W\d_]+", naam) if x.lower() not in ("fc", "cf", "sc", "ac", "afc", "de", "al")] or re.findall(r"\w+", naam) or ["?"]; t = ("".join(x[0] for x in w[:3]) if len(w) > 1 else w[0][:2]).upper(); kleur = hx(k) if k and con(k, WIT) > 2.6 else "#0A1017"
        return f'<svg viewBox="0 0 100 112" style="flex:none;width:{maat}px;height:{maat}px;{stijl}"><path d="M50 4 92 16v42c0 26-18 42-42 50C26 100 8 84 8 58V16z" fill="#fff"/><text x="50" y="66" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="{30 if len(t) > 2 else 40}" fill="{kleur}">{E(t)}</text></svg>'
    return f'<img class="schild{rand(logo, k) if k else ""}" src="{groter(logo) if maat > 100 else E(logo)}" style="flex:none;width:{maat}px;height:{maat}px;{stijl}">'
nl = lambda s: re.sub(r"(\d)\.(?!\d{3}(?!\d))(\d)", r"\1,\2", str(s))          # 2.05 -> 2,05 maar 1.000 blijft 1.000
DAGEN = "maandag dinsdag woensdag donderdag vrijdag zaterdag zondag".split()
MAANDEN = "januari februari maart april mei juni juli augustus september oktober november december".split()
def wanneer(t, tijd=True):
    """'zo 27 december, 17:30' (t in Nederlandse tijd)"""
    return f"{DAGEN[t.weekday()][:2]} {t.day} {MAANDEN[t.month - 1]}" + (f", {t:%H:%M}" if tijd else "")
dag = lambda t: f"{DAGEN[t.weekday()].capitalize()} {t.day} {MAANDEN[t.month - 1]}"
def tip_nl(t):
    """'Leeds United - Minder dan 1.5 doelpunten' -> 'Leeds United minder dan 1,5 doelpunten'"""
    t = re.sub(r"^([^|]+?) - (Meer|Minder|Scoort)", lambda m: f"{m[1]} {m[2].lower()}", str(t).strip())
    return nl(re.sub(r"\s*\|\s*NEE$", ": nee", t, flags=re.I))

CSS = """@import url('fonts.css');
*{box-sizing:border-box;margin:0;padding:0}body{background:#0A1017;font-family:'Plus Jakarta Sans',sans-serif;color:#fff;-webkit-font-smoothing:antialiased}
.k{position:relative;overflow:hidden;background:#0A1017;text-rendering:geometricPrecision}.a{position:absolute}
.f{position:absolute;inset:0;overflow:hidden}.f .gr{position:absolute;filter:grayscale(1) blur(1.5px);opacity:.065;mix-blend-mode:luminosity}
.p{font-family:'Poppins';font-weight:700}.fit{padding-bottom:.14em}.cl{display:flex;align-items:center;justify-content:center;background:#fff;border-radius:16px}.cl img{object-fit:contain}
.schild{object-fit:contain;filter:drop-shadow(0 14px 26px rgba(0,0,0,.34))}
.wt{filter:brightness(0) invert(1) drop-shadow(0 14px 26px rgba(0,0,0,.22))}.zw{filter:brightness(0)}
.om{filter:drop-shadow(2.5px 0 0 #fff) drop-shadow(-2.5px 0 0 #fff) drop-shadow(0 2.5px 0 #fff) drop-shadow(0 -2.5px 0 #fff) drop-shadow(0 10px 18px rgba(0,0,0,.3))}
"""
# .fit krimpt tot het past; data-h = hoogste hoogte; data-twee = onder deze lettergrootte liever twee regels
FIT = """document.querySelectorAll('.fit[data-een]').forEach(el=>{var m=+el.dataset.een,s=parseFloat(getComputedStyle(el).fontSize),b=s;el.style.whiteSpace='nowrap';while(el.scrollWidth>el.clientWidth&&s>m){s-=1;el.style.fontSize=s+'px'}el.dataset.rij=s;if(el.scrollWidth>el.clientWidth){el.style.whiteSpace='';el.style.fontSize=b+'px'}});
var ee=[].slice.call(document.querySelectorAll('.fit[data-een]')).filter(function(e){return e.style.whiteSpace=='nowrap'}),mn=Math.min.apply(0,ee.map(function(e){return +e.dataset.rij}));ee.forEach(function(e){e.style.fontSize=mn+'px'});
document.querySelectorAll('.fit').forEach(el=>{var s=parseFloat(getComputedStyle(el).fontSize),b=s,t=+el.dataset.twee||0,past=function(){return el.scrollWidth<=el.clientWidth&&(!el.dataset.h||el.scrollHeight<=+el.dataset.h+s*.14)};
while(!past()&&s>19){s-=1;el.style.fontSize=s+'px';if(t&&s<t&&/[ -]/.test(el.textContent.trim())){t=0;s=Math.round(b*.9);el.style.cssText+=';white-space:normal;text-wrap:balance;font-size:'+s+'px';el.dataset.h=el.dataset.h2||110}}})"""
KSA = "Wat kost gokken jou? Stop op tijd. 18+"
ODD = "Odds kunnen wijzigen. "

def vlak(kleur, logo, vorm, gr):
    logo = bron(logo); logo = "" if vlag(logo) else logo; boven, onder = hx(meng(kleur, WIT, .07)), hx(meng(kleur, INKT, .20))
    g = f'<img class="gr" src="{groter(logo, True)}" style="{gr}">' if logo else ""
    return f'<div class="f" style="clip-path:polygon({vorm});background:linear-gradient(180deg,{boven},{onder})">{g}</div>'

def balk(tekst, voor="", h=92, top=538):
    return f'''<div class="a" style="left:0;right:0;top:{top}px;height:{h}px;background:#0A1017;display:flex;align-items:center;padding:0 48px;gap:26px">{LOGO(36)}
    <span style="width:1px;height:30px;background:rgba(255,255,255,.22)"></span><span style="font-weight:600;font-size:25px;white-space:nowrap">{E(tekst)}</span>
    <span style="margin-left:auto;font-weight:600;font-size:19px;color:#A9B7C2;white-space:nowrap">{voor}{KSA}</span></div>'''

def clogo(logo, vak, maat, stijl=""):
    """competitielogo op een wit vakje; staat het klein in een leeg beeld (Egypte), dan wordt het vergroot"""
    P = punten(logo); b, h = _dim.get(logo, (1, 1)); m = ""; V = [(i % b, i // b) for i, p in enumerate(P) if p[3] > 60 and min(p[:3]) < 235]
    if V:
        x, y = [v[0] for v in V], [v[1] for v in V]; g = max(b, h); f = min(2.8, g * .98 / (max(max(x) - min(x), max(y) - min(y)) + 1))
        if f > 1.12: m = f";transform:scale({f:.2f}) translate({50 * (b - min(x) - max(x) - 1) / g:.1f}%,{50 * (h - min(y) - max(y) - 1) / g:.1f}%)"
    return f'<span class="cl" style="flex:none;overflow:hidden;width:{vak}px;height:{vak}px;{stijl}"><img src="{E(logo)}" style="width:{maat}px;height:{maat}px{m}"></span>'

def kop(d, top=34, H=INKT, A=INKT):
    c = clogo(d["cl"], 54, 42) if d.get("cl") else f'<img src="{E(d["logo"])}" style="height:46px">' if d.get("logo") else ""
    return f'''<div class="a" style="left:48px;right:48px;top:{top}px;display:flex;align-items:center;justify-content:space-between;font-weight:700;font-size:27px">
    <span style="display:flex;align-items:center;gap:16px;color:{letter(H)}">{c}{E(d.get("comp") or "")}</span><span style="color:{letter(A)}">{E(d.get("wanneer") or "")}</span></div>'''

try: BMK = json.loads((ASSETS / "bookmakers.json").read_text(encoding="utf-8"))            # naam, CMS-id of optie-id (veld bookmaker-wedtip-1..4) -> assets/icoon/<x>.png
except Exception: BMK = {}
def merk(x):
    """"Bet365", "888-sport" of een id uit het CMS -> sleutel van het vierkante icoon, of "" """
    x = str(x or "").strip(); return BMK.get(x) or BMK.get(x.lower()) or ""
def oddvak(o, h, breed=0, bm=""):
    """de odd zoals op de site: vierkant bookmakericoon en odd samen in een donker vak met dun randje (Jasper 28-12-2026, in plaats van het groene vak).
    bm = naam of id van de bookmaker; zonder bookmaker alleen de odd. In een lijst zijn alle vakken even breed."""
    t = nl(o); f = round(h * .47); ic = round(h * .7); src = icoon(merk(bm)) if merk(bm) else ""; w = max(breed, round(f * .62 * len(t) + h * .5) + (ic + round(h * .06) if src else 0))
    im = f'<img src="{src}" style="flex:none;width:{ic}px;height:{ic}px;border-radius:{round(ic * .24)}px">' if src else ""
    return f'''<span style="flex:none;display:flex;align-items:center;justify-content:{"space-between" if src else "center"};width:{w}px;height:{h}px;padding:0 {round(h * .24)}px 0 {round(h * (.13 if src else .24))}px;border:2px solid rgba(255,255,255,.24);border-radius:{round(h * .27)}px;background:rgba(255,255,255,.07)">{im}<b class="p" style="font-size:{f}px;line-height:1;letter-spacing:-.4px;color:#fff;font-variant-numeric:tabular-nums">{E(t)}</b></span>'''
def oddbreed(h, odds, bms):
    """een breedte voor alle vakken in een lijst"""
    return round(h * .47 * .62 * max(len(nl(o)) for o in odds) + h * .5) + (round(h * .7) + round(h * .06) if any(merk(b) for b in bms) else 0)

# ------------------------------------------------------------------ voorbeschouwing
def wedstrijd(d):
    H, A = kl(d)
    club = lambda x, logo, naam, k: f'''<div class="a" style="left:{x}px;top:118px;width:440px;display:flex;flex-direction:column;align-items:center">
      {beeld(logo, naam, 250, k)}<div class="p fit" style="width:412px;margin-top:24px;font-size:52px;line-height:1.1;text-align:center;white-space:nowrap;overflow:hidden;color:{letter(k)}" data-twee="41" data-h2="106">{E(naam)}</div></div>'''
    mid = (f'<span style="font-weight:600;font-size:22px;color:#C9D3DB">Onze voorspelling</span><span class="p" style="font-size:88px;line-height:1.12;letter-spacing:-1px">{d["hs"]}<i style="font-style:normal;color:#4CC97A;margin:0 12px">-</i>{d["as"]}</span>' if d.get("hs") is not None and d.get("as") is not None
           else f'<span style="font-weight:600;font-size:22px;color:#C9D3DB">Aftrap</span><span class="p" style="font-size:72px;line-height:1.2">{E(d.get("tijd") or "")}</span>')
    return f'''<div class="k" style="width:1200px;height:630px">
    {vlak(H, d["hl"], "0 0,672px 0,528px 540px,0 540px", "width:820px;left:-250px;top:-150px")}{vlak(A, d["al"], "672px 0,1200px 0,1200px 540px,528px 540px", "width:820px;right:-250px;top:-150px")}
    <div class="f" style="clip-path:polygon(669px 0,675px 0,531px 540px,525px 540px);background:#0A1017"></div>
    {kop(d, 34, H, A)}{club(24, d["hl"], d["h"], H)}{club(736, d["al"], d["a"], A)}
    <div class="a" style="left:478px;top:176px;width:244px;height:176px;border-radius:26px;background:#0A1017;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px">
      {mid}</div>
    {balk(d.get("voet") or "Voorspelling, wedtips en odds")}</div>'''

# ------------------------------------------------------------------ wedtips bij een duel
def tips(d):
    H, A = kl(d); T = d["tips"][:4]; n = len(T); hg = {1: 190, 2: 118, 3: 84, 4: 66}[n]; fs = {1: 56, 2: 41, 3: 34, 4: 28}[n]; q = {1: 124, 2: 92, 3: 70, 4: 56}[n]; T = [(*t, "")[:3] for t in T]; br = oddbreed(q, [t[1] for t in T], [t[2] for t in T])   # (tip, odd, bookmaker)
    rij = "".join(f'''<div style="display:flex;align-items:center;gap:26px;height:{hg}px;{"border-top:1px solid rgba(255,255,255,.14)" if i else ""}"><span class="p fit" data-een="{round(fs * .8)}" data-h="{hg - 10}" style="flex:1;min-width:0;font-size:{fs}px;line-height:1.16;font-weight:600;text-wrap:balance">{E(tip_nl(t))}</span>
      {oddvak(o, q, br, m)}</div>''' for i, (t, o, m) in enumerate(T))
    club = lambda k, logo, naam, r: f'''<div class="a" style="{'right' if r else 'left'}:48px;top:104px;width:500px;display:flex;align-items:center;gap:22px;{'flex-direction:row-reverse;text-align:right' if r else ''}">
      {beeld(logo, naam, 122, k)}<div class="p fit" style="flex:1;min-width:0;font-size:42px;line-height:1.12;overflow:hidden;color:{letter(k)}" data-h="104">{E(naam)}</div></div>'''
    return f'''<div class="k" style="width:1200px;height:630px">
    {vlak(H, d["hl"], "0 0,634px 0,566px 256px,0 256px", "width:620px;left:-190px;top:-190px")}{vlak(A, d["al"], "634px 0,1200px 0,1200px 256px,566px 256px", "width:620px;right:-190px;top:-190px")}
    <div class="f" style="clip-path:polygon(631px 0,637px 0,569px 256px,563px 256px);background:#0A1017"></div>{kop(d, 26, H, A)}
    {club(H, d["hl"], d["h"], 0)}{club(A, d["al"], d["a"], 1)}
    <div class="a" style="left:48px;right:48px;top:256px;height:282px;display:flex;flex-direction:column;justify-content:center">{rij}</div>
    {balk("Onze wedtip" if n == 1 else f"Onze {n} wedtips", ODD)}</div>'''

# ------------------------------------------------------------------ lijst met tips (NBA, tennis, darts)
def lijst(d):
    R = [(*r, "")[:5] for r in d["rijen"][:4]]; hg = {1: 150, 2: 128, 3: 98, 4: 76}[len(R)]; q = {1: 96, 2: 90, 3: 72, 4: 58}[len(R)]; br = oddbreed(q, [r[3] for r in R], [r[4] for r in R])   # rij = (logo's, tip, onder, odd, bookmaker)
    rij = "".join(f'''<div style="display:flex;align-items:center;gap:22px;height:{hg}px;border-top:1px solid rgba(255,255,255,.14)">
      <span style="display:flex;flex:none;gap:10px">{"".join(f'<span class="cl" style="width:66px;height:66px"><img src="{E(x)}" style="width:52px;height:52px"></span>' for x in r[0])}</span>
      <span style="flex:1;min-width:0"><b class="p fit" style="display:block;font-size:34px;line-height:1.2;white-space:nowrap;overflow:hidden">{E(nl(r[1]))}</b><span style="font-weight:600;font-size:21px;color:#A9B7C2">{E(r[2])}</span></span>
      {oddvak(r[3], q, br, r[4])}</div>''' for r in R)
    return f'''<div class="k" style="width:1200px;height:630px"><div class="f" style="clip-path:polygon(0 0,1200px 0,1200px 150px,0 236px);background:linear-gradient(180deg,{hx(meng(rgb(d["kleur"]), WIT, .05))},{hx(meng(rgb(d["kleur"]), INKT, .2))})"></div>
    <div class="a" style="left:48px;right:48px;top:34px;display:flex;align-items:center;gap:26px"><span class="cl" style="flex:none;width:112px;height:112px;border-radius:26px"><img src="{E(d["merk"])}" style="width:84px;height:84px"></span>
      <span><span class="p" style="display:block;font-size:58px;line-height:1.1;letter-spacing:-.5px">{E(d["titel"])}</span><span style="font-weight:600;font-size:27px;color:rgba(255,255,255,.88)">{E(d["sub"])}</span></span></div>
    <div class="a" style="left:48px;right:48px;top:{538 - hg * len(R) - 8}px">{rij}</div>{balk(d["voet"], ODD)}</div>'''

# ------------------------------------------------------------------ artikel met een kerngetal en drie feiten (KAART-dict uit live-kijken-agent/specials)
def feiten(d):
    """kop (mag <br>/<em>), eyebrow, stand, gap (het getal), gap_label, gap_sub, regels [(naam, waarde, toelichting, bookmaker)], logo, kleur 'groen' of leeg (= rood, een tekort)"""
    schoon = lambda t: E(html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<br\s*/?>", " ", str(t)))).strip())
    G = (22, 154, 71) if d.get("kleur", "groen") == "groen" else (196, 32, 46); R = [(*r, "")[:4] for r in d["regels"][:4]]; hg = {1: 128, 2: 118, 3: 92, 4: 72}[len(R)]
    def waarde(b, bm):                                                                                    # "Gawlas +2,5 sets 1,66" -> tekst en de odd in een vak
        m = re.match(r"(.*\S)\s+@?(\d{1,2}[.,]\d\d)$", b)
        if m and not re.search(r"\d[.,]\d\d\s*[–-]$", m[1]): return f'<span class="p" style="flex:none;font-size:28px;font-weight:600;white-space:nowrap">{nl(m[1])}</span>{oddvak(m[2], 62, 0, bm)}'
        return f'<span class="p" style="flex:none;font-size:{36 if len(b) < 14 else 30}px;color:#4CC97A;white-space:nowrap">{nl(b)}</span>'
    sub = " · ".join(dict.fromkeys(x for x in (schoon(d.get("eyebrow", "")), schoon(d.get("stand", ""))) if x))
    rij = "".join(f'''<div style="display:flex;align-items:center;gap:30px;height:{hg}px;border-top:1px solid rgba(255,255,255,.14)">
      <span style="flex:1;min-width:0"><b class="p fit" style="display:block;font-size:32px;line-height:1.2;white-space:nowrap;overflow:hidden">{nl(schoon(a))}</b>{f'<span class="fit" style="display:block;font-weight:600;font-size:21px;line-height:1.35;color:#A9B7C2;white-space:nowrap;overflow:hidden">{nl(schoon(c))}</span>' if c else ""}</span>
      {waarde(schoon(b), bm)}</div>''' for a, b, c, bm in R)
    logo = f'<img src="{E(d["logo"])}" style="flex:none;height:92px;max-width:150px;object-fit:contain">' if d.get("logo") else ""
    top = 538 - hg * len(R) - 8
    return f'''<div class="k" style="width:1200px;height:630px"><div class="f" style="clip-path:polygon(0 0,1200px 0,1200px {top - 78}px,0 {top - 10}px);background:linear-gradient(180deg,{hx(meng(G, WIT, .06))},{hx(meng(G, INKT, .22))})">{MERK1("#fff").replace("<svg ", '<svg class="a" style="right:300px;top:-240px;height:760px;width:auto;opacity:.07" ', 1)}</div>
    <div class="a" style="left:48px;right:48px;top:0;height:{top - 62}px;display:flex;align-items:center;gap:28px">{logo}
      <span style="flex:1;min-width:0"><span class="p" style="display:block;font-size:52px;line-height:1.08;letter-spacing:-.8px;text-wrap:balance">{schoon(d["kop"])}</span><span style="display:block;margin-top:10px;font-weight:600;font-size:25px;color:rgba(255,255,255,.92)">{sub}</span></span>
      <span style="flex:none;max-width:330px;text-align:right"><b class="p" style="display:block;font-size:{84 if len(schoon(d["gap"])) < 6 else 60}px;line-height:1;letter-spacing:-1.5px;white-space:nowrap">{nl(schoon(d["gap"]))}</b><span style="display:block;margin-top:8px;font-weight:600;font-size:23px;line-height:1.25;color:rgba(255,255,255,.92);text-wrap:balance">{schoon(d["gap_label"])}</span></span></div>
    <div class="a" style="left:48px;right:48px;top:{top}px">{rij}</div>{balk(d.get("voet") or schoon(d.get("kolom", "")) or "bet-experts.nl")}</div>'''

# ------------------------------------------------------------------ hoe laat speelt X tegen Y
def hoelaat(d):
    kant = lambda k, vorm: f'<div class="f" style="clip-path:polygon({vorm});background:linear-gradient(180deg,{hx(meng(veld(rgb(k)), WIT, .06))},{hx(meng(veld(rgb(k)), INKT, .22))})"></div>'
    sp = lambda r, naam, land, vlag: f'''<div class="a" style="{'right' if r else 'left'}:52px;top:128px;width:470px;{'text-align:right' if r else ''}"><img src="{E(vlag)}" style="width:84px;height:84px;border-radius:50%;object-fit:cover;box-shadow:0 0 0 5px rgba(255,255,255,.92)">
      <div style="margin-top:22px;font-weight:600;font-size:34px;line-height:1.2;color:rgba(255,255,255,.9)">{E(naam[0])}</div><div class="p fit" style="font-size:66px;line-height:1.08;white-space:nowrap;overflow:hidden">{E(naam[1])}</div></div>'''
    return f'''<div class="k" style="width:1200px;height:630px">{kant(d["k1"], "0 0,672px 0,528px 540px,0 540px")}{kant(d["k2"], "672px 0,1200px 0,1200px 540px,528px 540px")}
    <div class="f" style="clip-path:polygon(669px 0,675px 0,531px 540px,525px 540px);background:#0A1017"></div>{kop(d)}{sp(0, *d["s1"])}{sp(1, *d["s2"])}
    <div class="a" style="left:48px;right:48px;bottom:116px;height:92px;border-radius:22px;background:#0A1017;display:flex;align-items:center;justify-content:center;gap:22px"><span style="font-weight:600;font-size:30px;color:#C9D3DB">{E(d["tijdtekst"])}</span><b class="p" style="font-size:52px;color:#4CC97A">{E(d["tijd"])}</b><span style="font-weight:600;font-size:30px;color:#C9D3DB">uur</span></div>
    {balk(d["voet"])}</div>'''

# ------------------------------------------------------------------ gewone pagina of artikel zonder wedstrijd
def pagina(d):
    G = veld(rgb(d.get("kleur", "#169A47")), 3.4); ic = d.get("iconen", [])
    if d.get("beeld"): beeld = f'<div class="a" style="right:48px;top:0;width:420px;height:538px;display:flex;align-items:center;justify-content:center">{d["beeld"]}</div>'
    elif d.get("groot"): beeld = f'<div class="a" style="right:40px;width:440px;top:0;height:538px;display:flex;flex-direction:column;justify-content:center;text-align:center"><b class="p" style="font-size:{170 if len(d["groot"][0]) < 4 else 124}px;line-height:1;letter-spacing:-4px;white-space:nowrap">{E(d["groot"][0])}</b><span style="margin-top:18px;font-weight:600;font-size:38px;color:rgba(255,255,255,.92)">{E(d["groot"][1])}</span></div>'
    elif len(ic) == 1: beeld = f'<span class="a" style="right:92px;top:100px;width:340px;height:340px;border-radius:80px;overflow:hidden;box-shadow:0 24px 50px rgba(0,0,0,.30)"><img src="{E(ic[0])}" style="width:100%;height:100%"></span>'
    elif len(ic) == 4: beeld = "".join(f'<img class="a" src="{E(x)}" style="right:{(70 + (1 - i % 2) * 186) + (i // 2) * 30}px;top:{88 + (i // 2) * 186}px;width:164px;height:164px;border-radius:40px;box-shadow:0 14px 30px rgba(0,0,0,.24)">' for i, x in enumerate(ic))
    elif ic: beeld = "".join(f'<img class="a" src="{E(x)}" style="right:{(48 + (2 - i % 3) * 142) + (i // 3) * 34}px;top:{62 + max(0, 9 - len(ic)) // 3 * 71 + (i // 3) * 142}px;width:124px;height:124px;border-radius:30px;box-shadow:0 12px 26px rgba(0,0,0,.24)">' for i, x in enumerate(ic[:9]))
    else: beeld = MERK1("#fff").replace("<svg ", '<svg class="a" style="right:96px;top:104px;height:330px;width:auto" ', 1)
    cijfer = f'<div style="display:flex;align-items:baseline;gap:16px;margin-top:30px"><b class="p" style="font-size:96px;line-height:1;color:#4CC97A">{E(d["cijfer"][0])}</b><span style="font-weight:600;font-size:31px;color:#D5DEE4">{E(d["cijfer"][1])}</span></div>' if d.get("cijfer") else ""
    return f'''<div class="k" style="width:1200px;height:630px"><div class="f" style="clip-path:polygon(790px 0,1200px 0,1200px 540px,646px 540px);background:linear-gradient(180deg,{hx(meng(G, WIT, .07))},{hx(meng(G, INKT, .2))})">{MERK1("#fff").replace("<svg ", '<svg class="a" style="right:-190px;top:-120px;height:820px;width:auto;opacity:.09" ', 1)}</div>{beeld}
    <div class="a" style="left:48px;top:0;width:{600 if len(d["titel"]) < 40 else 640}px;height:538px;display:flex;flex-direction:column;justify-content:center"><div class="p fit" data-h="300" style="font-size:{d.get("maat", 84)}px;line-height:1.05;letter-spacing:-1.5px;text-wrap:balance">{E(d["titel"])}</div>
      {f'<div style="margin-top:24px;width:560px;font-weight:600;font-size:32px;line-height:1.36;color:#D5DEE4;text-wrap:balance">{E(d["sub"])}</div>' if d.get("sub") else ""}{cijfer}</div>
    {balk(d["voet"])}</div>'''

# ------------------------------------------------------------------ club
def club(d):
    controle((d.get("i"), d["l"], d["naam"]))
    H = veld(clubkleur(d.get("i"), bron(d["l"]), d.get("k")))
    k = letter(H); z = "255,255,255" if k.lower() in ("#fff", "#ffffff") else "10,16,23"      # op een geel vlak donkere letters
    c = "".join(f'<div style="padding-right:44px;margin-right:44px;{f"border-right:1px solid rgba({z},.28)" if i < len(d["cijfers"]) - 1 else ""}"><b class="p" style="display:block;font-size:54px;line-height:1.1">{E(v)}</b><span style="font-weight:600;font-size:24px;color:rgba({z},.9)">{E(t)}</span></div>' for i, (v, t) in enumerate(d.get("cijfers") or []))
    g = d.get("regel"); g = [g] if isinstance(g, str) else g or []                          # één regel, of wedstrijd en datum onder elkaar
    r = "".join(f'<div{"" if i else " class=fit"} style="margin-top:{4 if i else 32 if c else 10}px;font-weight:{600 if i or len(g) == 1 else 700};font-size:{28 if i else 31}px;line-height:1.35;white-space:nowrap;overflow:hidden;color:rgba({z},{.86 if i else .96})">{E(t)}</div>' for i, t in enumerate(g))
    return f'''<div class="k" style="width:1200px;height:630px">{vlak(H, d["l"], "0 0,1200px 0,1200px 540px,0 540px", "width:900px;right:-240px;top:-190px")}{kop(d, 34, H, H)}
    {beeld(d["l"], d["naam"], 360, H, "position:absolute;right:92px;top:104px")}
    <div class="a" style="left:48px;top:118px;width:640px;height:400px;color:{k};display:flex;flex-direction:column;justify-content:center"><div class="p fit" style="font-size:112px;line-height:1.04;letter-spacing:-2px;white-space:nowrap;overflow:hidden">{E(d["naam"])}</div><div style="display:flex;margin-top:36px">{c}</div>{r}</div>
    {balk(d["voet"])}</div>'''

def speler(d):
    """deelafbeelding van een speler (27-12-2026): foto met clubbadge, naam, rol en drie seizoenscijfers. Nooit odds of bookmakers.
    i, l = club (team-id, logo), club = clubnaam, naam, foto (data-URI of pad), regel, comp, wanneer, cijfers [(waarde, label)], voet"""
    controle((d.get("i"), d["l"], d["club"])); H = veld(clubkleur(d.get("i"), bron(d["l"]))); k = letter(H); z = "255,255,255" if k.lower() in ("#fff", "#ffffff") else "10,16,23"
    c = "".join(f'<div style="flex:none;padding-right:38px;margin-right:38px;{f"border-right:1px solid rgba({z},.28)" if i < len(d["cijfers"]) - 1 else ""}"><b class="p" style="display:block;font-size:58px;line-height:1.1;font-variant-numeric:tabular-nums">{E(v)}</b><span style="font-weight:600;font-size:24px;white-space:nowrap;color:rgba({z},.9)">{E(t)}</span></div>' for i, (v, t) in enumerate(d["cijfers"]))
    F = 316; foto = f'<div style="width:{F}px;height:{F}px;border-radius:56px;overflow:hidden;background:#fff;box-shadow:0 22px 50px rgba(0,0,0,.28)"><img src="{E(d["foto"])}" style="display:block;width:{F}px;height:{F}px;object-fit:cover"></div>'
    return f'''<div class="k" style="width:1200px;height:630px">{vlak(H, d["l"], "0 0,1200px 0,1200px 540px,0 540px", "width:900px;right:-240px;top:-190px")}{kop(d, 34, H, H)}
    <div class="a" style="right:72px;top:126px">{foto}<span class="cl" style="position:absolute;left:-46px;bottom:-26px;width:124px;height:124px;border-radius:50%;box-shadow:0 10px 26px rgba(0,0,0,.25)"><img src="{E(bron(d["l"]))}" style="width:82px;height:82px"></span></div>
    <div class="a" style="left:48px;top:118px;width:672px;height:400px;display:flex;flex-direction:column;justify-content:center;color:{k}"><div class="p fit" style="font-size:92px;line-height:1.06;letter-spacing:-1.5px;white-space:nowrap;overflow:hidden">{E(d["naam"])}</div>
      <div class="fit" style="margin-top:8px;font-weight:600;font-size:32px;line-height:1.35;white-space:nowrap;overflow:hidden;color:rgba({z},.94)">{E(d["regel"])}</div><div style="display:flex;margin-top:38px">{c}</div></div>
    {balk(d["voet"])}</div>'''

def competitie(d):
    """deelafbeelding van een competitiepagina: kleur van de competitie, naam en logo op een witte tegel. l = logo, naam, regel, comp, wanneer, kleur (mag leeg), voet"""
    H = veld(clubkleur(None, bron(d["l"]), d.get("kleur"))); k = letter(H); z = "255,255,255" if k.lower() in ("#fff", "#ffffff") else "10,16,23"; n = len(d["naam"]); m = min(104 if n < 13 else 88 if n < 22 else 74, 1060 // max(map(len, d["naam"].split())))      # het langste woord moet naast het logo passen
    return f'''<div class="k" style="width:1200px;height:630px">{vlak(H, "", "0 0,1200px 0,1200px 540px,0 540px", "")}<div class="f" style="clip-path:polygon(760px 0,1200px 0,1200px 540px,620px 540px);background:rgba({z},.07)"></div>{kop(d, 34, H, H)}
    <div class="a" style="right:72px;top:118px;width:340px;height:340px;border-radius:60px;background:#fff;display:flex;align-items:center;justify-content:center;box-shadow:0 22px 50px rgba(0,0,0,.26)"><img src="{groter(d["l"])}" style="width:250px;height:250px;object-fit:contain"></div>
    <div class="a" style="left:48px;top:100px;width:650px;height:400px;display:flex;flex-direction:column;justify-content:center;color:{k}"><div class="p" style="font-size:{m}px;line-height:1.08;letter-spacing:-1.5px;text-wrap:balance">{E(d["naam"])}</div>
      <div style="margin-top:20px;font-weight:600;font-size:33px;line-height:1.35;color:rgba({z},.92)">{E(d["regel"])}</div></div>
    {balk(d["voet"])}</div>'''

# ------------------------------------------------------------------ slot en casino provider (27-12-2026)
def icoon(k):
    """scherp vierkant merkicoon (assets/icoon, 256 px, glad vergroot) voor pagina(iconen=[...]); de bestanden bm-icoon-*.webp van de site zijn maar 96 px"""
    return groter(f"icoon/{k}.png") if (ASSETS / "icoon" / f"{k}.png").exists() else ""

MERKEN = {"711": ("711sports", "711"), "888": ("888sports", "888"), "bet365": ("bet365", "Bet365"), "betmgm": ("betmgm", "BetMGM"), "bingoal": ("bingoal", "Bingoal"), "circus": ("circus", "Circus"), "comeon": ("comeon", "ComeOn!"), "jacks": ("jacks", "JACKS.NL"), "leovegas": ("leovegas", "LeoVegas"),
        "oranje-palace": ("oranjepalace", "Oranje Palace"), "starcasino": ("starcasino", "Starcasino"), "tonybet": ("tonybet", "TonyBet"), "toto": ("toto", "TOTO"), "unibet": ("unibet", "Unibet"), "vbet": ("vbet", "Vbet"), "winz": ("winz", "Winz")}

def _score(v, oordeel, top):
    return f'''<div class="a" style="right:48px;width:440px;top:{top}px;display:flex;align-items:center;gap:22px"><b class="p" style="font-size:112px;line-height:1;letter-spacing:-3px;font-variant-numeric:tabular-nums">{E(v)}</b>
      <span style="font-weight:600;font-size:25px;line-height:1.3;color:rgba(255,255,255,.94)">Onze beoordeling<br><b class="p" style="font-size:30px;font-weight:600">{E(oordeel)}</b></span></div>'''
def _rijen(R):
    return "".join(f'<div style="display:flex;align-items:center;justify-content:space-between;gap:20px;height:62px;border-top:1px solid rgba(255,255,255,.16)"><span style="font-weight:600;font-size:{26 if len(a + b) < 36 else 24}px;color:#A9B7C2;white-space:nowrap">{E(a)}</span><b class="p" style="font-size:{31 if len(a + b) < 36 else 26}px;font-weight:600;white-space:nowrap">{E(b)}</b></div>' for a, b in R)
def _veldrechts(kleur="#169A47"):
    G = veld(rgb(kleur), 3.4)
    return f'<div class="f" style="clip-path:polygon(760px 0,1200px 0,1200px 540px,616px 540px);background:linear-gradient(180deg,{hx(meng(G, WIT, .07))},{hx(meng(G, INKT, .2))})">{MERK1("#fff").replace("<svg ", '<svg class="a" style="right:-190px;top:-120px;height:820px;width:auto;opacity:.09" ', 1)}</div>'
def _links(d):
    return f'''<div class="a" style="left:48px;top:0;width:552px;height:538px;display:flex;flex-direction:column;justify-content:center"><div class="p fit" data-h="{(158 if len(d["sub"]) > 40 else 186) if len(d["rijen"]) > 2 else 230}" style="font-size:80px;line-height:1.06;letter-spacing:-1.5px;text-wrap:balance">{E(d["naam"])}</div>
      <div style="margin:14px 0 30px;font-weight:600;font-size:28px;line-height:1.35;color:#D5DEE4;text-wrap:balance">{E(d["sub"]) if len(d["sub"]) < 41 else E(d["sub"]).replace(" · ", "<br>")}</div>{_rijen(d["rijen"])}</div>'''

def slot(d):
    """naam, sub, beeld (data-URI of leeg), score '8,6', oordeel, rijen [(naam, waarde)] (max. 3), voet"""
    b = f'<img src="{E(d["beeld"])}" style="display:block;width:100%;height:100%;object-fit:cover">' if d.get("beeld") else '<span style="display:flex;height:100%;align-items:center;justify-content:center;gap:16px;background:#0A1017">' + '<b class="p" style="width:104px;height:164px;border-radius:22px;background:#fff;color:#169A47;font-size:104px;line-height:164px;text-align:center">7</b>' * 3 + "</span>"
    return f'''<div class="k" style="width:1200px;height:630px">{_veldrechts()}{_links(d)}
    <div class="a" style="right:48px;top:64px;width:440px;height:293px;border-radius:34px;overflow:hidden;box-shadow:0 24px 50px rgba(0,0,0,.32)">{b}</div>{_score(d["score"], d["oordeel"], 394)}{balk(d["voet"])}</div>'''

def provider(d):
    """naam, sub, logo (uri, achtergrond, verhouding) of leeg, spellen [uri, ...] (max. 3), score, oordeel, rijen, voet"""
    T = [t for t in d.get("spellen", []) if t][:3]; hl = 184 if T else 293
    if d.get("logo"):
        u, bg, r = d["logo"]; w = min(330, (hl - 56) * r); l = f'<img src="{u}" style="width:{w:.0f}px;height:{w / r:.0f}px;object-fit:contain">'
    else: bg, l = "#fff", f'<b class="p fit" style="width:380px;text-align:center;font-size:58px;white-space:nowrap;overflow:hidden;color:#0A1017">{E(d["naam"])}</b>'
    sp = "".join(f'<span style="flex:1;height:92px;border-radius:18px;overflow:hidden;box-shadow:0 12px 26px rgba(0,0,0,.24)"><img src="{t}" style="display:block;width:100%;height:100%;object-fit:cover"></span>' for t in T)
    return f'''<div class="k" style="width:1200px;height:630px">{_veldrechts()}{_links(d)}
    <div class="a" style="right:48px;top:64px;width:440px;height:{hl}px;border-radius:34px;background:{bg};display:flex;align-items:center;justify-content:center;box-shadow:0 24px 50px rgba(0,0,0,.28)">{l}</div>
    {f'<div class="a" style="right:48px;top:{64 + hl + 17}px;width:440px;display:flex;gap:14px">{sp}</div>' if T else ""}{_score(d["score"], d["oordeel"], 394)}{balk(d["voet"])}</div>'''


def knip(pad):
    """logo (pad of URL) zonder lege rand, als data-URI"""
    import base64, io, urllib.request
    from PIL import Image
    b = urllib.request.urlopen(urllib.request.Request(pad, headers={"User-Agent": "image-fetch/1.0"}), timeout=20).read() if str(pad).startswith("http") else Path(pad).read_bytes()
    im = Image.open(io.BytesIO(b)).convert("RGBA"); a = im.getchannel("A")
    if a.getextrema()[0] > 200:                                     # wit vlak eromheen in plaats van doorzichtig
        from PIL import ImageChops
        rgb = im.convert("RGB"); hoek = Image.new("RGB", im.size, rgb.getpixel((1, 1))); a = ImageChops.difference(rgb, hoek).convert("L")
    k = a.point(lambda v: 255 if v > 12 else 0).getbbox(); im = im.crop(k) if k else im; u = io.BytesIO(); im.save(u, "PNG"); return "data:image/png;base64," + base64.b64encode(u.getvalue()).decode()

def tegel(d):
    """feiten links, rechts een logo op een tegel met een kerngegeven eronder (speelronde op tv, zenderpagina).
    naam, sub, rijen, logo (uri), achter (kleur van de tegel), onder (klein, groot), voet"""
    beeld = f'<img src="{E(d["logo"])}" style="max-width:{d.get("breed", 330)}px;max-height:214px;width:100%;height:100%;object-fit:contain">' if d.get("logo") else f'<b class="p" style="font-size:112px;letter-spacing:-4px;color:#0A1017">{E(d["woord"])}</b>'      # geen logo: het woord zelf
    return f'''<div class="k" style="width:1200px;height:630px">{_veldrechts(d.get("kleur", "#169A47"))}{_links(d)}
    <div class="a" style="right:48px;top:64px;width:440px;height:293px;border-radius:34px;background:{d.get("achter", "#fff")};display:flex;align-items:center;justify-content:center;box-shadow:0 24px 50px rgba(0,0,0,.28)">{beeld}</div>
    <div class="a" style="right:48px;top:388px;width:440px"><span style="display:block;font-weight:600;font-size:25px;color:rgba(255,255,255,.94)">{E(d["onder"][0])}</span><b class="p fit" data-h="92" style="display:block;margin-top:4px;font-size:38px;line-height:1.16;text-wrap:balance">{E(d["onder"][1])}</b></div>{balk(d["voet"])}</div>'''

def gids(d):
    """uitlegartikel: vraag links, rechts een donker vak met de kern in rijtjes, of oplopende staven. kop, sub, rijen ["links · rechts"], staven (True), voet"""
    R = [tuple(x.strip() for x in str(r).partition("·")[::2]) for r in d["rijen"]][:6]; n = max(1, len(R))
    if d.get("staven"):
        vak = '<div class="a" style="right:48px;top:76px;width:470px;height:392px;display:flex;align-items:flex-end;gap:14px">' + "".join(f'<span style="flex:1;text-align:center"><b class="p" style="display:block;margin-bottom:8px;font-size:{28 if n < 6 else 24}px;white-space:nowrap">{E(nl(a))}</b><i style="display:block;height:{70 + round(270 * i / max(1, n - 1))}px;border-radius:14px;background:#fff"></i></span>' for i, (a, _) in enumerate(R)) + "</div>"
    else:
        hg = min(92, 420 // n)
        stapel = any(a.lower() in MERKEN and len(MERKEN[a.lower()][1] + b) > 21 for a, b in R)       # merk boven, uitleg eronder
        def rij(i, a, b):
            m = MERKEN.get(a.lower()); lijn = "border-top:1px solid rgba(255,255,255,.16)" if i else ""; vast = f"box-sizing:border-box;height:{hg}px;padding:0;overflow:hidden;{lijn}"; ico = f'<img src="{icoon(m[0])}" style="flex:none;width:56px;height:56px;border-radius:14px;margin-right:18px">' if m else ""
            if stapel and b: return f'<div style="display:flex;align-items:center;{vast}">{ico}<span style="flex:1;min-width:0"><span style="display:block;font-weight:600;font-size:21px;line-height:1.2;color:#C9D3DB">{E(m[1] if m else a)}</span><b class="p fit" style="display:block;font-weight:600;font-size:27px;line-height:1.3;white-space:nowrap;overflow:hidden;color:#4CC97A">{E(nl(b))}</b></span></div>'
            lang = len(a + b) > 25
            return f'<div class="fit" style="display:flex;align-items:center;justify-content:space-between;gap:18px;{vast};font-size:{24 if lang else 27}px;line-height:1.2"><span style="display:flex;align-items:center;{"min-width:0" if " " in a else "flex:none"};font-weight:600;text-wrap:balance;color:{"#C9D3DB" if b and not m else "#fff"}">{ico}{E(m[1] if m else nl(a))}</span>' + (f'<b class="p" style="font-weight:600;font-size:1.08em;white-space:{"normal" if len(b) > 20 else "nowrap"};text-align:right;color:#4CC97A">{E(nl(b))}</b>' if b else "") + "</div>"
        vak = '<div class="a" style="right:48px;top:0;height:538px;width:470px;display:flex;align-items:center"><div style="width:100%;border-radius:30px;background:#0A1017;padding:10px 32px;box-shadow:0 24px 50px rgba(0,0,0,.28)">' + "".join(rij(i, a, b) for i, (a, b) in enumerate(R)) + "</div></div>"
    t = html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<br\s*/?>", " ", d["kop"]))).strip()
    return f'''<div class="k" style="width:1200px;height:630px">{_veldrechts()}{vak}
    <div class="a" style="left:48px;top:0;width:548px;height:538px;display:flex;flex-direction:column;justify-content:center"><div class="p fit" data-h="330" style="font-size:80px;line-height:1.06;letter-spacing:-1.5px;text-wrap:balance">{E(t)}</div>
      {f'<div style="margin-top:22px;font-weight:600;font-size:30px;line-height:1.36;color:#D5DEE4;text-wrap:balance">{"<br>".join(E(nl(x)) for x in (d["sub"].split("\n") if len(d["sub"]) > 33 else [d["sub"].replace("\n", " · ")]))}</div>' if d.get("sub") else ""}</div>{balk(d["voet"])}</div>'''

def kijken(d):
    """live kijken: als de voorbeschouwing, met in het midden de zender en de aftrap. zender = logo (uri) of leeg, zendertekst, kanaal, boven ("Live op tv"), tijd, voet"""
    H, A = kl(d)
    club = lambda x, logo, naam, k: f'''<div class="a" style="left:{x}px;top:118px;width:412px;display:flex;flex-direction:column;align-items:center">
      {beeld(logo, naam, 226, k)}<div class="p fit" style="width:376px;margin-top:30px;font-size:50px;line-height:1.1;text-align:center;white-space:nowrap;overflow:hidden;color:{letter(k)}" data-twee="40" data-h2="104">{E(naam)}</div></div>'''
    z = (f'<img src="{E(d["zender"])}" style="height:74px;max-width:{170 if d.get("kanaal") else 230}px;object-fit:contain">' if d.get("zender") else f'<b class="p fit" style="max-width:236px;font-size:32px;white-space:nowrap;overflow:hidden;color:#0A1017">{E(d["zendertekst"])}</b>') + (f'<b class="p" style="font-size:40px;color:#0A1017">{E(d["kanaal"])}</b>' if d.get("zender") and d.get("kanaal") else "")
    return f'''<div class="k" style="width:1200px;height:630px">
    {vlak(H, d["hl"], "0 0,672px 0,528px 540px,0 540px", "width:820px;left:-250px;top:-150px")}{vlak(A, d["al"], "672px 0,1200px 0,1200px 540px,528px 540px", "width:820px;right:-250px;top:-150px")}
    <div class="f" style="clip-path:polygon(669px 0,675px 0,531px 540px,525px 540px);background:#0A1017"></div>
    {kop(d, 34, H, A)}{club(28, d["hl"], d["h"], H)}{club(760, d["al"], d["a"], A)}
    <div class="a" style="left:456px;top:124px;width:288px;border-radius:28px;background:#0A1017;padding:20px 14px 14px;display:flex;flex-direction:column;align-items:center"><span style="font-weight:600;font-size:23px;color:#C9D3DB">{E(d["boven"])}</span>
      <span style="margin-top:12px;width:260px;height:92px;border-radius:18px;background:#fff;display:flex;align-items:center;justify-content:center;gap:10px;overflow:hidden">{z}</span><span class="p" style="margin-top:8px;font-size:76px;line-height:1.16;letter-spacing:-1px">{E(d["tijd"])}</span></div>
    {balk(d["voet"])}</div>'''


# ================================================================== Instagram-verhalen (veilige zone 250-1560, link-sticker 1580-1700; bij s_wedstrijd 1670-1800)
def svoet(cta, top=1546):
    return f'''<div class="a" style="left:0;right:0;top:{top}px;text-align:center;font-weight:700;font-size:36px">{E(cta)}</div><div class="a" style="left:0;right:0;top:1836px;text-align:center;font-weight:600;font-size:26px;color:#A9B7C2">{KSA}</div>'''

def s_wedstrijd(d):
    H, A = kl(d)
    # het onderste vlak loopt schuin omhoog: rij op 697 px zet het logo rechts even ver van de boven- als van de onderrand (Jasper 28-12-2026);
    # de naam staat links daarvan, waar het vlak lager ligt, en zakt daarom een stukje mee
    rij = lambda top, logo, naam, r, k: f'''<div class="a" style="left:72px;right:72px;top:{top}px;display:flex;align-items:center;gap:40px;{'flex-direction:row-reverse;text-align:right' if r else ''}">{beeld(logo, naam, 290, k)}
      <div class="p fit" data-h="230" style="flex:1;min-width:0;font-size:86px;line-height:1.08;letter-spacing:-1px;color:{letter(k)}{';transform:translateY(16%)' if r else ''}">{E(naam)}</div></div>'''
    tip = f'''<div class="a" style="left:72px;right:72px;top:1392px;height:176px;border-radius:32px;background:rgba(255,255,255,.08);display:flex;align-items:center;gap:30px;padding:0 40px"><div style="flex:1;min-width:0"><div style="font-weight:600;font-size:29px;color:#A9B7C2">Onze wedtip</div>
      <div class="p fit" data-h="104" style="margin-top:6px;font-size:42px;line-height:1.2;font-weight:600">{E(tip_nl(d["tip"]))}</div></div>{oddvak(d["odd"], 112, 0, d.get("bm"))}</div>''' if d.get("tip") else ""
    return f'''<div class="k" style="width:1080px;height:1920px">{vlak(H, d["hl"], "0 0,1080px 0,1080px 594px,0 744px", "width:1100px;right:-330px;top:-160px")}{vlak(A, d["al"], "0 744px,1080px 594px,1080px 1020px,0 1170px", "width:1000px;left:-300px;top:420px")}
    <div class="f" style="clip-path:polygon(0 740px,1080px 590px,1080px 598px,0 748px);background:#0A1017"></div>
    <div class="a" style="left:72px;right:72px;top:250px;display:flex;align-items:center;justify-content:space-between;color:{letter(H)}">{LOGO1(54, letter(H))}<span style="display:flex;align-items:center;gap:18px;font-weight:700;font-size:32px">{E(d["comp"])}{clogo(d["cl"], 72, 56, "border-radius:20px") if d.get("cl") else ""}</span></div>
    {rij(356, d["hl"], d["h"], 0, H)}{rij(697, d["al"], d["a"], 1, A)}
    <div class="a" style="left:72px;right:72px;top:1236px;display:flex;align-items:center;justify-content:space-between"><div><div class="p" style="font-size:58px;line-height:1.1">{E(d["tijd"])} uur</div><div style="font-weight:600;font-size:31px;color:#C9D3DB">{E(d["dag"])}</div></div>
      <div style="display:flex;align-items:center;gap:26px"><span style="font-weight:600;font-size:31px;line-height:1.25;color:#C9D3DB;text-align:right">Onze<br>voorspelling</span><b class="p" style="font-size:112px;line-height:1;letter-spacing:-2px">{d["hs"]}<i style="font-style:normal;color:#4CC97A;margin:0 14px">-</i>{d["as"]}</b></div></div>
    {tip}{svoet("Lees de hele voorbeschouwing", 1604)}</div>'''

def s_overzicht(d):
    R = d["rijen"][:7]; g = len(R) < 5; hg = min(214 if g else 150, 900 // len(R)); t, v, n, u, b = (43, 106, 37, 54, 132) if g else (40, 92, 33, 46, 124)      # tot 4 duels: grotere rijen
    def rij(r):
        H, A = kl(r)
        cl = lambda l, k, naam: f'<span style="flex:none;width:{v}px;height:{v}px;display:flex;align-items:center;justify-content:center;background:{hx(k)}">{beeld(l, naam, round(v * .72), k)}</span>'
        return f'''<div style="display:flex;align-items:center;gap:26px;height:{hg}px;border-top:1px solid rgba(255,255,255,.14)"><b class="p" style="flex:none;width:{b}px;font-size:{t}px">{E(r["tijd"])}</b><span style="display:flex;flex:none;border-radius:{22 if g else 20}px;overflow:hidden">{cl(r["hl"], H, r["h"])}{cl(r["al"], A, r["a"])}</span>
        <span style="flex:1;min-width:0;font-weight:700;font-size:{n}px;line-height:1.26"><span class="fit" style="display:block;white-space:nowrap;overflow:hidden">{E(r["h"])}</span><span class="fit" style="display:block;white-space:nowrap;overflow:hidden">{E(r["a"])}</span></span><b class="p" style="flex:none;font-size:{u}px">{r["hs"]}<i style="font-style:normal;color:#4CC97A;margin:0 7px">-</i>{r["as"]}</b></div>'''
    return f'''<div class="k" style="width:1080px;height:1920px"><div class="f" style="clip-path:polygon(0 0,1080px 0,1080px 368px,0 518px);background:linear-gradient(180deg,#1A9F4C,#0F7434)">{MERK1("#fff").replace("<svg ", '<svg class="a" style="right:-90px;top:-150px;height:760px;width:auto;opacity:.10" ', 1)}</div><div class="a" style="right:72px;top:258px">{LOGO1(50)}</div>
    <div class="a" style="left:72px;right:72px;top:250px"><div style="font-weight:700;font-size:34px">{E(d["dag"])}</div><div class="p" style="font-size:104px;line-height:1.08;letter-spacing:-2px">{E(d["titel"])}</div></div><div class="a" style="right:72px;top:536px;font-weight:600;font-size:28px;color:#A9B7C2">Voorspelling</div>
    <div class="a" style="left:72px;right:72px;top:592px">{"".join(map(rij, R))}</div>{svoet("Bekijk alle voorbeschouwingen")}</div>'''


# ================================================================== maken
def document(body):
    return f"<!doctype html><html lang='nl'><head><meta charset='utf-8'><style>{CSS}</style></head><body>{body}<script>document.fonts.ready.then(function(){{{FIT}}});</script></body></html>"

def maak(body, uit, browser=None, kwaliteit=88):
    """body -> bestand (.webp, .png of .jpg). Zonder browser wordt er even een Chrome gestart."""
    import io, uuid
    from PIL import Image
    if browser is None:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            b = pw.chromium.launch(channel="chrome", args=["--font-render-hinting=none"]); r = maak(body, uit, b, kwaliteit); b.close(); return r
    t = ASSETS / f".kaart-{uuid.uuid4().hex}.html"; t.write_text(document(body), encoding="utf-8")
    pg = browser.new_page(viewport={"width": 1200, "height": 1920}, device_scale_factor=2)
    try:
        pg.goto(t.as_uri(), wait_until="networkidle"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300); png = pg.locator(".k").screenshot()
    finally: pg.close(); t.unlink(missing_ok=True)
    im = Image.open(io.BytesIO(png)).convert("RGB"); im = im.resize((im.width // 2, im.height // 2), Image.LANCZOS); uit = Path(uit); x = uit.suffix.lower()
    im.save(uit, **({"format": "WEBP", "quality": kwaliteit, "method": 6} if x == ".webp" else {"format": "JPEG", "quality": 92} if x in (".jpg", ".jpeg") else {"format": "PNG"}))
    return uit
