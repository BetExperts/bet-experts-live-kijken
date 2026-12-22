# -*- coding: utf-8 -*-
"""Configuratie voor de live-kijken-agent (gratis livestream-artikelen)."""
import os
import unicodedata, json, re

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")

# --- Webflow ---
WEBFLOW_TOKEN = os.environ.get("WEBFLOW_TOKEN", "").strip()
NIEUWS_COLLECTION = "64ff0fbd5a8f205b05d54656"
WF_API = "https://api.webflow.com/v2"

# Rubriek 'Algemeen' — live-kijken-artikelen indexeren daar (naar wens gebruiker)
# beter dan onder de rubriek 'Live kijken'. Leeg laten ("") = geen rubriek.
RUBRIEK_ID = "6502b65d49bc032ba533e7a2"

# --- Bet-Experts API-proxy (Cloudflare Worker) ---
API = "https://www.bet-experts.nl/api"

# Hub-pagina waar alle live-kijken-artikelen onder vallen (backlink in elk artikel)
HUB_PATH = "/live-kijken"

# Opschonen: artikelen ouder dan zoveel dagen NA de wedstrijd worden verwijderd
RETENTION_DAYS = 3   # 3 dagen na de wedstrijd opruimen (met 301 via Cloudflare)

# --- Affiliate-aanbieders (afwisselen per wedstrijd) ---
# deposit=True  -> flow met €10 storten (en €10 weer opnemen)
# deposit=False -> alleen een gratis account, geen storting
# cast=True     -> extra alinea over casten naar groot scherm
PROVIDERS = {
    "toto": {
        "naam": "TOTO",
        "link": "https://www.bet-experts.nl/go/toto-live-kijken",
        "cast": False, "deposit": False,      # kijken kan zonder saldo (gebruiker, 8 okt 2026)
    },
    "bet365": {
        "naam": "Bet365",
        "link": "https://www.bet-experts.nl/go/bet365",
        "cast": True, "deposit": True,
    },
    "711": {
        "naam": "711",
        "link": "https://www.bet-experts.nl/go/711",
        "cast": False, "deposit": False,
    },    "starcasino": {
        "naam": "Starcasino",
        "link": "https://www.bet-experts.nl/go/starcasino",
        "cast": False, "deposit": False,      # alleen een account nodig, geen saldo (gebruiker, 9 okt 2026)
    },
}

# Bet365 vaker inzetten (gebruiker, 3 nov 2026: "Gebruik Bet365 een stuk vaker dan andere bookmakers voor
# live kijken"). Rotatie op fixture-id (mod 8, vast per wedstrijd): 6x Bet365 = 75%, TOTO en Starcasino elk 1x.
# Starcasino blijft in de Süper Lig-rotatie (wens gebruiker 9 okt 2026), maar met een kleiner aandeel.
ROTATIE_BET365 = ["bet365", "toto", "bet365", "bet365", "starcasino", "bet365", "bet365", "bet365"]
# Competitie zonder force_provider: 3 van de 4 Bet365, de rest TOTO (was om-en-om op pariteit).
ROTATIE_STANDAARD = ["bet365", "bet365", "toto", "bet365"]

def provider_key(prov):
    """'Bet365' / PROVIDERS-dict -> sleutel in PROVIDERS ('bet365'), of None."""
    naam = (prov.get("naam") if isinstance(prov, dict) else prov) or ""
    return next((k for k, v in PROVIDERS.items() if v["naam"].lower() == str(naam).strip().lower()), None)

def provider_for(fixture_id, force=None):
    """Kies aanbieder. `force` ('toto'/'bet365') = vast per competitie; lijst = rotatie per wedstrijd
    (fixture-id modulo lengte). Zonder `force`: ROTATIE_STANDAARD (75% Bet365, 25% TOTO)."""
    if isinstance(force, str) and force in PROVIDERS:
        return PROVIDERS[force]
    if isinstance(force, (list, tuple)) and force:     # rotatie, vast per wedstrijd (fixture-id)
        try:
            i = int(str(fixture_id)) % len(force)
        except Exception:
            i = sum(ord(c) for c in str(fixture_id)) % len(force)
        return PROVIDERS[force[i]]
    return provider_for(fixture_id, ROTATIE_STANDAARD)

