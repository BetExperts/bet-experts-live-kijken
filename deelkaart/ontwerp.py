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
    if een > .78 and con(m, k) < (3.7 if een > .92 else 3): return " zw" if con(k, WIT) < 2.6 else " om" if sum(lum(p) > .55 for p in P) / n > .02 else " wt"      # staat er wit in het logo (Al Khaleej), dan zou helemaal wit een vlek worden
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
        im = Image.open(io.BytesIO(_byt[logo])).convert("RGBA"); m = max(im.size); scherp = zacht and m >= 200; f = max(1, -(-1500 // m) if scherp else round(600 / m))     # 30-12-2026: goede logo's ook op de achtergrond groot en scherp, niet verkleind en vervaagd
        if f > 1:
            im = im.resize((im.width * f, im.height * f), Image.BICUBIC).convert("RGBa").filter(ImageFilter.GaussianBlur(f * .42)).convert("RGBA"); a = im.getchannel("A").point(lambda v: max(0, min(255, round((v - 128) * 2.1 + 128))))
            im = im.convert("RGB").filter(ImageFilter.UnsharpMask(f * .8, 170, 2)); im.putalpha(a)
        if scherp: im = im.convert("RGBa").filter(ImageFilter.GaussianBlur(1)).convert("RGBA")
        elif zacht: im.thumbnail((520, 520), Image.LANCZOS); q = Image.new("RGBA", (im.width + 24, im.height + 24)); q.paste(im, (12, 12)); im = q.convert("RGBa").filter(ImageFilter.GaussianBlur(2.6)).convert("RGBA")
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

# ------------------------------------------------------------------ voorbeschouwing en wedtips bij een duel (nieuw 31-12-2026; vorige versie: backups/deelkaart-voorbeschouwing-2026-12-31/ontwerp.py)
# ---------- een echt voetbalveld (105 x 68 m) door een camera naast het veld
def camera(cam=(52.5, -31, 21), naar=(52.5, 31, 0), f=1010, cx=600, cy=338):
    v = [b - a for a, b in zip(cam, naar)]; n = sum(x * x for x in v) ** .5; v = [x / n for x in v]; up = (0, -v[2], v[1])
    def p(x, y):
        d = (x - cam[0], y - cam[1], -cam[2]); z = sum(a * b for a, b in zip(d, v)); return cx + f * d[0] / z, cy - f * (d[1] * up[1] + d[2] * up[2]) / z
    return p
def lijnen():
    """alle lijnen van het veld als lijsten van punten in meters"""
    import math
    b = lambda x, y, r, a0, a1, n=48: [(x + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), y + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    L = [[(0, 0), (105, 0), (105, 68), (0, 68), (0, 0)], [(52.5, 0), (52.5, 68)], b(52.5, 34, 9.15, 0, 360, 90)]; h = math.degrees(math.acos(5.5 / 9.15))
    for s in (0, 1):
        m = (lambda P: [(105 - x, y) for x, y in P]) if s else (lambda P: P)
        L += [m([(0, 13.84), (16.5, 13.84), (16.5, 54.16), (0, 54.16)]), m([(0, 24.84), (5.5, 24.84), (5.5, 43.16), (0, 43.16)]), m(b(11, 34, 9.15, -h, h, 24))]
    return L
def fijn(P, st=3):
    U = []
    for a, b in zip(P, P[1:]):
        n = max(1, int((((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** .5) / st)); U += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    return U + [P[-1]]
def netnaam(n): return re.sub(r"\s*\([A-Z]{2,5}\)$", "", n)          # "Queens Park Rangers (QPR)" -> zonder afkorting; "(V)" blijft
def schildop(logo, naam, maat, k):
    """logo half op het gekleurde veld, half voor de donkere tribune: valt het tegen een van beide weg, dan een dunne witte rand"""
    b = bron(logo); r = rand(b, k) if b else ""; h = beeld(logo, naam, maat, k); P = [p[:3] for p in punten(b) if p[3] > 140] if b else []
    weg = max((sum(con(p, x) < 2.3 for p in P) / len(P) for x in (k, meng(k, INKT, .62))), default=0) if P else 0
    return h.replace('class="schild"', 'class="schild om"', 1) if b and not r and weg > .45 else h
NACHT = (12, 19, 26)
def _waas(k):
    """clubkleur als waas op donker: geel wordt dan olijfgroen, daarom eerst naar amber"""
    return meng(k, (226, 128, 12), .62) if k[0] > 150 and k[1] > k[0] * .58 and k[2] < k[1] * .62 else k
def _randweg(logo, o):
    """deel van de buitenrand van een logo dat wegvalt tegen de ondergrond o"""
    P = punten(logo); b = _dim.get(logo, (1, 1))[0]; n = w = 0
    for i, q in enumerate(P):
        if q[3] < 150 or not any(0 <= j < len(P) and P[j][3] < 60 for j in (i - 1, i + 1, i - b, i + b)): continue
        n += 1; w += con(q[:3], o) < 2
    return w / n if n else 0
def _gloed(h, a, sterk=.4, b=1200, hg=630):
    """donkere ondergrond met aan elke kant een zachte waas in de clubkleur; loopt in vijf stappen weg, dus zonder zichtbare rand"""
    w = lambda k, x: f"radial-gradient({b * .62:.0f}px {hg * 1.15:.0f}px at {x} 46%," + ",".join(f"rgba({k[0]:.0f},{k[1]:.0f},{k[2]:.0f},{sterk * v:.3f}) {t}%" for t, v in ((0, 1), (22, .8), (44, .48), (66, .2), (84, .05), (100, 0))) + ")"
    return f"{w(_waas(h), '-4%')},{w(_waas(a), '104%')},{hx(NACHT)}"
def _duel(d, midden):
    """twee clubs en één blok ertussen (1-1-2027, Jasper: "too much, dit kan professioneler"): geen stadion, lampjes of veldlijnen; grote logo's, clubkleur alleen als zachte waas, verder rust.
    odds = [(odd, bookmaker)] * 3 (1-1-2027, Jasper: "voeg die odds eronder toe"): thuis, gelijk, uit onder de clubs; dan hoort in vooraf van welk tijdstip ze zijn"""
    h, a = kl(d); Q = d.get("odds"); L, T = (214, 118) if Q else (244, 132)
    oddje = lambda x, w, q: f'<div class="a" style="left:{x}px;width:{w}px;top:{T + L + 110}px;display:flex;justify-content:center">{_oddje(*q, 62)}</div>'
    def club(x, logo, naam, k, q=None):
        o = meng(NACHT, _waas(k), .3); b = bron(logo); im = beeld(logo, naam, L, o)
        if b and _randweg(b, o) > .3 and 'class="schild"' in im: im = im.replace('class="schild"', 'class="schild om"', 1)      # donkere letters in het logo (MK Dons) vallen anders weg
        return f'''<div class="a" style="left:{x}px;top:{T}px;width:400px;display:flex;flex-direction:column;align-items:center">{im}<div style="height:{94 if Q else 108}px;margin-top:{10 if Q else 24}px;display:flex;align-items:center"><div class="p fit" style="width:400px;font-size:48px;font-weight:600;line-height:1.16;letter-spacing:-.022em;text-align:center;white-space:nowrap;padding-bottom:.1em" data-twee="38" data-h="{94 if Q else 104}" data-h2="{92 if Q else 100}">{E(netnaam(naam))}</div></div></div>''' + (oddje(x, 400, q) if q else "")
    boven = f'''<div class="a" style="left:56px;right:56px;top:42px;display:flex;justify-content:space-between;align-items:center;font-weight:600;font-size:26px"><span style="display:flex;align-items:center;gap:15px">{d["links"] if d.get("links") else (clogo(d["cl"], 48, 38, "border-radius:13px") if d.get("cl") else "") + E(netnaam(d.get("comp") or ""))}</span><span style="color:#D3DCE3">{E(d.get("wanneer") or "")}</span></div>'''
    gelijk = f'<div class="a" style="left:410px;width:380px;top:{T + L + 10}px;height:94px;display:flex;align-items:center;justify-content:center;font-weight:600;font-size:30px;color:#D3DCE3">Gelijkspel</div>' + oddje(410, 380, Q[1]) if Q else ""
    return f'''<div class="k" style="width:1200px;height:630px;background:{_gloed(h, a)}">{boven}{club(56, d["hl"], d["h"], h, Q and Q[0])}{club(744, d["al"], d["a"], a, Q and Q[2])}{midden}{gelijk}
    <div class="a" style="left:56px;right:56px;bottom:40px;display:flex;justify-content:space-between;align-items:center">{LOGO(34)}<span style="font-weight:500;font-size:{19 if d.get("vooraf") else 20}px;color:#9AA7B2">{E(d.get("vooraf") or "")}{KSA}</span></div></div>'''
def wedstrijd_oud(d):
    """vorige voorbeschouwingskaart (1-1-2027, rustige versie), bewaard; sinds 2-1-2027 is het wedstrijd(d) hieronder. Zonder voorspelde uitslag staat de aftraptijd in het midden."""
    ok = d.get("hs") is not None and d.get("as") is not None; f = 142 if ok and len(f'{d["hs"]}{d["as"]}') < 3 else 104; mid = f'{d["hs"]}<i style="font-style:normal;font-weight:500;color:#4CC97A;margin:0 .15em">-</i>{d["as"]}' if ok else E(d.get("tijd") or "")
    return _duel(d, f'''<div class="a" style="left:410px;width:380px;top:{118 if d.get("odds") else 132}px;height:{214 if d.get("odds") else 244}px;display:flex;flex-direction:column;align-items:center;justify-content:center"><span style="font-weight:600;font-size:26px;color:#D3DCE3">{"Onze voorspelling" if ok else "Aftrap"}</span><span class="p" style="margin-top:12px;font-size:{f}px;line-height:1.08;letter-spacing:-.045em;white-space:nowrap">{mid}</span></div>''')

# ---------- voorbeschouwing met een voetbalveld (2-1-2027, Jasper koos voorstel B: "werk voorstel B maar uit"): donker veld met de groene lichtbaan, elke club op een eigen kaart, zoals op de NBA- en NHL-kaarten
STAAL = (92, 110, 124)                                                           # clubs zonder kleur (wit, zwart, grijs): rustig staalblauw in plaats van vaal grijs
def _accent(logo):
    """sterkste kleur in het logo van een club met een witte, zwarte of grijze clubkleur (Newcastle blauw, Fulham rood), of None"""
    import colorsys
    P = [p[:3] for p in punten(logo) if p[3] > 200]; vak = {}
    for p in P:
        h, s, v = colorsys.rgb_to_hsv(*(x / 255 for x in p))
        if s > .5 and v > .32: vak.setdefault(int(h * 12 + .5) % 12, []).append(p)
    if not vak: return None
    w = max(vak.values(), key=len); return tuple(sorted(p[i] for p in w)[len(w) // 2] for i in (0, 1, 2)) if len(w) > len(P) * .045 else None
def _clubvlak(team, logo):
    """kleur van de kaart van een club: nooit kleurloos en nooit zo donker dat de kaart wegvalt. De kaarten raken elkaar niet, dus twee rode clubs zijn gewoon allebei rood."""
    import colorsys
    b = bron(logo); k = clubkleur(team, b)
    if max(k) - min(k) < 36: a = _accent(b); k = meng(a, STAAL, .3) if a else STAAL
    k = _waas(veld(k)); h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in k)); n = 0; s = min(s, .6 if .6 < h < .72 else .78); k = tuple(v * 255 for v in colorsys.hls_to_rgb(h, l, s))       # knalrood en knalblauw iets rustiger
    while lum(k) < .052 and n < 60: n += 1; l += .006; k = tuple(v * 255 for v in colorsys.hls_to_rgb(h, l, min(s, .72)))
    return meng(k, INKT, .26 if lum(k) > .3 else .03)
def _veldlijn(s, cx, cy, hoek, onder):
    """echt veld (105 x 68 m) van bovenaf, s = pixels per meter, (cx, cy) = de middenstip. De middenlijn stopt bij de middencirkel, want daarin staat de uitslag; onder = ook de onderste helft van die lijn"""
    R = [L for L in lijnen() if L != [(52.5, 0), (52.5, 68)]] + [[(52.5, 0), (52.5, 34 - 9.15)]] + ([[(52.5, 34 + 9.15), (52.5, 68)]] if onder else [])
    return f'<g transform="rotate({hoek} {cx} {cy}) translate({cx - 52.5 * s:.1f} {cy - 34 * s:.1f})" fill="none" stroke="currentColor" stroke-width="5" stroke-linejoin="round" stroke-linecap="round">' + "".join('<polyline points="' + " ".join(f"{x * s:.1f},{y * s:.1f}" for x, y in L) + '"/>' for L in R) + "</g>"
def _kaartlogo(logo, naam, m, k):
    """clublogo op zijn kaart: valt de rand weg, dan een dun wit randje; een effen donker logo (Tottenham) wordt wit. Eén zachte schaduw."""
    b = bron(logo); im = beeld(logo, naam, m, k); P = [p[:3] for p in punten(b) if p[3] > 140] if b else []
    if 'class="schild"' in im and P:
        g = tuple(sorted(p[i] for p in P)[len(P) // 2] for i in (0, 1, 2))
        if lum(g) < .07 and sum(ver(p, g) < 150 for p in P) / len(P) > .93: im = im.replace('class="schild"', 'class="schild wt"', 1)
        elif _randweg(b, k) > .4: im = im.replace('class="schild"', 'class="schild om"', 1)
    r = "".join(f"drop-shadow({x} 0 #fff) " for x in ("2.5px 0", "-2.5px 0", "0 2.5px", "0 -2.5px")) if 'schild om"' in im else "brightness(0) invert(1) " if 'schild wt"' in im else "brightness(0) " if 'schild zw"' in im else ""
    return im.replace('style="', f'style="filter:{r}drop-shadow(0 16px 26px rgba(0,0,0,.4));', 1)
JEUGD = re.compile(r"\b(U ?-?(1[5-9]|2[0-3])|jong|onder (1[5-9]|2[0-3]))\b", re.I)          # bij jeugdteams nooit odds
INTERLAND = {1, 4, 5, 6, 7, 8, 9, 10, 22, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 480, 493, 536, 880, 960}       # competitie-id's van landenteams bij API-Football: ook geen odds
def zonder_odds(h, a, cl):
    """waar bij jeugdteams en interlands; cl = adres van het competitielogo (.../leagues/5.png)"""
    m = re.search(r"leagues?/(\d+)\.", str(cl or "")); return bool(JEUGD.search(f"{h} {a}") or m and int(m[1]) in INTERLAND)
def wedstrijd(d):
    """deelkaart van een voorbeschouwing. d: h a hi ai hl al cl comp wanneer tijd hs as, en als het mag odds = [(odd, bookmaker)] * 3 (thuis, gelijk, uit) met vooraf = van welk moment ze zijn.
    Zonder voorspelde uitslag staat de aftraptijd in de middencirkel, zonder odds worden de logo's groter. Bij jeugdteams en interlands staan er nooit odds op."""
    controle((d.get("hi"), d["hl"], d["h"]), (d.get("ai"), d["al"], d["a"])); Q = d["odds"] if d.get("odds") and not zonder_odds(d["h"], d["a"], d.get("cl")) else None; c = (20, 29, 39); cy = 266 if Q else 308
    def kaart(x, logo, naam, team, q, g):
        k = _clubvlak(team, logo)
        return schil(406, f"radial-gradient(125% 96% at {'0' if g < 0 else '100%'} 0,{hx(k)} 0,{hx(meng(k, c, .3))} 42%,{hx(meng(k, c, .82))} 90%),#141D27", f"left:{x}px;top:{110 if Q else 106}px;height:{412 if Q else 404}px;transform:rotate({g}deg);display:flex;flex-direction:column;align-items:center;justify-content:space-between", f'''<div style="margin-top:{2 if q else 8}px">{_kaartlogo(logo, naam, 184 if q else 236, k)}</div>
          <div style="height:{94 if q else 104}px;display:flex;align-items:center"><div class="p fit" data-een="38" data-h="{92 if q else 100}" style="width:366px;font-size:46px;font-weight:600;line-height:1.14;letter-spacing:-.022em;text-align:center;text-wrap:balance;padding-bottom:.08em">{E(netnaam(naam))}</div></div>{_oddje(*q, 66) if q else ""}''', .049)
    ok = d.get("hs") is not None and d.get("as") is not None; f = 124 if ok and len(f'{d["hs"]}{d["as"]}') < 3 else 94
    mid = f'{d["hs"]}<i style="font-style:normal;font-weight:500;margin:0 .13em;opacity:.72">-</i>{d["as"]}' if ok else E(d.get("tijd") or "vs"); voor = re.sub(r"[.\s]+$", "", d.get("vooraf") or "") if Q else ""
    return f'''<div class="k" style="width:1200px;height:630px">{achter(1200, 630, lambda b, h: _veldlijn(15.7, 600, cy, -17, not Q), 334, 330, .3, .13)}<div class="a" style="inset:0;background:linear-gradient(180deg,rgba(10,16,23,.55) 0,rgba(10,16,23,.1) 26%,transparent 46%,transparent 78%,#0A1017 95%)"></div>
    <div class="a" style="left:48px;right:48px;top:28px;display:flex;justify-content:space-between;align-items:center;font-weight:700;font-size:29px"><span style="display:flex;align-items:center;gap:15px">{clogo(d["cl"], 56, 45, "border-radius:14px") if d.get("cl") else ""}{E(netnaam(d.get("comp") or ""))}</span><span>{E(d.get("wanneer") or "")}</span></div>
    {kaart(32, d["hl"], d["h"], d.get("hi"), Q and Q[0], -2.6)}{kaart(762, d["al"], d["a"], d.get("ai"), Q and Q[2], 2.6)}
    <div class="a" style="left:450px;width:300px;top:{cy - 148}px;height:296px;display:flex;flex-direction:column;align-items:center;justify-content:center;padding-bottom:4px"><span style="font-weight:700;font-size:24px">{"Onze voorspelling" if ok else "Aftrap" if d.get("tijd") else ""}</span><span class="p" style="margin-top:6px;font-size:{f}px;line-height:1.06;letter-spacing:-.05em;white-space:nowrap">{mid}</span></div>
    {f'<div class="a" style="left:450px;width:300px;top:424px;display:flex;flex-direction:column;align-items:center;gap:9px;font-weight:600;font-size:30px;line-height:1.25"><span>Gelijkspel</span>{_oddje(*Q[1], 66)}</div>' if Q else ""}
    <div class="a" style="left:48px;right:48px;bottom:{22 if voor else 30}px;display:flex;justify-content:space-between;align-items:center">{LOGO(39)}<span style="text-align:right;font-weight:600;font-size:{22 if voor else 24}px;line-height:1.3;color:#C3CDD5">{f"{E(voor)}<br>" if voor else ""}{KSA}</span></div></div>'''

def actie(d):
    """actie van een bookmaker bij een duel (1-1-2027, TOTO 50x in het Telegram-kanaal): zelfde rustige kaart. merkbeeld = wit logo (bestand), label, groot, onder, vooraf = voorwaarden onderin"""
    return _duel({**d, "links": f'<img src="{E(d["merkbeeld"])}" style="height:{d.get("merkhoog", 44)}px;display:block">'}, f'''<div class="a" style="left:410px;width:380px;top:132px;height:244px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center"><span style="font-weight:600;font-size:26px;color:#D3DCE3">{E(d["label"])}</span><span class="p" style="margin-top:8px;font-size:132px;line-height:1.08;letter-spacing:-.045em;white-space:nowrap">{E(d["groot"])}</span><span style="margin-top:10px;font-weight:600;font-size:26px;color:#D3DCE3">{E(d["onder"])}</span></div>''')

def m_veld(b, h):
    """motief: een groot, kloppend voetbalveld schuin over de achtergrond"""
    s = 15.5; return f'<g transform="rotate(-17 {b / 2} {h / 2}) translate({b / 2 - 52.5 * s:.0f} {h / 2 - 34 * s:.0f})" fill="none" stroke-width="5" stroke-linejoin="round">' + "".join('<polyline points="' + " ".join(f"{x * s:.1f},{y * s:.1f}" for x, y in P) + '"/>' for P in lijnen()) + f'<circle cx="{52.5 * s}" cy="{34 * s}" r="8" fill="currentColor"/></g>'
def achter(b, h, motief, bx, br, hoek=.3, sterk=.055):
    """bx = linkerkant van de lichtbaan onderaan, br = breedte"""
    t = motief(b, h); X = lambda e, y: f"{bx + e + (h - y) * hoek:.0f},{y}"; p = f"{X(0, 0)} {X(br, 0)} {X(br, h)} {X(0, h)}"
    return f'''<svg class="a" style="inset:0" width="{b}" height="{h}"><defs><linearGradient id="lb" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="#169A47" stop-opacity="0"/><stop offset=".78" stop-color="#22B95A" stop-opacity=".42"/><stop offset="1" stop-color="#5BE08F" stop-opacity=".62"/></linearGradient><radialGradient id="gl" cx=".62" cy=".5" r=".75"><stop offset="0" stop-color="#0F3A24"/><stop offset=".55" stop-color="#0B1B19"/><stop offset="1" stop-color="#0A1017"/></radialGradient><clipPath id="cb"><polygon points="{p}"/></clipPath></defs><rect width="{b}" height="{h}" fill="url(#gl)"/>
    <g fill="#fff" stroke="#fff" stroke-width="0" opacity="{sterk}">{t}</g><polygon points="{p}" fill="url(#lb)"/><g clip-path="url(#cb)" fill="#5BE08F" stroke="#5BE08F" stroke-width="0" opacity=".6">{t}</g><path d="M{X(br, 0)}L{X(br, h)}" stroke="#A9F5C4" stroke-width="3" stroke-opacity=".85"/></svg>'''
def schil(w, bg, stijl, body, pad=.062): return f'<div class="a" style="width:{w}px;border-radius:{w * .062:.0f}px;padding:{w * pad:.0f}px;overflow:hidden;background:{bg};box-shadow:0 {w * .07:.0f}px {w * .15:.0f}px rgba(0,0,0,.6),inset 0 0 0 1.5px rgba(255,255,255,.14);{stijl}">{body}</div>'
KL3 = {"W": "#22A355", "G": "#66757F", "V": "#CB4A40"}
def _donker(k, d): return hx(meng(k, (20, 29, 39), d))
def vormkaart(naam, rijen, k, rechts, w, stijl):
    """laatste vijf duels van een club: letter aan de buitenkant van de waaier, daarnaast de uitslag; nieuwste bovenaan"""
    R = "".join(f'<div style="display:flex;align-items:center;gap:{w * .045:.0f}px;{"flex-direction:row-reverse;" if rechts else ""}height:{w * .165:.0f}px;border-top:1.5px solid rgba(255,255,255,.12)"><b class="p" style="flex:none;width:{w * .115:.0f}px;height:{w * .115:.0f}px;border-radius:{w * .032:.0f}px;background:{KL3[x[0]]};display:flex;align-items:center;justify-content:center;font-size:{w * .062:.0f}px">{x[0]}</b><b class="p" style="flex:none;font-size:{w * .076:.0f}px;white-space:nowrap">{E(x[1])}</b></div>' for x in rijen[:5])
    kop_ = f'<div style="margin-bottom:{w * .05:.0f}px;{"text-align:right;" if rechts else ""}"><b class="p" style="display:block;font-size:{w * min(.092, 1.1 / max(1, len(naam))):.0f}px;line-height:1.2;white-space:nowrap">{E(naam)}</b><span style="display:block;font-size:{w * .058:.0f}px;font-weight:600;color:#D7E0E7">Laatste {len(rijen[:5])} duels</span></div>'
    return schil(w, f"radial-gradient(120% 80% at {'100%' if rechts else '0'} 0,{hx(k)} 0,{_donker(k, .35)} 30%,{_donker(k, .86)} 68%,#141D27 88%)", stijl, kop_ + R)
def tips(d):
    """wedtip-pagina (31-12-2026, optie 2, gekozen door Jasper): links het duel, rechts een waaier met de vorm van beide clubs en onze wedtip(s) voorop. d["vh"]/d["va"] = [(letter, uitslag)], mag ontbreken."""
    h, a = kl(d); T = [(*t, "")[:3] for t in d["tips"][:4]]; n = len(T); kh, ka = (hx(meng(k, INKT, .3 if lum(k) > .3 else 0)) for k in (h, a))
    w, links, top, fs, q, rh = {1: (344, 706, 112, 33, 84, 0), 2: (446, 655, 136, 26, 60, 132), 3: (470, 643, 126, 25, 56, 104), 4: (490, 633, 122, 21, 50, 80)}[n]; br = oddbreed(q, [t[1] for t in T], [t[2] for t in T])
    vak = lambda o, m: oddvak(o, q, br, m).replace("background:rgba(255,255,255,.07)", "background:rgba(10,16,23,.6)")
    clubs = lambda m, r: f'<div style="display:flex;align-items:center;justify-content:{r}">{beeld(d["hl"], d["h"], m, h)}{beeld(d["al"], d["a"], m, a)}</div>'
    if n == 1:
        t, o, m = T[0]; body = f'''{clubs(112, "space-around")}<div style="margin-top:18px;text-align:center;font-size:23px;font-weight:600;color:#D7E0E7">Onze wedtip</div>
        <div style="height:128px;display:flex;align-items:center;justify-content:center"><div class="p fit" data-h="106" style="width:100%;font-size:{fs}px;line-height:1.2;letter-spacing:-.015em;text-align:center;text-wrap:balance">{E(tip_nl(t))}</div></div><div style="display:flex;justify-content:center;margin-top:4px">{vak(o, m)}</div>'''
    else:
        rij = "".join(f'<div style="display:flex;align-items:center;gap:18px;height:{rh}px;border-top:1.5px solid rgba(255,255,255,.14)"><span class="p fit" data-h="{rh - 12}" style="flex:1;min-width:0;font-size:{fs}px;font-weight:600;line-height:1.2;letter-spacing:-.01em;text-wrap:balance">{E(tip_nl(t))}</span>{vak(o, m)}</div>' for t, o, m in T)
        body = f'<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:14px"><b class="p" style="font-size:25px">Onze {n} wedtips</b><span style="display:flex;gap:10px">{beeld(d["hl"], d["h"], 50, h)}{beeld(d["al"], d["a"], 50, a)}</span></div>{rij}'
    g = 72 if n == 1 else 46; voor = schil(w, f"radial-gradient(76% {g}% at 0 0,{kh} 0,transparent 100%),radial-gradient(76% {g}% at 100% 0,{ka} 0,transparent 100%),#141D27", f"left:{links}px;top:{top}px", body, .06 if n == 1 else .05)
    vorm = "".join(vormkaart(kortnaam(d[c]), d[v] if n == 1 else [(x[0], "") for x in d[v]], k, r, 300, s) for c, v, k, r, s in (("h", "vh", h, 0, "left:578px;top:52px;transform:rotate(-7deg)"), ("a", "va", a, 1, "right:22px;top:52px;transform:rotate(7deg)")) if d.get(v))
    return f'''<div class="k" style="width:1200px;height:630px">{achter(1200, 630, m_veld, 560, 260)}<div class="a" style="inset:0;background:linear-gradient(90deg,rgba(10,16,23,.88) 0,rgba(10,16,23,.7) 40%,transparent 62%),linear-gradient(0deg,#0A1017 0,#0A1017 13%,rgba(10,16,23,0) 26%)"></div>{vorm}{voor}
    <div class="a" style="left:48px;top:44px;display:flex;align-items:center;gap:16px;font-weight:700;font-size:26px">{clogo(d["cl"], 54, 42) if d.get("cl") else ""}<span>{E(d.get("comp") or "")}</span></div>
    <div class="a" style="left:48px;top:132px;width:520px;height:216px;display:flex;flex-direction:column;justify-content:center">{"".join(f'<div class="p fit" data-een="30" style="width:503px;font-size:82px;line-height:1.16;letter-spacing:-.042em;margin-left:-3px;padding-bottom:0">{E(netnaam(x))}</div>' for x in (d["h"], d["a"]))}</div>
    <div class="a" style="left:48px;top:372px;width:500px"><b class="p" style="display:block;font-size:40px;line-height:1.2;letter-spacing:-.02em">{E(d.get("wanneer") or "")}</b><span style="display:block;margin-top:10px;font-weight:600;font-size:27px;color:#C9D3DC">{"Wedtip" if n == 1 else "Wedtips"} met uitleg en de hoogste odd</span></div>
    <div class="a" style="left:48px;right:48px;bottom:32px;display:flex;justify-content:space-between;align-items:center">{LOGO(36)}<span style="font-weight:600;font-size:20px;color:#A9B5BF">{ODD}{KSA}</span></div></div>'''
KORT = {"queens park rangers": "QPR", "west bromwich albion": "West Brom", "borussia mönchengladbach": "Gladbach", "paris saint germain": "PSG", "manchester united": "Man United", "manchester city": "Man City", "tottenham hotspur": "Tottenham", "wolverhampton wanderers": "Wolves", "nottingham forest": "Forest", "eintracht frankfurt": "Frankfurt", "bayer leverkusen": "Leverkusen", "borussia dortmund": "Dortmund", "sheffield wednesday": "Sheff. Wed.", "sheffield united": "Sheff. United", "brighton & hove albion": "Brighton", "central coast mariners": "Central Coast", "preston north end": "Preston", "western sydney wanderers": "Western Sydney"}
def kortnaam(n):
    h = re.search(r"\(([A-Z]{2,5})\)$", n); k = h[1] if h else KORT.get(n.lower())
    if k: return k
    m = re.sub(r"\s+(United|City|FC|CF|Town|Athletic|Rovers|County|Wanderers|Hotspur)$", "", n); return m if len(n) > 14 and m not in ("Manchester", "Sheffield", "Bristol") else n

# ------------------------------------------------------------------ wedtips in een artikel (NBA, NHL, tennis, darts); 31-12-2026 in de nieuwe standaard: speelveld van de sport, groene lichtbaan, een rijke kaart per tip
SPORTKL = {"nba": dict(atl="C8102E", bos="00743A", bkn="33363B", cha="00788C", chi="CE1141", cle="7A0C35", dal="00538C", den="1A3D7C", det="1D42BA", gs="1D428A", hou="CE1141", ind="0B3B78", lac="C8102E", lal="552583", mem="4A6594", mia="98002E", mil="00572C", min="16436E", no="12355B", ny="006BB6", okc="007AC1", orl="0077C0", phi="006BB6", phx="4B2A8C", por="C62B30", sac="5A2D81", sa="59636C", tor="CE1141", utah="3A2A7A", wsh="1B3F7A"),
  "nhl": dict(ana="D9581E", bos="A9781A", buf="003E9C", car="C40F1E", cbj="17407F", cgy="C8102E", chi="C20E28", col="6F263D", dal="006847", det="CE1126", edm="12478C", fla="B9152B", la="59636C", min="1C5B41", mtl="AF1E2D", nj="C8102E", nsh="A67C12", nyi="00539B", nyr="0038A8", ott="B51E2B", phi="D8481A", pit="A9801A", sea="1B5B78", sj="006D75", stl="0A3E9C", tb="0B3A8C", tor="0A3C8C", utah="3A86AD", van="0A4A80", vgk="8A7341", wpg="17457F", wsh="B9152B")}
VLAGKL = {"nl": "D9560B", "gb-eng": "B3202C", "gb-sct": "0B4FA0", "gb-wls": "B3202C", "gb": "1B3C8C", "gb-nir": "B3202C", "ie": "13804D", "es": "B32028", "it": "137A48", "rs": "A8323A", "de": "8A6A12", "be": "8A6A12", "fr": "1B3C8C", "us": "1B3C8C", "au": "1B3C8C", "ca": "B3202C", "ch": "B3202C", "at": "B3202C", "pl": "B3202C", "cz": "1B4C8C", "ru": "1B4C9C", "gr": "1B5CA8", "no": "B3202C", "dk": "B3202C", "se": "0B5C9C", "ar": "4A8CC0", "br": "0B7A3C", "jp": "B3202C", "kz": "0B8CA0", "za": "0B6A44", "lv": "7A1B2B", "ph": "1B4CA8", "sg": "B3202C"}
def sportkleur(src, terug="#33424E"):
    m = re.search(r"(nba|nhl)-([a-z]+)\.png", src or ""); v = re.search(r"/flags/([a-z-]+)\.svg", src or "")
    return rgb("#" + SPORTKL[m[1]][m[2]] if m and m[2] in SPORTKL[m[1]] else "#" + VLAGKL[v[1]] if v and v[1] in VLAGKL else terug if v or m else hx(clubkleur(re.search(r"/teams/(\d+)", src)[1] if "/teams/" in src else None, bron(src))))
def _motief(vb, s, inhoud, dik=4.5, hoek=-17):
    """speelveld in echte maten, schuin over de achtergrond (net als m_veld)"""
    return lambda b, h: f'<g transform="rotate({hoek} {b / 2} {h / 2}) translate({b / 2 - vb[0] / 2 * s:.0f} {h / 2 - vb[1] / 2 * s:.0f}) scale({s})" fill="none" stroke-width="{dik / s:.4f}" stroke-linejoin="round">{inhoud}</g>'
def _spiegel(b, x): return f'<g>{x}</g><g transform="translate({b} 0) scale(-1 1)">{x}</g>'
_cir = lambda x, y: f'<circle cx="{x}" cy="{y}" r="4.57"/><circle cx="{x}" cy="{y}" r=".32"/>'
MOTIEF = {"nba": _motief((28.65, 15.24), 58, '<path d="M0 0H28.65V15.24H0Z"/>' + _spiegel(28.65, '<path d="M0 .91H4.32A7.24 7.24 0 0 1 4.32 14.33H0M0 5.18H5.79V10.06H0"/><circle cx="5.79" cy="7.62" r="1.83"/><path d="M1.22 6.4H1.6A1.22 1.22 0 0 1 1.6 8.84H1.22M1.22 6.7V8.54"/><circle cx="1.6" cy="7.62" r=".23"/>') + '<path d="M14.325 0V5.79M14.325 9.45V15.24"/><circle cx="14.325" cy="7.62" r="1.83"/>'),
  "nhl": _motief((60.96, 25.9), 30, '<rect width="60.96" height="25.9" rx="8.53"/>' + _spiegel(60.96, f'<path d="M22.86 0V25.9M3.35 1.75V24.15"/>{_cir(9.45, 6.24)}{_cir(9.45, 19.66)}<circle cx="24.38" cy="6.24" r=".32"/><circle cx="24.38" cy="19.66" r=".32"/><path d="M3.35 11.12A1.83 1.83 0 0 1 3.35 14.78M3.35 12.04H2.23V13.86H3.35"/>') + '<path d="M30.48 0V8.38M30.48 17.52V25.9"/><circle cx="30.48" cy="12.95" r="4.57"/>'),
  "tennis": _motief((23.77, 10.97), 66, '<path d="M0 0H23.77V10.97H0Z"/>' + _spiegel(23.77, '<path d="M0 1.37H11.885M0 9.6H11.885M5.485 1.37V9.6M5.485 5.485H11.885M0 5.485H.3"/>') + '<path d="M11.885 -.91V11.88"/>'),
  "darts": _motief((451, 451), 2.5, '<circle cx="225.5" cy="225.5" r="225.5"/>' + "".join(f'<circle cx="225.5" cy="225.5" r="{r}"/>' for r in (170, 162, 107, 99, 15.9, 6.35)) + "".join(f'<path d="M225.5 209.6V55.5" transform="rotate({9 + 18 * i} 225.5 225.5)"/>' for i in range(20)), 4, 0)}
def _tipdelen(r, m, vlagrand=4):
    """logo's (of ronde vlaggen) en de kleuren van beide kanten"""
    L = list(r[0]); K = [meng(k, INKT, .3 if lum(k) > .3 else .04) for k in map(sportkleur, L)]; K = (K * 2)[:2] if K else [rgb("#169A47")] * 2
    ico = lambda x, k: (f'<span style="flex:none;width:{round(m * .86)}px;height:{round(m * .86)}px;margin:{round(m * .07)}px;border-radius:50%;overflow:hidden;box-shadow:0 10px 22px rgba(0,0,0,.4),0 0 0 {vlagrand}px rgba(255,255,255,.92)"><img src="{E(x)}" style="display:block;width:100%;height:100%;object-fit:cover"></span>' if "/flags/" in x else beeld(x.replace("file://", ""), "", m, k))
    return "".join(ico(x, k) for x, k in zip(L, K)), K, len(L)
_oddv = lambda r, q, br=0: oddvak(r[3], q, br, r[4]).replace("background:rgba(255,255,255,.07)", "background:rgba(10,16,23,.62)") if r[3] else ""
def _duelregel(t, los):
    """"Stars – Rangers, 03:00 uur" -> op een smalle kaart het duel en de tijd onder elkaar"""
    m = re.match(r"^(.+?), (\d\d:\d\d uur.*)$", t); return f"{E(m[1])}<br>{E(m[2])}" if m and los else E(t)
def tipkaart(r, w, h, stijl, n):
    """een kaart per wedtip: beide ploegen (of vlaggen) in hun eigen kleur, de tip, het duel met de tijd en de odd met bookmaker. r = (logo's, tip, onder, odd, bookmaker)"""
    m = {1: 118, 2: 124, 3: 116}.get(n, 92); beide, K, nl_ = _tipdelen(r, m); d = (20, 29, 39)
    return schil(w, f"radial-gradient(80% 82% at 0 0,{hx(K[0])} 0,{hx(meng(K[0], d, .4))} 45%,transparent 100%),radial-gradient(80% 82% at 100% 0,{hx(K[1])} 0,{hx(meng(K[1], d, .4))} 45%,transparent 100%),#141D27", f"height:{h}px;display:flex;flex-direction:column;{stijl}", f'''<div style="flex:none;display:flex;align-items:center;justify-content:{"space-around" if nl_ > 1 else "center"}">{beide}</div>
      <div style="flex:1;min-height:0;display:flex;flex-direction:column;justify-content:center;text-align:center"><div class="p fit" data-h="{ {1: 62, 2: 56, 3: 46}.get(n, 74)}" style="font-size:{ {1: 54, 2: 50, 3: 38}.get(n, 29)}px;line-height:1.14;letter-spacing:-.025em;text-wrap:balance;padding-bottom:0">{E(nl(tip_nl(r[1])))}</div><div class="fit" data-h="{ {1: 72, 2: 72, 3: 62}.get(n, 54)}" style="margin-top:6px;font-size:{ {1: 28, 2: 26, 3: 23}.get(n, 20)}px;font-weight:600;line-height:1.3;color:#D7E0E7;padding-bottom:0">{_duelregel(r[2], n > 2)}</div></div>
      <div style="flex:none;display:flex;justify-content:center">{_oddv(r, {1: 78, 2: 74, 3: 70}.get(n, 60))}</div>''', .03 if n == 1 else .045)
def _sport(d, merk): return d.get("sport") or ("nba" if "nba-" in merk else "nhl" if "nhl-" in merk else "darts" if "dart" in merk or "pdc" in merk else "tennis")
def lijst(d):
    """liggende deelkaart met 1 tot 4 wedtips. d: merk (logo van de competitie), titel, sub, samen (combi-odd, mag leeg), sport (nba, nhl, tennis, darts), rijen [(logo's, tip, onder, odd, bookmaker)]"""
    R = [(*r, "")[:5] for r in d["rijen"][:4]]; n = len(R)
    P = {1: [(760, 220, 0, 0)], 2: [(548, 46, -2.6, 6), (548, 606, 2.6, 6)], 3: [(376, 28, -3.4, 10), (376, 796, 3.4, 10), (388, 406, 0, 0)], 4: [(290, 26, -3.4, 12), (290, 884, 3.4, 12), (290, 312, -1.2, 0), (290, 598, 1.2, 0)]}[n]; volg = {3: (0, 2, 1), 4: (0, 3, 1, 2)}.get(n, range(n))
    kaarten = "".join(tipkaart(R[i], w, 360, f"left:{x}px;top:{162 + y}px;transform:rotate({g}deg)", n) for i, (w, x, g, y) in zip(volg, P)); s = d.get("samen")
    return f'''<div class="k" style="width:1200px;height:630px">{achter(1200, 630, MOTIEF.get(_sport(d, d["merk"]), m_veld), 520, 300, .3, .13)}<div class="a" style="inset:0;background:linear-gradient(180deg,rgba(10,16,23,.6) 0,rgba(10,16,23,.2) 30%,transparent 46%,transparent 78%,#0A1017 94%)"></div>{kaarten}
    <div class="a" style="left:48px;right:48px;top:30px;height:108px;display:flex;align-items:center;gap:26px"><span class="cl" style="flex:none;width:104px;height:104px;border-radius:25px;{"background:#0A1017;box-shadow:inset 0 0 0 1.5px rgba(255,255,255,.18)" if d.get("merk_donker") else ""}"><img src="{E(d["merk"])}" style="width:80px;height:80px"></span>
      <span style="flex:1;min-width:0"><span class="p fit" style="display:block;font-size:70px;line-height:1.06;letter-spacing:-.04em;white-space:nowrap;overflow:hidden;padding-bottom:0">{E(d["titel"])}</span><span style="display:block;margin-top:4px;font-weight:600;font-size:28px;color:#D7E0E7">{E(d["sub"])}</span></span>
      {f'<span style="flex:none;text-align:right"><span style="display:block;font-weight:600;font-size:25px;color:#D7E0E7">Samen</span><b class="p" style="display:block;font-size:66px;line-height:1.05;letter-spacing:-.03em;color:#5BE08F">{E(nl(s))}</b></span>' if s else ""}</div>
    <div class="a" style="left:48px;right:48px;bottom:22px;display:flex;justify-content:space-between;align-items:center">{LOGO(34)}<span style="font-weight:600;font-size:20px;color:#A9B5BF">{ODD}{KSA}</span></div></div>'''
def lijst_staand(d):
    """staande deelkaart (1080x1350) voor de groep en Instagram: titel, sub, sport, url, groepen [{merk, kop, samen, rijen}] met samen hooguit 6 tips"""
    G = d["groepen"]; n = sum(len(g["rijen"]) for g in G); kopjes = len(G) > 1; kh = 82 if kopjes else 0; ruimte = 1350 - (338 if kopjes else 356) - 104; hg = min(190, (ruimte - kh * len(G)) // n - 16); m = min(112, hg - 30); q = min(88, hg - 52); br = max(oddbreed(q, [r[3] for g in G for r in g["rijen"]], [r[4] for g in G for r in g["rijen"]]), 0); u = ""
    for g in G:
        if kopjes: u += f'''<div style="height:{kh}px;display:flex;align-items:center;gap:16px;padding-top:6px"><span class="cl" style="flex:none;width:58px;height:58px;border-radius:15px"><img src="{E(g["merk"])}" style="width:44px;height:44px"></span><b class="p" style="font-size:38px;letter-spacing:-.02em">{E(g["kop"])}</b>{f'<span style="margin-left:auto;font-weight:600;font-size:28px;color:#D7E0E7">Samen <b class="p" style="margin-left:8px;font-size:40px;color:#5BE08F">{E(nl(g["samen"]))}</b></span>' if g.get("samen") else ""}</div>'''
        for r in g["rijen"]:
            r = (*r, "")[:5]; beide, K, _ = _tipdelen(r, m); c = (20, 29, 39)
            u += f'''<div style="height:{hg}px;margin-bottom:16px;border-radius:28px;padding:0 24px 0 20px;display:flex;align-items:center;gap:24px;box-shadow:0 16px 34px rgba(0,0,0,.42),inset 0 0 0 1.5px rgba(255,255,255,.14);background:radial-gradient(34% 190% at 0 50%,{hx(K[0])} 0,{hx(meng(K[0], c, .3))} 45%,transparent 100%),radial-gradient(30% 170% at 31% 50%,{hx(meng(K[1], c, .1))} 0,{hx(meng(K[1], c, .5))} 48%,transparent 100%),#141D27"><span style="flex:none;display:flex;gap:14px">{beide}</span>
            <span style="flex:1;min-width:0"><b class="p fit" data-h="{hg - 60}" style="display:block;font-size:42px;line-height:1.12;letter-spacing:-.025em;text-wrap:balance;padding-bottom:0;text-shadow:0 2px 12px rgba(10,16,23,.45)">{E(nl(tip_nl(r[1])))}</b><span class="fit" data-h="62" style="display:block;margin-top:5px;font-weight:600;font-size:25px;line-height:1.25;color:#DCE4EA;padding-bottom:0;text-shadow:0 1px 8px rgba(10,16,23,.6)">{E(r[2])}</span></span>{_oddv(r, q, br)}</div>'''
    return f'''<div class="k" style="width:1080px;height:1350px">{achter(1080, 1350, MOTIEF.get(_sport(d, G[0]["merk"]), m_veld), 250, 330, .3, .12)}<div class="a" style="inset:0;background:linear-gradient(180deg,rgba(10,16,23,.8) 0,rgba(10,16,23,.45) 24%,transparent 40%,transparent 82%,#0A1017 95%)"></div>
    <div class="a" style="left:64px;right:64px;top:54px;display:flex;justify-content:space-between;align-items:center">{LOGO(46)}<span style="font-weight:700;font-size:27px;color:#C9D3DC">{E(d["hoek"])}</span></div>
    <div class="a" style="left:64px;right:64px;top:128px;height:150px;display:flex;flex-direction:column;justify-content:center"><div class="p fit" style="font-size:136px;line-height:1.04;letter-spacing:-.045em;margin-left:-7px;white-space:nowrap;padding-bottom:0">{E(d["titel"])}</div></div><div class="a" style="left:64px;right:64px;top:274px;font-weight:600;font-size:33px;color:#E3EAEF">{E(d["sub"])}</div>
    <div class="a" style="left:64px;right:64px;top:{338 if kopjes else 356}px">{u}</div>
    <div class="a" style="left:64px;right:64px;bottom:38px;display:flex;justify-content:space-between;align-items:center"><b class="p" style="font-size:31px">{E(d.get("url", "bet-experts.nl"))}</b><span style="font-weight:600;font-size:22px;color:#A9B5BF">{ODD}{KSA}</span></div></div>'''

# ------------------------------------------------------------------ de overige soorten in de nieuwe standaard (31-12-2026; vorige versie: backups/deelkaart-soorten-2026-12-31/ontwerp.py)
def _lees(u):
    """data-URI of file:// in dezelfde kluis als de clublogo's: dan werken punten(), uit_logo() en groter() er ook op"""
    import base64, hashlib, io, urllib.parse
    from PIL import Image
    u = str(u or ""); u = urllib.parse.unquote(u[7:]) if u.startswith("file://") else u
    if u.startswith("data:") and u not in _logo:
        try:
            b = base64.b64decode(u.split(",", 1)[1]); im = Image.open(io.BytesIO(b)).convert("RGBA"); im.thumbnail((90, 90))
            _byt[u] = b; _ruw[u] = hashlib.md5(b).hexdigest()[:10]; _dim[u] = im.size; _logo[u] = [im.getpixel((x, y)) for y in range(im.height) for x in range(im.width)]
        except Exception: _logo[u] = []
    return u
KLEUR_BIJ = {}                                                                  # beeld -> kleur van de kaart, voor witte logo's (gevuld door paginas.comp)
def _merkkleur(u):
    """kleur voor de kaarten achter een icoon: de achtergrond van het icoon, en bij wit of zwart de sterkste kleur uit het logo zelf (goud alleen als er niets anders is)"""
    import colorsys
    if u in KLEUR_BIJ: return veld(rgb(KLEUR_BIJ[u]), 3.2)
    P = [p for p in punten(u) if p[3] > 200]; vak = {}
    if not P: return rgb("#169A47")
    h = punten(u)[0]
    if h[3] > 200 and min(h[:3]) < 225 and max(h[:3]) > 60: return veld(h[:3], 3.2)
    for p in P:
        t, s, v = colorsys.rgb_to_hsv(*(x / 255 for x in p[:3]))
        if s > .42 and v > .24: vak.setdefault(int(t * 12 + .5) % 12, []).append(p[:3])
    if not vak or max(map(len, vak.values())) < len(P) * .008: return (58, 70, 82)
    w = max(vak, key=lambda q: len(vak[q]) * (.3 if q in (1, 2) and len(vak) > 1 else 1)); F = sorted(vak[w], key=lambda p: max(p) - min(p), reverse=True)[:max(1, len(vak[w]) // 2)]
    return veld(tuple(sorted(p[i] for p in F)[len(F) // 2] for i in (0, 1, 2)), 3.2)
_clublogo = lambda *a: beeld(*a)
_doorzichtig = lambda u: bool(punten(u)) and sum(p[3] < 60 for p in punten(u)) > len(punten(u)) * .08
_leegwit = lambda u: bool(punten(u)) and all(min(p[:3]) > 236 for p in punten(u))                             # wit logo op een witte tegel (Juventus): niets te zien
_tint = lambda k: meng(k, INKT, .32 if lum(k) > .3 else .06)
def _bg(k, vol=0):
    """vlak van een kaart: kleur in de hoek, naar donker; vol = meer kleur (kaart met grote letters)"""
    k = _tint(k); return f"radial-gradient(140% 130% at 86% 0,{hx(meng(k, WIT, .06))} 0,{hx(k)} 26%,{_donker(k, .42)} 66%,{_donker(k, .74)} 100%)" if vol else f"radial-gradient(120% 95% at 88% 0,{hx(k)} 0,{_donker(k, .3)} 28%,{_donker(k, .8)} 68%,#141D27 92%)"
RING = "inset 0 0 0 1.5px rgba(255,255,255,.16)"
def _kaart(x, y, w, h, hoek, bg, body="", stijl="", rond=0):
    return f'<div class="a" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:{rond or 34}px;overflow:hidden;background:{bg};box-shadow:0 26px 54px rgba(0,0,0,.55),{RING};transform:rotate({hoek}deg);{stijl}">{body}</div>'
def _tegelbeeld(u, m, r=.24, hoek=0, stijl=""):
    """vierkant icoon als kaartje; het randje ligt over het beeld heen"""
    return f'<span class="a" style="width:{m}px;height:{m}px;border-radius:{m * r:.0f}px;overflow:hidden;box-shadow:0 20px 40px rgba(0,0,0,.5);transform:rotate({hoek}deg);{stijl}">{f'<i class="a" style="inset:0;background:{"#1B2733" if sum(min(p[:3]) > 215 for p in punten(u) if p[3] > 140) > .8 * sum(p[3] > 140 for p in punten(u)) else "#fff"}"></i><img class="a" src="{groter(u)}" style="left:13%;top:13%;width:74%;height:74%;object-fit:contain">' if _doorzichtig(u) else f'<img src="{groter(u) if punten(u) and not u.startswith("data:") else E(u)}" style="display:block;width:100%;height:100%">'}<i class="a" style="inset:0;border-radius:inherit;box-shadow:inset 0 0 0 1.5px rgba(255,255,255,.2)"></i></span>'
MOTIEF |= {"casino": _motief((450, 450), 2.6, '<circle cx="225" cy="225" r="225"/>' + "".join(f'<circle cx="225" cy="225" r="{r}"/>' for r in (208, 158, 112, 34, 14)) + "".join(f'<path d="M225 17V113" transform="rotate({i * 360 / 37:.3f} 225 225)"/>' for i in range(37)) + "".join(f'<path d="M225 191V113" transform="rotate({45 + 90 * i} 225 225)"/>' for i in range(4)), 4, 0),
  "ring": _motief((20, 20), 50, "".join('<path d="M' + "L".join(f"{10 + r * __import__('math').cos(__import__('math').radians(22.5 + 45 * i)):.3f} {10 + r * __import__('math').sin(__import__('math').radians(22.5 + 45 * i)):.3f}" for i in range(8)) + 'Z"/>' for r in (10, 9.3, 8.7)) + '<circle cx="10" cy="10" r="2.3"/><path d="M8.6 7.2V8.4M11.4 7.2V8.4M8.6 11.6V12.8M11.4 11.6V12.8"/>', 4.5, -9)}
_WOORD = (("darts", r"dart|180'er|big fish"), ("nba", r"basketb|\bnba\b"), ("nhl", r"ijshockey|\bnhl\b"), ("tennis", r"tennis|wimbledon|roland garros|australian open|us open|six kings|\batp\b|\bwta\b"), ("ring", r"\bufc\b|glory|boks|fury|vechtsport"),
  ("casino", r"casino|slot|roulette|blackjack|baccarat|bingo|poker|\brtp\b|crazy time|pirots|gokkast|rondspelen|goksite|vergunning"))
def _onderwerp(d, *t):
    """motief op de achtergrond bij het onderwerp; zelf kiezen kan met d["motief"] (veld, darts, nba, nhl, tennis, ring, casino)"""
    t = " ".join(str(x) for x in t).lower().replace("\u00ad", ""); return MOTIEF.get(d.get("motief") or next((m for m, p in _WOORD if re.search(p, t)), ""), m_veld)
def _blad(motief, body, voet, sterk=.075, bx=560, br=260, odds="", dicht=40):
    """de vaste opzet: donker, motief, schuine groene lichtbaan, onderin logo, adres en de Ksa-regel"""
    return f'''<div class="k" style="width:1200px;height:630px">{achter(1200, 630, motief, bx, br, .3, sterk)}<div class="a" style="inset:0;background:linear-gradient(90deg,rgba(10,16,23,.9) 0,rgba(10,16,23,{.72 if dicht < 45 else .84}) {dicht}%,transparent {dicht + 24}%),linear-gradient(0deg,#0A1017 0,#0A1017 12%,rgba(10,16,23,0) 25%)"></div>{body}
    <div class="a" style="left:48px;right:48px;bottom:30px;display:flex;justify-content:space-between;align-items:center;gap:26px">{LOGO(36)}<b class="fit" style="flex:0 1 auto;min-width:0;padding-bottom:0;font-weight:700;font-size:25px;white-space:nowrap;overflow:hidden">{E(voet)}</b><span style="flex:none;font-weight:600;font-size:21px;color:#A9B5BF;white-space:nowrap">{odds}{KSA}</span></div></div>'''
def _titel(t, maat, hoog, breed, sub="", submaat=30, extra=""):
    """titel links uitgelijnd, regel eronder, verticaal in het midden van het vrije vlak"""
    return f'''<div class="a" style="left:48px;top:0;width:{breed}px;height:548px;display:flex;flex-direction:column;justify-content:center"><div class="p fit" data-h="{hoog}" style="font-size:{maat}px;line-height:1.06;letter-spacing:-.036em;margin-left:-3px;padding-bottom:0;text-wrap:balance">{t}</div>
      {f'<div style="margin-top:24px;max-width:{min(breed, 560)}px;font-weight:600;font-size:{submaat}px;line-height:1.38;color:#E3EAEF;text-wrap:balance">{sub}</div>' if sub else ""}{extra}</div>'''
_tekst = lambda t: html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<br\s*/?>", " ", str(t)))).strip()
_kaal = lambda t: E(_tekst(t))

# ------------------------------------------------------------------ artikel met een kerngetal en drie feiten (KAART-dict uit live-kijken-agent/specials)
def feiten(d):
    """kop (mag <br>/<em>), eyebrow, stand, gap (het getal), gap_label, gap_sub, regels [(naam, waarde, toelichting, bookmaker)], logo, kleur 'groen' of leeg (= rood, een tekort).
    Links de titel met de regels, rechts het kerngetal groot op een schuine kaart."""
    G = (22, 154, 71) if d.get("kleur", "groen") == "groen" else (196, 32, 46); R = [(*r, "")[:4] for r in d["regels"][:4]]; n = len(R); hg = {1: 124, 2: 108, 3: 94, 4: 76}.get(n, 94); q = min(64, hg - 20)
    T = []
    for a, b, c, bm in R:                                                                                  # "Gawlas +2,5 sets 1,66" -> de tip vooraan, de odd in een vak
        a, b, c = _kaal(a), _kaal(b), _kaal(c); m = re.match(r"(.*\S)\s+@?(\d{1,2}[.,]\d\d)$", b); m = None if m and re.search(r"(\d[.,]\d\d\s*[–-]|[€£$]|vanaf)$", m[1]) else m
        T.append((m[1], " · ".join(x for x in (a, c) if x), m[2], bm) if m else (a, c, None, b))
    odd = [t for t in T if t[2]]; br = oddbreed(q, [t[2] for t in odd], [t[3] for t in odd]) if odd else 0
    rij = "".join(f'''<div style="display:flex;align-items:center;gap:24px;height:{hg}px;border-top:1.5px solid rgba(255,255,255,.16)"><span style="flex:1;min-width:0"><b class="p fit" style="display:block;font-size:{28 if len(html.unescape(c)) > 46 and n < 4 else 34 if n < 4 else 30}px;line-height:1.2;letter-spacing:-.02em;padding-bottom:0;white-space:nowrap;overflow:hidden">{nl(a)}</b>{f'<span class="fit"{" data-h=54" if len(html.unescape(c)) > 46 and n < 4 else ""} style="display:block;margin-top:2px;font-weight:600;font-size:{21 if len(html.unescape(c)) > 46 and n < 4 else 23}px;line-height:1.25;color:#B9C5CE;padding-bottom:0;{"text-wrap:pretty" if len(html.unescape(c)) > 46 and n < 4 else "white-space:nowrap;overflow:hidden"}">{nl(c)}</span>' if c else ""}</span>
      {oddvak(o, q, br, w).replace("background:rgba(255,255,255,.07)", "background:rgba(10,16,23,.62)") if o else f'<b class="p" style="flex:none;font-size:{38 if len(html.unescape(w)) < 12 else 30}px;letter-spacing:-.02em;color:#5BE08F;white-space:nowrap">{nl(w)}</b>'}</div>''' for a, c, o, w in T)
    sub = " · ".join(dict.fromkeys(x for x in (_kaal(d.get("eyebrow", "")), _kaal(d.get("stand", ""))) if x)); gap = nl(_kaal(d["gap"])); lang = len(html.unescape(gap)); lg = _lees(d.get("logo"))
    logo = f'<img src="{groter(lg) if punten(lg) else E(lg)}" style="display:block;align-self:flex-start;height:86px;max-width:210px;object-fit:contain">' if lg else MERK1("#fff").replace("<svg ", '<svg style="height:84px;width:auto;display:block;align-self:flex-start" ', 1)
    voor = f'''<div style="height:100%;padding:34px 34px 30px;display:flex;flex-direction:column">{logo}<b class="p fit" style="display:block;margin:auto 0 0 -5px;font-size:{168 if lang < 3 else 146 if lang < 5 else 112}px;line-height:1;letter-spacing:-.05em;padding-bottom:0;white-space:nowrap">{gap}</b>
      <span class="fit" data-h="76" style="display:block;margin-top:14px;font-weight:700;font-size:29px;line-height:1.26;padding-bottom:0;text-wrap:balance">{_kaal(d["gap_label"])}</span></div>'''
    kaart = _kaart(776, 66, 384, 424, -6, _bg(G)) + _kaart(766, 72, 384, 424, 4, _bg(G, 1), voor)
    kop_ = _kaal(d["kop"]); hoog = 532 - hg * n - {1: 96, 2: 48}.get(n, 0); delen = [x for x in map(_kaal, re.split(r"<br\s*/?>", str(d["kop"]))) if x]; twee = len(delen) == 2 and max(map(len, map(html.unescape, delen))) < 25
    return _blad(_onderwerp(d, kop_, sub, d.get("gap_label", ""), d.get("logo", "")[-40:] if "pdc" in str(d.get("logo", "")) else "", "darts" if "pdc" in str(d.get("logo", "")) else ""), f'''{kaart}<div class="a" style="left:48px;top:{26 if n > 2 else 60}px;width:660px;height:{hoog - (34 if n > 2 else 88)}px;display:flex;flex-direction:column;justify-content:center"><div class="p fit" data-h="{hoog - (96 if n > 2 else 140)}" style="font-size:{62 if n > 2 else 74}px;line-height:1.08;letter-spacing:-.036em;margin-left:-3px;padding-bottom:0;{"white-space:nowrap" if twee else "text-wrap:balance"}">{"<br>".join(delen) if twee else kop_}</div>
      <div class="fit" style="margin-top:12px;font-weight:600;font-size:27px;line-height:1.3;color:#E3EAEF;padding-bottom:0;white-space:nowrap;overflow:hidden">{sub}</div></div><div class="a" style="left:48px;width:660px;top:{hoog}px">{rij}</div>''', d.get("voet") or _tekst(d.get("kolom", "")) or "bet-experts.nl", .09, 560, 300, ODD if odd else "", 58)

# ------------------------------------------------------------------ hoe laat speelt X tegen Y
def hoelaat(d):
    """twee spelers op kaarten in de kleur van hun vlag, schuin tegenover elkaar, met de begintijd in de roos van een rustig dartbord"""
    import math
    def sp(r, naam, land, vl, k):
        return _kaart(652 if r else 34, 172, 514, 322, 4 if r else -4, _bg(rgb(k), 1).replace("at 86% 0", f"at {'100%' if r else '0'} 0"), f'''<div style="height:100%;padding:36px 38px 24px;display:flex;flex-direction:column;align-items:{'flex-end' if r else 'flex-start'};text-align:{'right' if r else 'left'}">
          <span style="display:flex;align-items:center;gap:18px;{'flex-direction:row-reverse' if r else ''}"><img src="{E(vl)}" style="width:86px;height:86px;border-radius:50%;object-fit:cover;box-shadow:0 0 0 4px rgba(255,255,255,.92),0 10px 24px rgba(0,0,0,.35)"><span style="font-weight:600;font-size:26px;color:rgba(255,255,255,.92)">{E(land)}</span></span>
          <span style="margin-top:auto;font-weight:600;font-size:34px;line-height:1.2">{E(naam[0])}</span><b class="p fit" data-twee="38" data-h2="104" style="display:block;width:350px;font-size:66px;line-height:1.2;letter-spacing:-.035em;padding-bottom:0;white-space:nowrap">{E(naam[1])}</b></div>''')
    P = lambda r, g: f"{160 + r * math.cos(math.radians(g - 90)):.1f} {160 + r * math.sin(math.radians(g - 90)):.1f}"
    boog = lambda a, b, i, kl_, o: f'<path d="M{P(b, i * 18 - 9)}A{b} {b} 0 0 1 {P(b, i * 18 + 9)}L{P(a, i * 18 + 9)}A{a} {a} 0 0 0 {P(a, i * 18 - 9)}Z" fill="{kl_}" fill-opacity="{o}"/>'
    schijf = f'''<div class="a" style="left:440px;top:173px;width:320px;height:320px;border-radius:50%;background:radial-gradient(circle at 50% 36%,#1B2733 0,#0E161F 62%,#0A1017 100%);box-shadow:0 26px 60px rgba(0,0,0,.66)"><svg class="a" style="inset:0" width="320" height="320" viewBox="0 0 320 320">{"".join(boog(140, 155, i, "#22A355" if i % 2 else "#FFFFFF", .95 if i % 2 else .16) for i in range(20))}
      <g stroke="#fff" stroke-opacity=".2" stroke-width="1.5" fill="none"><circle cx="160" cy="160" r="159"/><circle cx="160" cy="160" r="140"/><circle cx="160" cy="160" r="155"/>{"".join(f'<path d="M{P(140, i * 18 + 9)}L{P(155, i * 18 + 9)}"/>' for i in range(20))}</g></svg>
      <div class="a" style="inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center"><span style="font-weight:600;font-size:27px;color:#D7E0E7">{E(d["tijdtekst"])}</span><b class="p" style="font-size:{94 if len(d["tijd"]) < 6 else 66}px;line-height:1.1;letter-spacing:-.045em">{E(d["tijd"])}</b><span style="font-weight:600;font-size:27px;color:#D7E0E7">uur</span></div></div>'''
    lg = _lees(d.get("logo")); logo = clogo(d["cl"], 96, 74, "border-radius:24px") if d.get("cl") else f'<img src="{groter(lg) if punten(lg) else E(lg)}" style="flex:none;height:92px;max-width:170px;object-fit:contain">' if lg else ""
    dag_ = d.get("wanneer") or ""; m = re.match(r"(ma|di|wo|do|vr|za|zo) (.+)", dag_); dag_ = next(x for x in DAGEN if x[:2] == m[1]).capitalize() + " " + m[2] if m else dag_
    return _blad(MOTIEF["darts"], f'''{sp(0, *d["s1"], d["k1"])}{sp(1, *d["s2"], d["k2"])}{schijf}<div class="a" style="left:48px;right:48px;top:30px;height:104px;display:flex;align-items:center;gap:26px">{logo}<span style="flex:1;min-width:0"><span class="p fit" style="display:block;font-size:66px;line-height:1.06;letter-spacing:-.04em;padding-bottom:0;white-space:nowrap;overflow:hidden">{E(d.get("comp") or "")}</span><span style="display:block;margin-top:4px;font-weight:600;font-size:29px;color:#E3EAEF">{E(dag_)}</span></span></div>''', d["voet"], .11, 520, 300)

# ------------------------------------------------------------------ gewone pagina of artikel zonder wedstrijd
def pagina(d):
    """gewone pagina of artikel zonder wedstrijd: titel links, rechts een waaier van kaarten. titel, sub, kleur, maat, voet en een van: beeld (html), groot (tekst, regel), iconen (1, 4 of maximaal 9), cijfer (getal, regel)"""
    ic = [x for x in map(_lees, d.get("iconen", [])) if not _leegwit(x)][:9]; n = len(ic); K = rgb(d["kleur"]) if d.get("kleur") else _merkkleur(ic[0]) if n == 1 else rgb("#169A47")
    if d.get("beeld"):
        b = d["beeld"]; los = b.lstrip().startswith("<svg") or re.match(r'\s*<div style="display:(flex|grid)', b)      # tekening zonder eigen vlak: op een kaart in de kleur; foto's en kaarten blijven zoals ze zijn
        vak = f'<div style="position:relative;transform:rotate(4deg)"><div class="a" style="inset:0;border-radius:36px;background:{_bg(K)};box-shadow:0 26px 54px rgba(0,0,0,.55),{RING};transform:rotate(-11deg)"></div><div style="position:relative;border-radius:36px;padding:38px;background:{_bg(K, 1)};box-shadow:0 26px 54px rgba(0,0,0,.55),{RING}"><div style="zoom:.86">{b}</div></div></div>' if los else f'<div style="zoom:.92;transform:rotate(4deg)">{b}</div>' if "width:500px" in b[:60] else b
        beeld = f'<div class="a" style="left:660px;top:0;width:520px;height:546px;display:flex;align-items:center;justify-content:center">{vak}</div>'
    elif d.get("groot"):
        a, b = d["groot"]; beeld = _kaart(688, 108, 440, 330, -7, _bg(K)) + _kaart(692, 112, 440, 330, 4, _bg(K, 1), f'''<div style="height:100%;padding:0 34px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center"><b class="p fit" style="display:block;width:100%;font-size:{190 if len(a) < 4 else 142}px;line-height:1.02;letter-spacing:-.045em;padding-bottom:0;white-space:nowrap">{E(a)}</b><span class="fit" style="display:block;width:100%;margin-top:12px;font-weight:700;font-size:37px;line-height:1.2;padding-bottom:0;white-space:nowrap">{E(b)}</span></div>''')
    elif n == 1:      # wit of zwart icoon in een lijst met de kleur van de club of competitie; een gekleurd icoon is zelf de kaart
        rond_ = lambda x, y, h: _kaart(x, y, 356, 356, h, _bg(K, 1), rond=78); wit = punten(ic[0]) and min(punten(ic[0])[0][:3]) > 225 and not _doorzichtig(ic[0])
        beeld = rond_(706, 100, -14) + rond_(774, 92, 17) + (_kaart(730, 86, 372, 372, 3, _bg(K, 1), _tegelbeeld(ic[0], 300, .2, 0, "left:36px;top:36px"), rond=82) if wit else _kaart(730, 86, 372, 372, 3, _bg(K, 1), _clublogo(ic[0], "", 268, _tint(K), "position:absolute;left:52px;top:52px") if not d.get("cijfer") else _clublogo(ic[0], "", 222, _tint(K), "position:absolute;left:96px;top:36px"), rond=82) if _doorzichtig(ic[0]) else _tegelbeeld(ic[0], 356, .22, 3, "left:738px;top:94px"))
    elif n in (2, 3):
        m = 250 if n == 2 else 216; beeld = "".join(_tegelbeeld(ic[i], m, .22, h, f"left:{x}px;top:{y}px") for i, x, y, h in ([(0, 668, 78, -7), (1, 872, 222, 6)] if n == 2 else [(0, 672, 62, -8), (2, 926, 92, 8), (1, 796, 270, 0)]))
    elif n == 4:
        beeld = "".join(_tegelbeeld(x, 214, .22, h, f"left:{a}px;top:{b}px") for x, (a, b, h) in zip(ic, ((682, 50, -5), (918, 34, 4), (700, 284, 4), (934, 270, -4))))
    elif n:
        rijen_ = [ic[i:i + 3] for i in range(0, n, 3)]; m = 138 if len(rijen_) > 2 else 156; st = m + 14; H_ = st * len(rijen_) - 14; op = 62 if d.get("cijfer") and n in (5, 6) else 0
        beeld = f'<div class="a" style="left:{922 - (3 * st - 14) / 2:.0f}px;top:{274 - op - H_ / 2:.0f}px;width:{3 * st - 14}px;height:{H_}px;transform:rotate(-7deg)">' + "".join(_tegelbeeld(x, m, .23, 0, f"left:{(3 - len(r)) * st / 2 + j * st:.0f}px;top:{i * st}px") for i, r in enumerate(rijen_) for j, x in enumerate(r)) + "</div>"
    else: beeld = _kaart(706, 100, 356, 356, -14, _bg(K, 1), rond=78) + _kaart(774, 92, 356, 356, 17, _bg(K, 1), rond=78) + _kaart(738, 94, 356, 356, 3, _bg(K, 1), MERK1("#fff").replace("<svg ", '<svg class="a" style="left:80px;top:66px;height:224px;width:auto" ', 1), rond=78)
    extra = ""
    if d.get("cijfer"):
        a, b = d["cijfer"]; plek = {1: (634, 362, -6), 5: (948, 396, 5), 6: (948, 396, 5)}.get(n)
        if plek: beeld += _kaart(plek[0], plek[1], 214, 142, plek[2], "linear-gradient(160deg,#26364A,#121A23)", f'<div style="height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center"><b class="p" style="font-size:76px;line-height:1;letter-spacing:-.04em;color:#5BE08F">{E(a)}</b><span style="margin-top:5px;font-weight:700;font-size:25px">{E(b)}</span></div>', rond=30)
        else: extra = f'<div style="display:flex;align-items:baseline;gap:16px;margin-top:26px"><b class="p" style="font-size:92px;line-height:1;letter-spacing:-.04em;color:#5BE08F">{E(a)}</b><span style="font-weight:700;font-size:30px">{E(b)}</span></div>'
    return _blad(_onderwerp(d, d["titel"], d.get("sub", ""), d.get("voet", "")), beeld + _titel(E(d["titel"]), d.get("maat", 84), 316, 588, E(d.get("sub") or ""), 30, extra), d["voet"])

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
    """feiten links, rechts een schuine kaart: het logo boven, het kerngegeven eronder in de kleur van het logo (speelronde op tv, zenderpagina, betaalmethode).
    naam, sub, rijen, logo (uri), achter (kleur van de tegel), onder (klein, groot), voet"""
    lg = _lees(d.get("logo")); K = _merkkleur(lg) if punten(lg) else rgb(d.get("kleur", "#169A47")); K = rgb("#169A47") if max(K) - min(K) < 26 else K; R = d["rijen"][:4]; s = d["sub"]; twee = len(s) > 40
    logo = f'<img src="{groter(lg) if punten(lg) else E(lg)}" style="max-width:{min(d.get("breed", 330), 330)}px;max-height:176px;width:100%;height:100%;object-fit:contain">' if lg else f'<b class="p fit" style="max-width:380px;font-size:112px;letter-spacing:-4px;padding-bottom:0;white-space:nowrap;color:#0A1017">{E(d["woord"])}</b>'      # geen logo: het woord zelf
    kaart = _kaart(712, 66, 430, 412, -7, _bg(K)) + _kaart(712, 68, 430, 412, 4, _bg(K, 1), f'''<div style="height:236px;background:{d.get("achter", "#fff")};display:flex;align-items:center;justify-content:center">{logo}</div>
      <div style="height:176px;padding:0 34px;display:flex;flex-direction:column;justify-content:center"><span style="display:block;font-weight:600;font-size:26px;line-height:1.25;color:rgba(255,255,255,.94)">{E(d["onder"][0])}</span><b class="p fit" data-h="96" style="display:block;margin-top:4px;font-size:42px;line-height:1.14;letter-spacing:-.025em;padding-bottom:0;text-wrap:balance">{E(d["onder"][1])}</b></div>''')
    rij = "".join(f'<div style="display:flex;align-items:center;justify-content:space-between;gap:22px;height:66px;border-top:1.5px solid rgba(255,255,255,.16)"><span style="flex:none;font-weight:600;font-size:{27 if len(a + b) < 34 else 24}px;color:#C3CED6;white-space:nowrap">{E(a)}</span><b class="p fit" style="min-width:0;font-size:{34 if len(a + b) < 34 else 28}px;font-weight:700;letter-spacing:-.02em;padding-bottom:0;white-space:nowrap;overflow:hidden">{E(b)}</b></div>' for a, b in R)
    return _blad(_onderwerp(d, d["naam"], s), kaart + _titel(E(d["naam"]), 108 if len(d["naam"]) < 9 else 78, (166 if twee else 176) if len(R) > 2 else 252, 590, E(s) if not twee else E(s).replace(" · ", "<br>"), 28, f'<div style="margin-top:28px">{rij}</div>'), d["voet"])

def gids(d):
    """uitlegartikel: vraag links, rechts op een schuine kaart de kern in rijtjes of als oplopende staven. kop, sub, rijen ["links · rechts"], staven (True), voet"""
    R = [tuple(x.strip() for x in str(r).partition("·")[::2]) for r in d["rijen"]][:6]; n = max(1, len(R)); K = rgb(d.get("kleur", "#169A47")); w = 504
    if d.get("staven"):
        H_ = 404; vak = '<div style="height:100%;padding:34px 32px 32px;display:flex;align-items:flex-end;gap:14px">' + "".join(f'<span style="flex:1;min-width:0;text-align:center"><b class="p fit" style="display:block;margin-bottom:10px;font-size:{31 if n < 6 else 26}px;letter-spacing:-.02em;padding-bottom:0;white-space:nowrap">{E(nl(a))}</b><i style="display:block;height:{66 + round(220 * i / max(1, n - 1))}px;border-radius:14px;background:linear-gradient(180deg,#6BEB9C,#22A355)"></i></span>' for i, (a, _) in enumerate(R)) + "</div>"
    else:
        hg = min(94, 432 // n); H_ = hg * n + 28
        stapel = any(a.lower() in MERKEN and len(MERKEN[a.lower()][1] + b) > 21 for a, b in R)       # merk boven, uitleg eronder
        def rij(i, a, b):
            m = MERKEN.get(a.lower()); vast = f"height:{hg}px;padding:0;overflow:hidden;" + ("border-top:1.5px solid rgba(255,255,255,.17)" if i else ""); ic = min(62, hg - 16); ico = f'<img src="{icoon(m[0])}" style="flex:none;width:{ic}px;height:{ic}px;border-radius:{ic * .24:.0f}px;margin-right:18px;box-shadow:0 0 0 1.5px rgba(255,255,255,.22),0 6px 14px rgba(0,0,0,.3)">' if m else ""
            if stapel and b: return f'<div style="display:flex;align-items:center;{vast}">{ico}<span style="flex:1;min-width:0"><span style="display:block;font-weight:600;font-size:22px;line-height:1.2;color:#D7E0E7">{E(m[1] if m else a)}</span><b class="p fit" style="display:block;font-size:29px;line-height:1.25;letter-spacing:-.02em;padding-bottom:0;white-space:nowrap;overflow:hidden">{E(nl(b))}</b></span></div>'
            f = 25 if len(a + b) > 25 else 29
            return f'<div class="fit"{"" if len(b) > 20 or len(a + b) > 34 else ' data-een="24"'} style="display:flex;align-items:center;justify-content:space-between;gap:18px;{vast};font-size:{f}px;line-height:1.18"><span style="display:flex;align-items:center;{"min-width:0" if " " in a else "flex:none"};font-weight:600;text-wrap:balance;color:{"#E3EAEF" if b and not m else "#fff"}">{ico}{E(m[1] if m else nl(a))}</span>' + (f'<b class="p" style="font-size:1.12em;letter-spacing:-.02em;{"" if len(b) > 20 else "white-space:nowrap;"}text-align:right">{E(nl(b))}</b>' if b else "") + "</div>"
        vak = '<div style="padding:14px 36px">' + "".join(rij(i, a, b) for i, (a, b) in enumerate(R)) + "</div>"
    merken = any(a.lower() in MERKEN for a, _ in R); y = round(274 - H_ / 2); t = _tekst(d["kop"]); sub = (d.get("sub") or "").strip()
    return _blad(_onderwerp(d, t, sub, *d["rijen"]), _kaart(664, y - 2, w, H_, -5, _bg(K)) + _kaart(660, y, w, H_, 2.5, _bg(K, not (d.get("staven") or merken)), vak) + _titel(E(t), 80, 330, 566, "<br>".join(E(nl(x)) for x in (sub.split("\n") if len(sub) > 33 else [sub.replace("\n", " · ")])) if sub else ""), d["voet"])

def kijken(d):
    """live kijken: zelfde rustige kaart als de voorbeschouwing, met in het midden de zender en de aftrap. zender = logo (uri) of leeg, zendertekst, kanaal, boven ("Live op tv"), tijd, voet"""
    zl = _lees(d.get("zender")); kan = d.get("kanaal") or ""
    z = (f'<img src="{groter(zl) if punten(zl) else E(zl)}" style="height:84px;max-width:{174 if kan else 244}px;object-fit:contain">' if zl else f'<b class="p fit" data-h="92" style="max-width:262px;font-size:42px;line-height:1.12;letter-spacing:-.02em;text-align:center;padding-bottom:0;text-wrap:balance;color:#0A1017">{E(d["zendertekst"])}</b>') + (f'<b class="p" style="font-size:46px;letter-spacing:-.02em;color:#0A1017">{E(kan)}</b>' if zl and kan else "")
    mid = f'''<div class="a" style="left:410px;width:380px;top:124px;display:flex;flex-direction:column;align-items:center;text-align:center"><span style="font-weight:600;font-size:26px;color:#D3DCE3">{E(d["boven"])}</span>
      <span style="margin-top:18px;width:276px;height:112px;border-radius:22px;background:#fff;display:flex;align-items:center;justify-content:center;gap:10px;overflow:hidden">{z}</span>
      <span class="p" style="margin-top:20px;font-size:96px;line-height:1.08;letter-spacing:-.045em;white-space:nowrap">{E(d["tijd"])}</span></div>'''
    return _duel(d, mid)


# ------------------------------------------------------------------ programma van een competitie (1-1-2027): bundelbericht in het Telegram-kanaal, 1080x1350
def _baan(kleur):
    """ondergrond: zelfde donkere vlak als de wedstrijdkaart, met één zachte waas in de kleur van de competitie achter het logo"""
    k = veld(rgb(kleur), 3.2); k = meng(k, WIT, .16 if lum(k) < .05 else .04); w = ",".join(f"rgba({k[0]:.0f},{k[1]:.0f},{k[2]:.0f},{.5 * v:.3f}) {t}%" for t, v in ((0, 1), (24, .78), (46, .44), (68, .17), (86, .04), (100, 0)))
    return f'<div class="a" style="inset:0;background:radial-gradient(900px 620px at 96% 4%,{w}),{hx(NACHT)}"></div>'
def _oddje(o, bm, h):
    """hoogste odd met het icoon van de bookmaker, groter van letter dan oddvak omdat de kaart op een telefoon staat"""
    src = f"icoon/{merk(bm)}.png" if merk(bm) else ""; i = round(h * .7); im = f'<img src="{src}" style="width:{i}px;height:{i}px;border-radius:{i * .24:.0f}px">' if src else ""
    return f'<span style="flex:none;display:inline-flex;align-items:center;gap:{h * .17:.0f}px;height:{h:.0f}px;padding:0 {h * .26:.0f}px 0 {h * (.15 if src else .26):.0f}px;border-radius:{h * .28:.0f}px;background:rgba(10,16,23,.72);box-shadow:inset 0 0 0 1.5px rgba(255,255,255,.2)">{im}<b class="p" style="font-size:{h * .58:.0f}px;line-height:1;letter-spacing:-.02em;color:#fff;font-variant-numeric:tabular-nums">{E(nl(o))}</b></span>'
def programma(d):
    """d: titel, logo (bestand of leeg), kleur, regel, voet, rijen = [dict(h, a, hl, al, hi, ai, tijd, onder="", odds=[(odd, bookmaker)] * 3 of None)]; zonder rijen is het de vaste kaart (groot logo)"""
    R = d.get("rijen") or []; n = len(R); top, vrij = 372, 862; gat = 20 if n < 4 else 14 if n < 8 else 10; H = min(412, (vrij + gat) / max(n, 1) - gat); hoog = n < 5; kaal = n > 8      # 9 of 10 duels: zonder odds, anders worden de letters te klein
    def rij(r):
        kh, ka = kl(r); odds = None if kaal else r.get("odds"); sch = H * .16
        if hoog: L, f, c, t, mb = H * ((.43 if n < 4 else .385) if odds else .54), max(34, min(46, H * .135)), max(46, min(70, H * .19)), (84 if n < 3 else 68 if n < 4 else 60), (270 if n < 3 else 226 if n < 4 else 204)
        else: L, f, c, t, mb = min(106, H * (.78 if kaal else .7)), min(38, H * (.43 if kaal else .255 if odds else .33)), min(52, H * (.37 if r.get("onder") else .42)), min(50, H * (.43 if kaal else .25 if odds and r.get("onder") else .3 if odds else .36), 50 if odds else 43), (176 if odds else 164)
        b = (952 - mb) / 2; o = odds or (None,) * 3; m1, m2 = 476 - mb / 2, 476 + mb / 2
        def club(naam, logo, k, odd, rechts):
            w = b - 56 if hoog else b - L - H * .36 - 14; n1 = netnaam(naam); kn = kortnaam(n1) if len(n1) > (22 if hoog else 13) else n1; kant = "right" if rechts else "left"; vl = meng((22, 32, 42), k, .5); lg = beeld(logo, naam, round(L), vl); ch = _oddje(*odd, c) if odd else ""
            nm = f'<span class="p fit" style="display:block;width:{w:.0f}px;font-size:{f:.0f}px;font-weight:600;line-height:1.25;letter-spacing:-.02em;white-space:nowrap;overflow:hidden;padding-bottom:0;text-align:{"center" if hoog else kant}">{E(kn)}</span>'
            if hoog: return f'<div class="a" style="{kant}:28px;top:0;width:{w:.0f}px;height:{H:.0f}px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:{H * .03:.0f}px">{lg}{nm}{ch}</div>'
            return f'<div class="a" style="{kant}:{H * .18:.0f}px;top:0;height:{H:.0f}px;display:flex;align-items:center;gap:{H * .18:.0f}px;{"flex-direction:row-reverse" if rechts else ""}">{lg}<span style="display:flex;flex-direction:column;gap:{H * .055:.0f}px;align-items:{"flex-end" if rechts else "flex-start"}">{nm}{ch}</span></div>'
        onder = f'<span style="font-weight:600;font-size:{min(max(18, min(26, H * .13)), (mb - 30) / (.56 * len(r["onder"]))):.0f}px;line-height:1.15;color:#A9B7C2;text-align:center;white-space:nowrap;">{E(r["onder"])}</span>' if r.get("onder") else ""
        mid = f'<div class="a" style="left:{m1:.0f}px;width:{mb}px;top:0;height:{H:.0f}px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:{H * .055:.0f}px">{onder}<b class="p" style="font-size:{t * (.72 if len(r["tijd"]) > 5 else 1):.0f}px;line-height:1.1;letter-spacing:-.035em;white-space:nowrap">{E(r["tijd"])}</b>{_oddje(*o[1], c) if o[1] else ""}</div>'
        waas = lambda k, hoek: f"linear-gradient({hoek}deg," + ",".join(f"rgba({k[0]:.0f},{k[1]:.0f},{k[2]:.0f},{.62 * v:.3f}) {t}%" for t, v in ((0, 1), (14, .74), (28, .36), (40, .1), (48, 0))) + ")"
        return f'''<div class="rij" style="position:relative;height:{H:.0f}px;border-radius:{min(30, H * .2):.0f}px;overflow:hidden;background:{waas(_waas(kh), 90)},{waas(_waas(ka), 270)},#16202A">
        {club(r["h"], r["hl"], kh, o[0], 0)}{mid}{club(r["a"], r["al"], ka, o[2], 1)}<i class="a" style="inset:0;border-radius:inherit;box-shadow:inset 0 0 0 1.5px rgba(255,255,255,.08)"></i></div>'''
    lg = d.get("logo"); m = 100 if len(d["titel"]) < 13 else 88; beeldje = lambda kant: f'<img src="{groter(lg)}" style="width:100%;height:100%;object-fit:contain;object-position:{kant} 50%;filter:drop-shadow(0 12px 26px rgba(0,0,0,.4))">' if lg else ""
    if n: lijst = f'<div class="a" style="left:64px;right:64px;top:{top}px;height:{vrij}px;display:flex;flex-direction:column;justify-content:center;gap:{gat}px">{"".join(map(rij, R))}</div>'
    else: lijst = f'<div class="a" style="left:190px;width:700px;top:440px;height:680px">{beeldje("50%") or MERK1("#fff").replace("<svg ", "<svg style=&quot;display:block;margin:0 auto;height:680px;width:auto&quot; ".replace("&quot;", chr(34)), 1)}</div>'
    hoek = f'<div class="a" style="right:64px;top:56px;width:250px;height:272px">{beeldje("100%")}</div>' if n and lg else ""
    if n and not lg: hoek = '<div class="a" style="right:84px;top:96px;height:220px;opacity:.16">' + MERK1("#fff").replace("<svg ", "<svg style=" + chr(34) + "display:block;height:220px;width:auto" + chr(34) + " ", 1) + "</div>"      # meer voetbal: geen logo van een competitie, wel ons eigen beeldmerk in de lichtbaan
    return f'''<div class="k" style="width:1080px;height:1350px">{_baan(d.get("kleur") or "#169A47")}
    <div class="a" style="left:64px;top:58px">{LOGO(46)}</div>{hoek}
    <div class="a" style="left:64px;top:138px;width:{620 if hoek and not lg else 670 if hoek else 952}px;height:206px;display:flex;flex-direction:column;justify-content:center"><div class="p fit" data-h="140" data-twee="74" data-h2="140" style="font-size:{m}px;line-height:1.06;letter-spacing:-.042em;margin-left:-5px;padding-bottom:0;white-space:nowrap">{E(d["titel"])}</div><div style="margin-top:16px;font-weight:600;font-size:34px;line-height:1.3;color:#E3EAEF;white-space:nowrap">{E(d["regel"])}</div></div>
    {lijst}<div class="a" style="left:64px;right:64px;bottom:44px;display:flex;justify-content:space-between;align-items:center;font-weight:600;font-size:24px;color:#C9D3DC;white-space:nowrap"><span>{E(d.get("voet") or "")}</span><span style="color:#A9B5BF">{KSA}</span></div></div>'''


# ================================================================== Instagram-verhalen (veilige zone 250-1560, link-sticker 1580-1700; bij s_wedstrijd 1670-1800)
def svoet(cta, top=1641):
    """de linkknop die Jasper er zelf op zet is 105 px hoog (gemeten 31-12-2026) en hoort tussen deze regel en de waarschuwing: 1712 tot 1818"""
    return f'''<div class="a" style="left:0;right:0;top:{top}px;text-align:center;font-weight:700;font-size:36px">{E(cta)}</div><div class="a" style="left:0;right:0;top:1850px;text-align:center;font-weight:600;font-size:26px;color:#A9B7C2">{KSA}</div>'''

def s_wedstrijd(d):
    H, A = kl(d)
    # het onderste vlak loopt schuin omhoog: rij op 697 px zet het logo rechts even ver van de boven- als van de onderrand (Jasper 28-12-2026);
    # de naam staat links daarvan, waar het vlak lager ligt, en zakt daarom een stukje mee
    rij = lambda top, logo, naam, r, k: f'''<div class="a" style="left:72px;right:72px;top:{top}px;display:flex;align-items:center;gap:40px;{'flex-direction:row-reverse;text-align:right' if r else ''}">{beeld(logo, naam, 290, k)}
      <div class="p fit" data-h="230" style="flex:1;min-width:0;font-size:86px;line-height:1.08;letter-spacing:-1px;color:{letter(k)}{';transform:translateY(16%)' if r else ''}">{E(naam)}</div></div>'''
    tip = f'''<div class="a" style="left:72px;right:72px;top:1434px;height:176px;border-radius:32px;background:rgba(255,255,255,.08);display:flex;align-items:center;gap:30px;padding:0 40px"><div style="flex:1;min-width:0"><div style="font-weight:600;font-size:29px;color:#A9B7C2">Onze wedtip</div>
      <div class="p fit" data-h="104" style="margin-top:6px;font-size:42px;line-height:1.2;font-weight:600">{E(tip_nl(d["tip"]))}</div></div>{oddvak(d["odd"], 112, 0, d.get("bm"))}</div>''' if d.get("tip") else ""
    return f'''<div class="k" style="width:1080px;height:1920px">{vlak(H, d["hl"], "0 0,1080px 0,1080px 594px,0 744px", "width:1100px;right:-330px;top:-160px")}{vlak(A, d["al"], "0 744px,1080px 594px,1080px 1020px,0 1170px", "width:1000px;left:-300px;top:420px")}
    <div class="f" style="clip-path:polygon(0 740px,1080px 590px,1080px 598px,0 748px);background:#0A1017"></div>
    <div class="a" style="left:72px;right:72px;top:250px;display:flex;align-items:center;justify-content:space-between;color:{letter(H)}">{LOGO1(54, letter(H))}<span style="display:flex;align-items:center;gap:18px;font-weight:700;font-size:32px">{E(d["comp"])}{clogo(d["cl"], 72, 56, "border-radius:20px") if d.get("cl") else ""}</span></div>
    {rij(356, d["hl"], d["h"], 0, H)}{rij(697, d["al"], d["a"], 1, A)}
    <div class="a" style="left:72px;right:72px;top:1286px;display:flex;align-items:center;justify-content:space-between"><div><div class="p" style="font-size:58px;line-height:1.1">{E(d["tijd"])} uur</div><div style="font-weight:600;font-size:31px;color:#C9D3DB">{E(d["dag"])}</div></div>
      <div style="display:flex;align-items:center;gap:26px"><span style="font-weight:600;font-size:31px;line-height:1.25;color:#C9D3DB;text-align:right">Onze<br>voorspelling</span><b class="p" style="font-size:112px;line-height:1;letter-spacing:-2px">{d["hs"]}<i style="font-style:normal;color:#4CC97A;margin:0 14px">-</i>{d["as"]}</b></div></div>
    {tip}{svoet("Lees de hele voorbeschouwing")}</div>'''

def s_overzicht(d):
    R = d["rijen"][:7]; g = len(R) < 5; hg = min(236 if g else 178, 980 // len(R)); t, v, n, u, b = (43, 106, 37, 54, 132) if g else (40, 92, 33, 46, 124)      # tot 4 duels: grotere rijen
    def rij(r):
        H, A = kl(r)
        cl = lambda l, k, naam: f'<span style="flex:none;width:{v}px;height:{v}px;display:flex;align-items:center;justify-content:center;background:{hx(k)}">{beeld(l, naam, round(v * .72), k)}</span>'
        return f'''<div style="display:flex;align-items:center;gap:26px;height:{hg}px;border-top:1px solid rgba(255,255,255,.14)"><b class="p" style="flex:none;width:{b}px;font-size:{t}px">{E(r["tijd"])}</b><span style="display:flex;flex:none;border-radius:{22 if g else 20}px;overflow:hidden">{cl(r["hl"], H, r["h"])}{cl(r["al"], A, r["a"])}</span>
        <span style="flex:1;min-width:0;font-weight:700;font-size:{n}px;line-height:1.26"><span class="fit" style="display:block;white-space:nowrap;overflow:hidden">{E(r["h"])}</span><span class="fit" style="display:block;white-space:nowrap;overflow:hidden">{E(r["a"])}</span></span><b class="p" style="flex:none;font-size:{u}px">{r["hs"]}<i style="font-style:normal;color:#4CC97A;margin:0 7px">-</i>{r["as"]}</b></div>'''
    return f'''<div class="k" style="width:1080px;height:1920px"><div class="f" style="clip-path:polygon(0 0,1080px 0,1080px 368px,0 518px);background:linear-gradient(180deg,#1A9F4C,#0F7434)">{MERK1("#fff").replace("<svg ", '<svg class="a" style="right:-90px;top:-150px;height:760px;width:auto;opacity:.10" ', 1)}</div><div class="a" style="right:72px;top:258px">{LOGO1(50)}</div>
    <div class="a" style="left:72px;right:72px;top:250px"><div style="font-weight:700;font-size:34px">{E(d["dag"])}</div><div class="p" style="font-size:104px;line-height:1.08;letter-spacing:-2px">{E(d["titel"])}</div></div><div class="a" style="right:72px;top:560px;font-weight:600;font-size:28px;color:#A9B7C2">Voorspelling</div>
    <div class="a" style="left:72px;right:72px;top:616px">{"".join(map(rij, R))}</div>{svoet("Bekijk alle voorbeschouwingen")}</div>'''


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
