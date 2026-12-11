"""Lista modeli kart + dopasowanie nazw produktów ze sklepów do wybranego modelu."""
import re

# base = orientacyjna cena w zł (używana tylko do domyślnego zakresu suwaka i danych demo)
MODELS = [
    {"name": "GeForce RTX 5050 8 GB",      "line": "RTX 5050",    "vram": 8,  "base": 900},
    {"name": "GeForce RTX 5060 8 GB",      "line": "RTX 5060",    "vram": 8,  "base": 1350},
    {"name": "GeForce RTX 5060 Ti 8 GB",   "line": "RTX 5060 Ti", "vram": 8,  "base": 1750},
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
]
BY_NAME = {m["name"]: m for m in MODELS}

_SUFFIXES = {"TI", "XT", "SUPER", "GRE"}


def _norm(text):
    """'RTX5060Ti 8GB' -> 'RTX 5060 TI 8 GB' (ujednolicenie zapisu)."""
    t = text.upper().replace("-", " ").replace("_", " ")
    t = re.sub(r"(?<=[A-Z])(?=\d)|(?<=\d)(?=[A-Z])", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def matches(title, model):
    """Czy nazwa produktu to dokładnie ten model (np. 5060 NIE łapie 5060 Ti)."""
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