# --- Op welke NL-zender is een competitie te zien? (uit data/tv_zenders.json) ---
def _tv_map():
    try:
        raw = json.load(open(os.path.join(DATA, "tv_zenders.json"), encoding="utf-8"))
    except Exception:
        return {}
    m = {}
    for zender, comps in raw.items():
        if zender.startswith("_") or not isinstance(comps, list):
            continue
        for c in comps:
            key = c.split("(")[0].strip().lower()
            m.setdefault(key, zender)
    return m
TV_ZENDERS = _tv_map()

# Handmatige aliassen naar de namen in tv_zenders.json
TV_ALIASES = {
    "la liga": "laliga", "champions league": "uefa champions league",
    "europa league": "uefa europa league", "conference league": "uefa conference league",
}

def tv_for(naam):
    """Retourneert de NL-zender voor een competitienaam, of None (= niet op reguliere NL-tv)."""
    if not naam:
        return None
    key = naam.strip().lower()
    key = TV_ALIASES.get(key, key)
    return TV_ZENDERS.get(key)

def is_topper(fx, cfg):
    """True als de wedstrijd een 'topper' is (of als de competitie geen filter kent)."""
    if not cfg.get("toppers_only"):
        return True
    import unicodedata
    plat = lambda x: unicodedata.normalize("NFKD", x).encode("ascii", "ignore").decode().lower()   # Beşiktaş -> besiktas
    tops = [plat(t) for t in cfg.get("top_teams", [])]
    t = fx.get("teams", {})
    names = plat((t.get("home", {}) or {}).get("name", "") + " | " +
                 (t.get("away", {}) or {}).get("name", ""))
    teams = [n.strip() for n in names.split("|")]
    # '=naam' = exacte teamnaam (bv. '=inter' niet laten matchen op 'Inter Club d'Escaldes')
    return any((n == top[1:]) if top.startswith("=") else (top in n) for top in tops for n in teams)


def heeft_bestaansrecht(ctx, cfg):
    """Heeft dit live-kijken-artikel iets te vertellen dat de competitiepagina niet al zegt?

    25-11-2026 (Jasper): van de live-kijken-artikelen was maar 31% van de tekst uniek, omdat we voor elke
    wedstrijd een artikel maakten — ook als die gewoon op de vaste zender van de competitie stond, op het
    vaste tijdstip, zonder Nederlandse club. Dat levert een pagina op zonder bestaansreden, en precies dat
    type pagina is in de core update van november hard geraakt.

    We maken alleen nog een artikel als er een concrete reden is. Geeft deze functie een reden terug, dan
    gaat het artikel door; geeft hij None terug, dan slaan we hem over (te omzeilen met --alles).
    """
    plat = lambda x: unicodedata.normalize("NFKD", str(x or "")).encode("ascii", "ignore").decode().lower()
    namen = plat(ctx.get("homeN")) + " | " + plat(ctx.get("awayN"))

    if not ctx.get("tv"):
        # Juist waardevol: iemand zoekt waar het dan wél te zien is.
        return "geen Nederlandse zender"
    if ctx.get("tv_free"):
        return "gratis te zien"
    if any(c in namen for c in NL_CLUBS):
        return "Nederlandse club"
    if any(c in namen for c in EU_TOPPERS):
        return "Europese topclub"

    standaard = ((cfg.get("tv_default") or {}).get("tv") or cfg.get("tv") or "").strip().lower()
    nu = (ctx.get("tv") or "").strip().lower()
    if standaard and nu and nu != standaard:
        return f"afwijkende zender ({ctx.get('tv')} i.p.v. {standaard.title()})"
    if ctx.get("tv_be") and not ctx.get("tv"):
        return "alleen Belgische uitzending"
    return None

