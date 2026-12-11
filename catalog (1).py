"""Lista modeli kart + dopasowanie nazw produktów ze sklepów do wybranego modelu."""
import re

# base = orientacyjna cena w zł (używana tylko do domyślnego zakresu suwaka i danych demo)
MODELS = [
    {"name": "GeForce RTX 5050 8 GB",      "line": "RTX 5050",    "vram": 8,  "base": 900},
    {"name": "GeForce RTX 5060 8 GB",      "line": "RTX 5060",    "vram": 8,  "base": 1350},
    {"name": "GeForce RTX 5060 Ti 8 GB",   "line": "RTX 5060 Ti", "vram": 8,  "base": 1750},
    {"name": "GeForce RTX 5060 Ti 8 GB - triple fan", "line": "RTX 5060 Ti", "vram": 8, "base": 1750,
     "cooling": "3 wentylatory (triple)"},
    {"name": "GeForce RTX 5060 Ti 16 GB",  "line": "RTX 5060 Ti", "vram": 16, "base": 2050},
    {"name": "GeForce RTX 5070 12 GB",     "line": "RTX 5070",    "vram": 12, "base": 2450},
    {"name": "GeForce RTX 5070 Ti 16 GB",  "line": "RTX 5070 Ti", "vram": 16, "base": 3800},
    {"name": "GeForce RTX 5080 16 GB",     "line": "RTX 5080",    "vram": 16, "base": 5200},
    {"name": "GeForce RTX 5090 32 GB",     "line": "RTX 5090",    "vram": 32, "base": 11000},
    {"name": "Radeon RX 9060 XT 8 GB",     "line": "RX 9060 XT",  "vram": 8,  "base": 1350},
    {"name": "Radeon RX 9060 XT 16 GB",    "line": "RX 9060 XT",  "vram": 16, "base": 1650},
    {"name": "Radeon RX 9070 16 GB",       "line": "RX 9070",     "vram": 16, "base": 2500},
    {"name": "Radeon RX 9070 XT 16 GB",    "line": "RX 9070 XT",  "vram": 16, "base": 2800},
    {"name": "Intel Arc B580 12 GB",       "line": "Arc B580",    "vram": 12, "base": 1100},
    {"name": "GeForce RTX 4060 8 GB",           "line": "RTX 4060",            "vram": 8,  "base": 1100},
    {"name": "GeForce RTX 4060 Ti 8 GB",        "line": "RTX 4060 Ti",         "vram": 8,  "base": 1500},
    {"name": "GeForce RTX 4060 Ti 16 GB",       "line": "RTX 4060 Ti",         "vram": 16, "base": 1900},
    {"name": "GeForce RTX 4070 12 GB",          "line": "RTX 4070",            "vram": 12, "base": 2300},
    {"name": "GeForce RTX 4070 Super 12 GB",    "line": "RTX 4070 Super",      "vram": 12, "base": 2600},
    {"name": "GeForce RTX 4070 Ti Super 16 GB", "line": "RTX 4070 Ti Super",   "vram": 16, "base": 3900},
    {"name": "GeForce RTX 4080 Super 16 GB",    "line": "RTX 4080 Super",      "vram": 16, "base": 5200},
    {"name": "GeForce RTX 4090 24 GB",          "line": "RTX 4090",            "vram": 24, "base": 9000},
    {"name": "GeForce RTX 3050 6 GB",           "line": "RTX 3050",            "vram": 6,  "base": 700},
    {"name": "GeForce RTX 3060 12 GB",          "line": "RTX 3060",            "vram": 12, "base": 1100},
    {"name": "Radeon RX 6600 8 GB",             "line": "RX 6600",             "vram": 8,  "base": 800},
    {"name": "Radeon RX 7600 8 GB",             "line": "RX 7600",             "vram": 8,  "base": 1000},
    {"name": "Radeon RX 7600 XT 16 GB",         "line": "RX 7600 XT",          "vram": 16, "base": 1300},
    {"name": "Radeon RX 7700 XT 12 GB",         "line": "RX 7700 XT",          "vram": 12, "base": 1700},
    {"name": "Radeon RX 7800 XT 16 GB",         "line": "RX 7800 XT",          "vram": 16, "base": 2200},
    {"name": "Radeon RX 7900 GRE 16 GB",        "line": "RX 7900 GRE",         "vram": 16, "base": 2700},
    {"name": "Radeon RX 7900 XT 20 GB",         "line": "RX 7900 XT",          "vram": 20, "base": 3300},
    {"name": "Radeon RX 7900 XTX 24 GB",        "line": "RX 7900 XTX",         "vram": 24, "base": 4000},
]
BY_NAME = {m["name"]: m for m in MODELS}

_SUFFIXES = {"TI", "XT", "SUPER", "GRE"}


def _norm(text):
    """'RTX5060Ti 8GB' -> 'RTX 5060 TI 8 GB' (ujednolicenie zapisu)."""
    t = text.upper().replace("-", " ").replace("_", " ")
    t = re.sub(r"(?<=[A-Z])(?=\d)|(?<=\d)(?=[A-Z])", " ", t)
    return re.sub(r"\s+", " ", t).strip()


# Gotowe komputery, laptopy i zestawy - to nie są karty graficzne
_NOT_A_CARD = re.compile(
    r"KOMPUTER|LAPTOP|NOTEBOOK|DESKTOP|ZESTAW|ALL IN ONE|\bPC\b|\bGAMING PC\b|"
    r"\bCORE\s?I[3579]\b|\bI[3579][- ]?\d{3,5}|\bULTRA\s?[3579]\b|RYZEN|\bSSD\b|\bRAM\b|"
    r"WINDOWS|\bMSI (?:THIN|CYBORG|KATANA|STEALTH|VECTOR)\b|OBUDOW|PLYTA GLOWNA|PŁYTA GŁÓWNA"
)


def matches(title, model):
    """Czy nazwa produktu to dokładnie ten model (np. 5060 NIE łapie 5060 Ti)."""
    if _NOT_A_CARD.search(title.upper()):
        return False
    t = _norm(title)
    tokens = _norm(model["line"]).split()
    forbidden = _SUFFIXES - set(tokens)
    pattern = r"\b" + r"\s+".join(map(re.escape, tokens)) + r"\b"
    if forbidden:
        pattern += r"(?!\s+(?:" + "|".join(forbidden) + r")\b)"
    if not re.search(pattern, t):
        return False
    # jeśli nazwa podaje pamięć, musi być zgodna z wybraną
    mentioned = [int(x) for x in re.findall(r"(?<!\d)(\d{1,2}) ?GB\b", t)]
    vram_values = [v for v in mentioned if v in (4, 6, 8, 10, 12, 16, 20, 24, 32)]
    if vram_values and model["vram"] not in vram_values:
        return False
    return True


# Filtr chłodzenia - po słowach w nazwie produktu (sklepy zwykle podają nazwę serii chłodzenia)
_TRIPLE = re.compile(r"TRIPLE|TRIO|TRI-X|WINDFORCE|\b3\s?FAN|STRIX|TUF|SUPRIM|EAGLE")
_DUAL = re.compile(r"\bDUAL|\b2X\b|\b2\s?FAN|PULSE")


def cooling_ok(title, mode):
    t = title.upper()
    if mode.startswith("3"):
        return bool(_TRIPLE.search(t))
    if mode.startswith("2"):
        return bool(_DUAL.search(t))
    return True
