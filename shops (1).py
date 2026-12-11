"""Pobieranie ofert ze sklepów.

Zamiast osobnych selektorów dla każdego sklepu użyty jest ogólny detektor:
szuka linków, w których nazwie jest karta graficzna, i bierze cenę z najbliższego
"kafelka" produktu. Działa na stronach wyszukiwania renderowanych po stronie serwera.
Jeśli sklep ładuje wyniki JavaScriptem albo blokuje boty - dostaniesz komunikat
i trzeba dopisać dla niego osobną obsługę (np. Playwright).
"""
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


AFTER_RE = re.compile(r"^\s{0,2}(?:/\s?m|mies|mc\b|rat)", re.I)
BEFORE_RE = re.compile(r"(?:\d\s?[x×]\s*|\brat\w*:?\s*)$", re.I)


def parse_prices(text, min_price=300):
    """Zwraca ceny z tekstu, pomijając raty i kwoty zbyt niskie jak na ten produkt."""
    prices = []
    for m in PRICE_RE.finditer(text):
        whole, dec = m.group(1), m.group(2)
        before = text[max(0, m.start() - 8): m.start()]
        after = text[m.end(): m.end() + 8]
        if AFTER_RE.search(after) or BEFORE_RE.search(before):
            continue
        value = int(re.sub(r"\D", "", whole)) + (int(dec.ljust(2, "0")) / 100 if dec else 0)
        if value >= min_price:
            prices.append(value)
    return prices


def parse_listing(html, base_url, shop, min_price=300):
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
            prices = parse_prices(node.get_text(" ", strip=True), min_price)
            if prices:
                break
        if not prices:
            continue
        url = urljoin(base_url, a["href"])
        price = min(prices)
        if url not in offers or price < offers[url]["price"]:
            offers[url] = {"shop": shop, "title": title, "price": price, "url": url}
    return list(offers.values())


def search_url(shop, model):
    return SHOPS[shop].format(q=quote_plus("karta graficzna " + model["line"]))


def _live(shop, model):
    url = search_url(shop, model)
    resp = requests.get(url, headers=HEADERS, timeout=20)
    resp.raise_for_status()
    offers = parse_listing(resp.text, url, shop, min_price=model["base"] * 0.5)
    return [o for o in offers if o["price"] <= model["base"] * 3]


def search(shop, model):
    return _live(shop, model)
