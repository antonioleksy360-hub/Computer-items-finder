import pandas as pd
import streamlit as st

import catalog
import shops

st.set_page_config(page_title="Wyszukiwarka kart graficznych", page_icon="🎮", layout="wide")
st.title("🎮 Wyszukiwarka kart graficznych")


@st.cache_data(ttl=900, show_spinner=False)
def run_search(shop, model_name):
    model = catalog.BY_NAME[model_name]
    offers = shops.search(shop, model)
    return [o for o in offers if catalog.matches(o["title"], model)], len(offers)


with st.sidebar:
    st.header("Czego szukasz?")
    model_name = st.selectbox("Karta graficzna", [m["name"] for m in catalog.MODELS], index=3)
    model = catalog.BY_NAME[model_name]

    base = model["base"]
    hi = st.number_input(
        "Maksymalna cena (zł)", min_value=300, max_value=30000,
        value=int(base * 1.3) // 50 * 50, step=50, key=f"price_{model_name}",
    )
    lo = 0
    cooling = st.selectbox("Chłodzenie", ["Dowolne", "3 wentylatory (triple)", "2 wentylatory (dual)"],
                           help="Filtr działa po słowach w nazwie produktu, np. TRIPLE, TRIO, WINDFORCE, DUAL.")
    chosen = st.multiselect("Sklepy", list(shops.SHOPS), default=list(shops.SHOPS))
    if st.button("🔄 Szukaj od nowa"):
        st.cache_data.clear()

if not chosen:
    st.info("Wybierz co najmniej jeden sklep.")
    st.stop()

rows, problems, total_found = [], [], 0
with st.spinner("Przeszukuję sklepy..."):
    for shop in chosen:
        try:
            offers, seen = run_search(shop, model_name)
            total_found += seen
            rows += offers
            if not offers:
                problems.append(f"**{shop}**: brak pasujących ofert (znaleziono {seen} produktów).")
        except Exception as e:
            link = shops.search_url(shop, model)
            if "403" in str(e) or "429" in str(e):
                problems.append(f"**{shop}**: sklep blokuje automatyczne zapytania. "
                                f"[Sprawdź ręcznie w sklepie]({link})")
            else:
                problems.append(f"**{shop}**: błąd pobierania ({e}). [Sprawdź ręcznie w sklepie]({link})")

df = pd.DataFrame(rows, columns=["shop", "title", "price", "url"])
effective_cooling = model.get("cooling", cooling)
if effective_cooling != "Dowolne" and not df.empty:
    df = df[df["title"].map(lambda t: catalog.cooling_ok(t, effective_cooling)).astype(bool)]
in_range = df[(df["price"] >= lo) & (df["price"] <= hi)].sort_values("price")

c1, c2, c3 = st.columns(3)
c1.metric("Oferty w zakresie", len(in_range))
c2.metric("Najtańsza oferta", f"{in_range['price'].min():.2f} zł" if len(in_range) else "-")
c3.metric("Droższe niż limit", len(df) - len(in_range))

if len(in_range):
    top = in_range.iloc[0]
    st.success(f"💸 Najtańsza: **{top['price']:.2f} zł** - {top['shop']} - {top['title']}")
    st.link_button("Otwórz ofertę w sklepie", top["url"])

COLS = {
    "shop": "Sklep",
    "title": "Produkt",
    "price": st.column_config.NumberColumn("Cena", format="%.2f zł"),
    "url": st.column_config.LinkColumn("Link", display_text="Otwórz"),
}

if in_range.empty:
    st.info(f"Brak ofert „{model_name}” do {hi} zł. Spróbuj podnieść maksymalną cenę.")
else:
    st.subheader("Najtańsza oferta w każdym sklepie")
    best = in_range.groupby("shop", as_index=False).first().sort_values("price")
    st.dataframe(best[["shop", "price", "title", "url"]], column_config=COLS,
                 hide_index=True, width="stretch")
    with st.expander(f"Wszystkie oferty ({len(in_range)})"):
        st.dataframe(in_range, column_config=COLS, hide_index=True, width="stretch")

if problems:
    with st.expander(f"Uwagi ({len(problems)})"):
        for p in problems:
            st.markdown("- " + p)
        st.caption("Część sklepów (np. x-kom, Komputronik, Media Expert) blokuje automatyczne zapytania "
                   "z serwerów. Spróbuj innych sklepów albo sprawdź je ręcznie linkiem.")