# --- Competities die de agent verwerkt ---
# worker_slug = slug in de Cloudflare Worker (voor /api/fixtures/{slug})
# comp_slug   = slug van de competitiepagina op de site (/competities/<slug>)
# naam        = weergavenaam in de tekst
# comp_id     = item-id in de Competities-collectie (referentieveld 'competitie')
# force_provider : 'toto'/'bet365' = vaste aanbieder; lijst = rotatie per wedstrijd (anders ROTATIE_STANDAARD, 75% Bet365)
#                  Bij bookmaker_stream=False is dit alleen de aanbieder voor 'live meewedden': dan Bet365 (3 nov 2026),
#                  behalve waar een andere aanbieder een eigen reden heeft (TOTO = naamsponsor KNVB Beker).
# 2-12-2026 (opdracht Jasper, na meting in Search Console): de automatische wedstrijdpagina's staan
# alleen nog aan voor interlands en de Europese toernooien. De 252 wedstrijdpagina's met een datum in
# de url haalden over 4 weken 1,14 klik per pagina, de 67 vaste pagina's 13,19. Competitieduels gaan
# daarom op manual_only: ze blijven met --league of --fixture gewoon te maken, maar niet meer vanzelf.
# evergreen     : {"slug", "titel"} = EEN vaste pagina voor deze competitie die per speelronde wordt
#                 bijgewerkt, in plaats van een nieuw artikel per wedstrijd (2-12-2026). De titel staat
#                 vast, het onderwerp is het eerstvolgende duel van die dag. Zo bouwt de URL autoriteit
#                 op in plaats van na de wedstrijd dood te gaan.
# toppers_only   : True = alleen wedstrijden met een 'groot team' (top_teams) krijgen een artikel
# angle          : introzin die de competitie-invalshoek zet
# Nederlandse clubs (API-namen, kleine letters) en Europese toppers met veel Nederlandse kijkers
NL_CLUBS = ["psv", "feyenoord", "ajax", "az alkmaar", "twente", "fc utrecht", "go ahead eagles", "nec nijmegen",
            "heerenveen", "sparta rotterdam", "fortuna sittard", "pec zwolle", "fc groningen"]
EU_TOPPERS = ["real madrid", "barcelona", "bayern", "paris saint germain", "manchester city", "manchester united",
              "liverpool", "arsenal", "chelsea", "tottenham", "=inter", "juventus", "ac milan", "napoli", "atletico madrid",
              "borussia dortmund", "bayer leverkusen", "benfica", "porto", "sporting cp", "galatasaray", "fenerbahce",
              "besiktas", "club brugge", "anderlecht", "celtic", "rangers", "as roma", "lazio"]
# Belgische clubs (veel Vlaamse/Nederlandse kijkers) en extra namen die in Europa League/Conference League toppers zijn
BE_CLUBS = ["club brugge", "anderlecht", "genk", "gent", "antwerp", "standard", "union st", "st. truiden", "sint-truiden",
            "cercle brugge", "westerlo", "mechelen", "charleroi"]
EU_EXTRA = ["lyon", "marseille", "olympiakos", "real sociedad", "crystal palace", "atalanta", "brighton", "fc copenhagen",
            "sc braga", "aston villa", "fiorentina", "eintracht frankfurt", "vfb stuttgart"]

