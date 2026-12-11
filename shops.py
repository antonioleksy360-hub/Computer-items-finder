"""Pobieranie ofert ze sklepów.

Zamiast osobnych selektorów dla każdego sklepu użyty jest ogólny detektor:
szuka linków, w których nazwie jest karta graficzna, i bierze cenę z najbliższego
"kafelka" produktu. Działa na stronach wyszukiwania renderowanych po stronie serwera.
Jeśli sklep ładuje wyniki JavaScriptem albo blokuje boty - dostaniesz komunikat
i trzeba dopisać dla niego osobną obsługę (np. Playwright).
"""
import random
import re
from urllib.parse import quote_plus, urljoin

import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; GPUFinder/0.1; uzytek osobisty)",
    "Accept-Language": "pl-PL,pl;q=0.9",
}

# Adresy wyszukiwarek sklepów - sprawdź, czy nadal działają, i popraw w razie potrzeby.
SHOPS = {
    "x-kom": "https://www.x-kom.pl/szukaj?q={q}",
    "Morele": "https://www.morele.net/wyszukiwarka/?q={q}",
    "Komputronik": "https://www.komputronik.pl/search/category/1?query={q}",
    "Proshop": "https://www.proshop.pl/?s={q}",
    "Media Expert": "https://www.mediaexpert.pl/search?query[querystring]={q}",
    "Media Markt": "https://mediamarkt.pl/pl/search.html?query={q}",
    "RTV Euro AGD": "https://www.euro.com.pl/search.bhtml?keyword={q}",
    "Neonet": "https://www.neonet.pl/search.html?query={q}",
}

PRICE_RE = re.compile(
    r"(\d{1,3}(?:[\s\u00a0\u202f]\d{3})+|\d+)(?:[.,](\d{1,2}))?\s*(?:zł|PLN)", re.I
)
GPU_WORDS = re.compile(r"RTX|\bRX\b|ARC|GEFORCE|RADEON", re.I)


def parse_prices(text):
    prices = []
    for whole, dec in PRICE_RE.findall(text):
        value = int(re.sub(r"\D", "", whole)) + (int(dec.ljust(2, "0")) / 100 if dec else 0)
        if value >= 300:  # odsiewa raty "od 85 zł/mies." itp.
            prices.append(value)
    return prices


def parse_listing(html, base_url, shop):
    soup = BeautifulSoup(html, "html.parser")
    offers = {}
    for a in soup.find_all("a", href=True):
        title = (a.get("title") or a.get_text(" ", strip=True) or "").strip()
        if len(title) < 8 or not GPU_WORDS.search(title):
            continue
        node, prices = a, []
        for _ in range(6):
            node = node.parent
            if node is None:
                break
            prices = parse_prices(node.get_text(" ", strip=True))
            if prices:
                break
        if not prices:
            continue
        url = urljoin(base_url, a["href"])
        price = min(prices)
        if url not in offers or price < offers[url]["price"]:
            offers[url] = {"shop": shop, "title": title, "price": price, "url": url}
    return list(offers.values())


def _live(shop, model):
    url = SHOPS[shop].format(q=quote_plus(model["line"]))
    resp = requests.get(url, headers=HEADERS, timeout=20)
    resp.raise_for_status()
    return parse_listing(resp.text, url, shop)


def _demo(shop, model):
    rnd = random.Random(f"{shop}-{model['name']}")
    prefix = "GeForce " if "RTX" in model["line"] else "Radeon " if "RX" in model["line"] else "Intel "
    offers = []
    for brand, tail in rnd.sample(
        [("ASUS", "DUAL OC"), ("MSI", "VENTUS 2X"), ("Gigabyte", "WINDFORCE OC"),
         ("Palit", "Infinity 2"), ("Sapphire", "PULSE"), ("Gainward", "Python")], 3):
        price = round(model["base"] * rnd.uniform(0.9, 1.25), 2)
        offers.append({
            "shop": f"{shop} (demo)",
            "title": f"{brand} {prefix}{model['line']} {model['vram']}GB {tail}",
            "price": price,
            "url": "https://example.com/",
        })
    return offers


def search(shop, model, demo=False):
    return _demo(shop, model) if demo else _live(shop, model)