LEAGUES = [
    {"manual_only": True, "worker_slug": "super-lig", "comp_slug": "super-lig", "naam": "Süper Lig",
     "comp_id": "66ed7d481dc85d2ca649595c", "tv": None,
     "force_provider": ROTATIE_BET365,      # 75% Bet365, rest TOTO/Starcasino (gebruiker 3 nov 2026; was 1/3 elk sinds 9 okt)
     "angle": ("Veel Turkse voetbalfans in Nederland willen dit duel live volgen, maar de Süper Lig "
               "is hier niet op de reguliere tv te zien.")},
    {"manual_only": True, "worker_slug": "turkiye-kupasi", "comp_slug": "turkiye-kupasi", "naam": "Türkiye Kupası",
     "comp_id": "664c827328bdbfacb09bad58", "tv": None,
     # Bet365 streamt de Turkse beker (Jasper, 22-12-2026). TOTO doet dat ook, maar de voorkeur is Bet365.
     # Het rollende Bet365-streamschema reikt niet zo ver vooruit, dus die controle slaan we hier bewust over.
     "force_provider": "bet365", "b365_schema_negeren": True,
     "toppers_only": True,
     "top_teams": ["fenerbahce", "fenerbahçe", "galatasaray", "besiktas", "beşiktaş", "trabzonspor"],
     # "op tv" bewust weggelaten: deze duels zijn juist NIET op de Nederlandse tv (een titel mag niets
     # beloven wat het artikel tegenspreekt); het tv-zoekwoord staat in de H2 en de FAQ.
     "titel_patroon": "Dit is hoe laat en waar je {thuis} gratis kan kijken in Nederland",
     "angle": ("Veel Turkse voetbalfans in Nederland willen dit bekerduel live volgen, maar de Türkiye "
               "Kupası is hier niet op de reguliere tv te zien.")},
    {"manual_only": True, "worker_slug": "saudi-super-cup", "comp_slug": "saudi-super-cup", "naam": "Saudi Super Cup",
     "comp_id": "6613dbea51baad0b93b7958c", "tv": None,
     # Bet365 streamt de Saudi Super Cup (Jasper, 22-12-2026); het rollende streamschema reikt niet zo ver vooruit.
     "force_provider": "bet365", "b365_schema_negeren": True,
     "angle": ("De Saudi Super Cup wordt in Nederland door geen enkele zender uitgezonden, dus op de gewone tv "
               "vind je dit duel niet.")},
    {"manual_only": True, "worker_slug": "la-liga", "comp_slug": "la-liga", "naam": "La Liga",
     "comp_id": "65eafa89159aadee0c5d81d2", "tv": "Ziggo Sport",
     "force_provider": ["bet365", "toto", "bet365"], "toppers_only": True,   # Bet365 streamt LaLiga (schema 4 nov 2026), afwisselen met TOTO
     "top_teams": ["real madrid", "barcelona", "atletico madrid", "atlético madrid", "athletic",
                   "real sociedad", "sevilla", "real betis", "villarreal", "valencia"],
     "angle": ("La Liga is in Nederland te zien op Ziggo Sport, maar daarvoor heb je een betaald "
               "abonnement nodig. Zonder abonnement kun je dit Spaanse topduel ook gratis live meekijken.")},
    {"manual_only": True, "worker_slug": "jupiler-pro-league", "comp_slug": "jupiler-pro-league", "naam": "Jupiler Pro League",
     "comp_id": "65de4c16dd6eb829e1867f4b", "tv": "DAZN",
     "force_provider": "711", "toppers_only": True,
     "top_teams": ["club brugge", "anderlecht", "genk", "antwerp", "gent", "standard", "union st"],
     "angle": ("De Jupiler Pro League is in Nederland alleen te zien op DAZN, waarvoor je een betaald "
               "account nodig hebt. Bij 711 kijk je dit Belgische topduel gratis mee met een account.")},
    {"manual_only": True, "worker_slug": "serie-a", "comp_slug": "serie-a", "naam": "Serie A",
     "comp_id": "65de2f987de877fdf6583d0c", "tv": "Ziggo Sport",
     "force_provider": "bet365", "toppers_only": True,
     "top_teams": ["juventus", "inter", "milan", "napoli", "roma", "lazio", "atalanta", "fiorentina"],
     "angle": ("Serie A is in Nederland te zien op Ziggo Sport, maar daarvoor heb je een betaald "
               "abonnement nodig.")},
    {"manual_only": True, "worker_slug": "efl-cup", "comp_slug": "efl-cup", "naam": "EFL Cup",
     "comp_id": "66cc403600c5cbae73af3c82", "tv": "Viaplay",
     "force_provider": "bet365", "toppers_only": True,
     "bookmaker_stream": False,   # niet in het Bet365-streamschema (4 nov 2026); het schema zet de stream aan als hij er wel in staat
     "top_teams": ["manchester city", "manchester united", "liverpool", "arsenal", "chelsea",
                   "tottenham", "newcastle", "aston villa", "west ham"],
     "angle": ("De EFL Cup (Carabao Cup) wordt in Nederland uitgezonden door Viaplay, waarvoor je een "
               "abonnement nodig hebt.")},
    # --- Topduels uit de grote buitenlandse competities (08-10-2026) ---
    {"manual_only": True, "worker_slug": "premier-league", "comp_slug": "premier-league", "naam": "Premier League",
     "comp_id": "65de4d0c4b5e9d86b7abf7e4", "tv": "Viaplay",
     "force_provider": "bet365", "toppers_only": True, "bookmaker_stream": False,   # meewedden (3 nov 2026; was TOTO)
     "top_teams": ["manchester city", "manchester united", "liverpool", "arsenal", "chelsea", "tottenham",
                   "newcastle", "aston villa"],
     "angle": ("De Premier League zie je in Nederland bij Viaplay; één wedstrijd per speelronde zendt Prime Video "
               "uit. Een gratis livestream bij een bookmaker is er voor de Premier League niet.")},
    {"manual_only": True, "worker_slug": "bundesliga", "comp_slug": "bundesliga", "naam": "Bundesliga",
     "comp_id": "65eb00d99d1e7b5cb35fe067", "tv": "Viaplay",
     "force_provider": ["bet365", "711", "bet365"], "toppers_only": True,   # Bet365 streamt de Bundesliga (schema 4 nov 2026), afwisselen met 711
     "top_teams": ["bayern", "borussia dortmund", "bayer leverkusen", "rb leipzig", "eintracht frankfurt",
                   "vfb stuttgart"],
     "angle": ("De Bundesliga is in Nederland te zien bij Viaplay, waarvoor je een abonnement nodig hebt. "
               "Bij een vergunde bookmaker kijk je dit Duitse topduel ook zonder abonnement live mee.")},
    {"manual_only": True, "worker_slug": "ligue-1", "comp_slug": "ligue-1", "naam": "Ligue 1",
     "comp_id": "65de4c075bc6f2f430bb4ab7", "tv": "Viaplay",
     "force_provider": ["bet365", "711", "bet365", "starcasino"], "toppers_only": True,   # + Bet365 (schema 4 nov 2026); 711/Starcasino blijven (9 okt 2026)
     "top_teams": ["paris saint germain", "marseille", "monaco", "lyon", "lille", "lens", "nice"],
     "angle": ("De Ligue 1 zendt Viaplay in Nederland uit, maar daarvoor heb je een abonnement nodig. "
               "Bij een vergunde bookmaker volg je dit Franse topduel gratis met alleen een account.")},
    {"manual_only": True, "worker_slug": "primeira-liga", "comp_slug": "liga-portugal", "naam": "Liga Portugal",
     "comp_id": "67a377b8b6c71bb8630a5a5e", "tv": "Ziggo Sport",
     "force_provider": "bet365", "toppers_only": True, "bookmaker_stream": False,   # stream alleen als het Bet365-schema hem noemt (4 nov 2026)
     "top_teams": ["benfica", "porto", "sporting", "braga"],
     "angle": ("De Liga Portugal is in Nederland te zien bij Ziggo Sport. Welk kanaal het wordt, verschilt per "
               "wedstrijd.")},
    {"manual_only": True, "worker_slug": "mls", "comp_slug": "mls", "naam": "MLS",
     "comp_id": "65fc1d34604a0f6809865528", "tv": "Apple TV",
     "force_provider": "bet365", "toppers_only": True,
     "top_teams": ["inter miami", "los angeles fc", "los angeles galaxy", "la galaxy", "new york city",
                   "columbus crew", "seattle sounders"],
     "angle": ("De MLS zie je in Nederland bij Apple TV: sinds 2026 zitten alle wedstrijden in het gewone "
               "abonnement.")},
    # --- Eredivisie, KKD en Europese bekers (07-10-2026) ---
    # zender_soort: precieze uitleg per kanaal (lk_build.zender_uitleg). Het exacte kanaal (ESPN 2, Ziggo Sport 1)
    # komt uit de tv-gids zodra die het weet; tot dan staat er 'ESPN'/'Ziggo Sport' met uitleg dat het kanaal
    # ~een week vooraf bekend wordt (de ochtend/avond-tv-update werkt het artikel bij).
    # Geen bookmaker-stream (ESPN/Ziggo exclusief); aanbieder alleen voor live meewedden.
    {"manual_only": True, "worker_slug": "eredivisie", "comp_slug": "eredivisie", "naam": "Eredivisie",
     "comp_id": "65de2f987de877fdf6583d10", "tv": "ESPN", "zender_soort": "espn", "bookmaker_stream": False,
     "force_provider": "bet365",          # alleen live meewedden (3 nov 2026; was TOTO)
     "angle": "Alle Eredivisie-wedstrijden worden in Nederland live uitgezonden door ESPN."},
    {"manual_only": True, "worker_slug": "eerste-divisie", "comp_slug": "keuken-kampioen-divisie", "naam": "Keuken Kampioen Divisie",
     "comp_id": "65de4bc0a8777b9898d6374e", "tv": "ESPN", "zender_soort": "espn", "bookmaker_stream": False,
     "force_provider": "bet365",          # alleen live meewedden (3 nov 2026; was TOTO)
     "angle": "Alle wedstrijden in de Keuken Kampioen Divisie worden in Nederland live uitgezonden door ESPN."},
    # KNVB Beker (28-10-2026): ESPN heeft de rechten; exact kanaal (ESPN 1-4 / ESPN Extra) uit de tv-gids.
    {"manual_only": True, "worker_slug": "knvb-beker", "comp_slug": "knvb-beker", "naam": "KNVB Beker",
     "comp_id": "65de2f987de877fdf6583d0e", "tv": "ESPN", "zender_soort": "espn", "bookmaker_stream": False,
     "force_provider": "toto", "alleen_tv": True,          # alleen wedstrijden met een zender in de tv-gids
     # TOTO bewust behouden: TOTO is naamsponsor van de (TOTO) KNVB Beker.
     "angle": "De KNVB Beker is in Nederland live te zien bij ESPN."},
    {"evergreen": {"slug": "champions-league-gratis-live-kijken", "titel": "Champions League gratis live kijken: zender, stream en hoe laat"},
     "worker_slug": "champions-league", "comp_slug": "champions-league", "naam": "Champions League",
     "comp_id": "65de4adac046f4488dfdebc2", "tv": "Ziggo Sport", "zender_soort": "ziggo-uefa",
     "bookmaker_stream": False, "force_provider": "bet365", "toppers_only": True,
     "nl_clubs": NL_CLUBS, "top_teams": NL_CLUBS + EU_TOPPERS,
     "angle": "De Champions League is in Nederland te zien bij Ziggo Sport, dat de rechten heeft tot en met het seizoen 2030/31."},
    {"evergreen": {"slug": "europa-league-gratis-live-kijken", "titel": "Europa League gratis live kijken: zender, stream en hoe laat"},
     "worker_slug": "europa-league", "comp_slug": "europa-league", "naam": "Europa League",
     "comp_id": "65de4be481512ad1b77740b1", "tv": "Ziggo Sport", "zender_soort": "ziggo-uefa",
     "bookmaker_stream": False, "force_provider": "bet365", "toppers_only": True,   # meewedden (3 nov 2026; was TOTO)
     "nl_clubs": NL_CLUBS, "top_teams": NL_CLUBS + BE_CLUBS + EU_TOPPERS + EU_EXTRA,
     "angle": "De Europa League is in Nederland te zien bij Ziggo Sport, dat de rechten heeft tot en met het seizoen 2030/31."},
    {"evergreen": {"slug": "conference-league-gratis-live-kijken", "titel": "Conference League gratis live kijken: zender, stream en hoe laat"},
     "worker_slug": "conference-league", "comp_slug": "conference-league", "naam": "Conference League",
     "comp_id": "65de4bf0f348c222f01bed83", "tv": "Ziggo Sport", "zender_soort": "ziggo-uefa",
     "bookmaker_stream": False, "force_provider": "bet365", "toppers_only": True,
     "nl_clubs": NL_CLUBS, "top_teams": NL_CLUBS + BE_CLUBS + EU_TOPPERS + EU_EXTRA,
     "angle": "De Conference League is in Nederland te zien bij Ziggo Sport, net als de Europa League."},
    # Nations League: alle duels zijn te zien op Ziggo Sport (betaald); Oranje gratis op NPO.
    # bookmaker_stream=False: standaard geen stream beloven en de aanbieder alleen voor live
    # meewedden noemen. Uitzondering: noemt de tv-gids (waaroptv) een van onze aanbieders als
    # stream bij die wedstrijd, dan tonen we die stream wel (zie lk_match.build_fielddata).
    # We schrijven nooit dat 'geen enkele bookmaker' een duel uitzendt.
    # tv_per_match: afwijkende zender per wedstrijd uit data/tv_wedstrijden.json (NPO, Ziggo Sport 1),
    # anders tv_default.
    {"evergreen": {"slug": "nations-league-gratis-live-kijken", "titel": "Nations League gratis live kijken: zender, stream en hoe laat"},
     "worker_slug": "nations-league", "landen": True, "comp_slug": "uefa-nations-league", "naam": "Nations League",
     "comp_id": "66d5a7f7fb9f23ce90376ef4", "force_provider": "bet365",
     "tv_per_match": True, "tv_default": {"tv": "Ziggo Sport"}, "bookmaker_stream": False},
    # Afrika Cup-kwalificatie: alleen Marokko; niet op NL-tv, wel live bij Bet365 (volgens gebruiker)
    {"evergreen": {"slug": "afrika-cup-kwalificatie-gratis-live-kijken", "titel": "Afrika Cup-kwalificatie live kijken: zender, stream en hoe laat"},
     "worker_slug": "afrika-cup-kwalificatie", "landen": True, "comp_slug": "afrika-cup-of-nations",
     "naam": "Afrika Cup-kwalificatie", "comp_id": "6926ce5a5247b7619744eb7c", "tv": None,
     "force_provider": "bet365", "toppers_only": True, "top_teams": ["morocco"], "top_teams_nl": ["marokko"],
     "angle": ("Veel Marokkaanse voetbalfans in Nederland willen de Leeuwen van de Atlas live volgen, "
               "maar de kwalificatie voor de Afrika Cup is hier niet op de reguliere tv te zien."),
     "angle_other": ("De kwalificatie voor de Afrika Cup is in Nederland niet op de reguliere tv te zien, "
                     "maar je kunt dit duel wel gratis live streamen.")},
    # CONCACAF Nations League: alleen op verzoek (manual_only). Niet op NL-tv; stream per wedstrijd via --provider.
    {"worker_slug": "concacaf-nations-league", "landen": True, "comp_slug": "concacaf-nations-league",
     "naam": "CONCACAF Nations League", "comp_id": "67d94eb39a4451a4d52c444c", "tv": None,
     "force_provider": "bet365", "manual_only": True,
     "angle": ("Met onder meer Suriname, Curaçao, Aruba en Bonaire spelen er in de CONCACAF Nations League "
               "meerdere landen met een sterke band met Nederland. Toch is het toernooi hier niet op de "
               "reguliere tv te zien.")},
    # EK onder 21-kwalificatie: alleen Jong Oranje. Live op ESPN 1 (basispakket bij de meeste
    # tv-aanbieders). Geen bookmaker-stream beloven; aanbieder alleen voor live meewedden.
    {"evergreen": {"slug": "ek-kwalificatie-onder-21-gratis-live-kijken", "titel": "EK-kwalificatie onder 21 live kijken: zender, stream en hoe laat"},
     "worker_slug": "u21-ek-kwalificatie", "landen": True, "comp_slug": "ek-onder-21-kwalificatie",
     "naam": "EK onder 21-kwalificatie", "comp_id": "6abaf551b3633bce07b3312c", "tv": "ESPN 1",
     "bookmaker_stream": False, "tv_basis": True, "geen_ronde": True, "force_provider": "bet365",   # meewedden
     "toppers_only": True, "top_teams": ["netherlands u21"],
     "angle": ("De EK-kwalificatieduels van Jong Oranje worden in Nederland live uitgezonden door ESPN.")},
    # Oefeninterlands: alleen op verzoek (manual_only -> niet in de nachtelijke run),
    # via --league friendlies --fixture <id>. Aanbieder volgt waaroptv.nl (bv. 711).
    {"worker_slug": "friendlies", "landen": True, "comp_slug": "int-vriendschappelijke-wedstrijden",
     "naam": "oefeninterland", "comp_id": "65f9b20c402bb844e2ad0bf4", "tv": None,
     "force_provider": "711", "manual_only": True, "lidwoord": "een", "geen_ronde": True,
     "angle": ("Deze oefeninterland is in Nederland niet op de reguliere tv te zien, "
               "maar je kunt hem wel gratis live streamen.")},
]

# --- Tv-zender per wedstrijd (data/tv_wedstrijden.json, sleutel = fixture-id) ---
def _tv_match_map():
    try:
        raw = json.load(open(os.path.join(DATA, "tv_wedstrijden.json"), encoding="utf-8"))
    except Exception:
        return {}
    return {k: v for k, v in raw.items() if not k.startswith("_") and isinstance(v, dict)}
TV_MATCH = _tv_match_map()

def tv_match(fixture_id):
    """Tv-info voor één wedstrijd ({'tv','gratis','extra','voorbeschouwing'}) of None als onbekend."""
    e = TV_MATCH.get(str(fixture_id))
    return e if e and "tv" in e else None      # entry met alleen 'tv_be' laat de NL-zender ongemoeid (5-11-2026)

def tv_be(fixture_id):
    """Belgische zender voor één wedstrijd ({'tv_be': 'Play Sports 5', 'tv_be_extra': ...}) of None (5-11-2026)."""
    e = TV_MATCH.get(str(fixture_id)) or {}
    return {"tv": e["tv_be"], "extra": e.get("tv_be_extra")} if e.get("tv_be") else None

def angle_for_match(info, comp):
    """Introzin voor een competitie met tv per wedstrijd."""
    tv = (info or {}).get("tv")
    if not tv:
        return (f"Dit {comp}-duel wordt in Nederland niet door een reguliere tv-zender uitgezonden.")
    if (info or {}).get("gratis"):
        return "Voor deze wedstrijd heb je geen abonnement of betaalde dienst nodig."
    return f"Het duel is in Nederland live te zien op {tv}; daarvoor heb je wel een abonnement nodig."

# Belgische zenders: staan soms in het 'tv'-veld van data/tv_wedstrijden.json (Belgische clubs in de Europa
# en Conference League). Dan is de wedstrijd in België te zien, niet in Nederland — de tekst moet dat zeggen.
BE_ZENDERS = ("vrt", "vrt 1", "canvas", "een", "eén", "ketnet", "play sports", "play4", "play6", "play7",
              "vtm", "pickx", "rtbf", "tipik", "la une", "la deux", "club rtl")
_BE_RE = re.compile(r"\b(?:" + "|".join(re.escape(z) for z in BE_ZENDERS) + r")\b")


def is_belgisch(tv):
    """True bij een Belgische zender (dan is het duel in België te zien, niet in Nederland)."""
    t = (tv or "").strip().lower()
    return bool(t) and bool(_BE_RE.search(t)) and "ziggo" not in t and "espn" not in t


def is_ziggo(tv):
    return "ziggo" in (tv or "").lower()

# --- Data-mappings (hergebruikt uit opstellingen-agent) ---
def _load(fn):
    try:
        return json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    except Exception:
        return {}

TID_SLUG  = _load("tid_slug.json")               # API team-id -> website club-slug
CLUB_NAME = _load("club_name_slug_filled.json")  # clubnaam -> slug (gevulde clubs)
LANDEN_NL = _load("landen_nl.json")              # Engelse API-landnaam -> Nederlandse naam
_LANDEN_LOW = {k.lower(): v for k, v in LANDEN_NL.items()}   # API levert soms 'andorra'
# API-stadionnaam -> Nederlandse naam (null = onbetrouwbaar, weglaten). Zelfde bestand als in
# ../opstellingen-agent/data/stadions_nl.json.
STADIONS_NL = {k: v for k, v in _load("stadions_nl.json").items() if not k.startswith("_")}

def _stadion_key(s):
    import unicodedata, re
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()
_STADIONS_KEY = {_stadion_key(k): v for k, v in STADIONS_NL.items()}

def stadion_nl(name):
    """Stadionnaam zoals Nederlanders hem kennen; None als de API-naam als onbetrouwbaar is
    gemarkeerd (dan valt de tekst terug op de stad). Onbekend -> ongewijzigd."""
    name = (name or "").strip()
    if not name:
        return None
    if name in STADIONS_NL:
        return STADIONS_NL[name] or None
    key = _stadion_key(name)
    if key in _STADIONS_KEY:
        return _STADIONS_KEY[key] or None
    return name

try:
    CLUBS_NL = {k: v for k, v in json.load(open(os.path.join(DATA, "clubs_nl.json"), encoding="utf-8")).items() if not k.startswith("_")}
except Exception:
    CLUBS_NL = {}

def nl_name(name):
    """Vertaal een landenteam-naam naar het Nederlands; clubs naar de gangbare Nederlandse naam (data/clubs_nl.json).
    Jeugdelftallen: 'Slovenia U21' -> 'Jong Slovenië', 'Netherlands U21' -> 'Jong Oranje'."""
    if name in CLUBS_NL:
        return CLUBS_NL[name]
    if name and name.endswith(" U21"):
        base = name[:-4]
        if base == "Netherlands":
            return "Jong Oranje"
        return "Jong " + LANDEN_NL.get(base, LANDEN_NL.get(base.replace("-", " & "), base))
    if name in CLUBS_NL:
        return CLUBS_NL[name]
    return LANDEN_NL.get(name) or _LANDEN_LOW.get((name or "").lower(), name)

def club_slug(team_id, name=None):
    s = TID_SLUG.get(str(team_id))
    if s:
        return s
    if name and name in CLUB_NAME:
        return CLUB_NAME[name]
    return None
