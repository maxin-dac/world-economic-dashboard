"""Country favorites shown in the sidebar and on the country profile."""

import streamlit as st

from core.data import load_data
from core.icons import svg
from translations import t
from views.common import cname

FAV_KEY = "fav_iso3"
PENDING_KEY = "cp_pending_country"
TOKEN_KEY = "cp_country_token"
PROFILE_PAGE = "views/country_profile.py"


@st.cache_data(show_spinner=False)
def _country_index() -> dict:
    df = load_data()
    pairs = df[["iso3", "country"]].dropna().drop_duplicates("iso3")
    fwd = dict(zip(pairs["iso3"], pairs["country"]))
    return {"by_iso3": fwd, "by_name": {v: k for k, v in fwd.items()}}


def get_favorites() -> list:
    if FAV_KEY not in st.session_state:
        try:
            raw = st.query_params.get_all("fav")
        except Exception:
            raw = []
        known = _country_index()["by_iso3"]
        st.session_state[FAV_KEY] = [c.upper() for c in raw if c.upper() in known]
    return st.session_state[FAV_KEY]


def is_favorite(country_name: str) -> bool:
    idx = _country_index()["by_name"]
    return idx.get(country_name) in get_favorites()


def _sync_query_params(favs: list) -> None:
    try:
        if favs:
            st.query_params["fav"] = favs
        else:
            st.query_params.pop("fav", None)
    except Exception:
        pass


def toggle_favorite(country_name: str) -> None:
    iso3 = _country_index()["by_name"].get(country_name)
    if not iso3:
        return
    favs = get_favorites()
    favs = [f for f in favs if f != iso3] if iso3 in favs else favs + [iso3]
    st.session_state[FAV_KEY] = favs
    _sync_query_params(favs)


def remove_favorite(iso3: str) -> None:
    favs = [f for f in get_favorites() if f != iso3]
    st.session_state[FAV_KEY] = favs
    _sync_query_params(favs)


def render_favorites_menu(lang: str) -> None:
    favs = get_favorites()
    idx = _country_index()["by_iso3"]

    st.markdown(
        f'<div class="fav-head"><span class="fav-head-icon">{svg("star", 13)}</span>'
        f'<span>{t("fav_title", lang)}</span></div>',
        unsafe_allow_html=True,
    )

    if not favs:
        st.caption(t("fav_empty", lang))
        return

    for iso3 in favs:
        name = idx.get(iso3, iso3)
        row = st.columns([4.2, 0.8], vertical_alignment="center")
        with row[0]:
            if st.button(
                cname(name, lang),
                key=f"fav_open_{lang}_{iso3}",
                icon=":material/arrow_outward:",
                help=t("fav_open_help", lang),
                width="stretch",
            ):
                st.session_state[PENDING_KEY] = name
                st.switch_page(PROFILE_PAGE)
        with row[1]:
            if st.button(
                "",
                key=f"fav_del_{lang}_{iso3}",
                icon=":material/close:",
                help=t("fav_remove_help", lang),
            ):
                remove_favorite(iso3)
                st.rerun()


def favorite_star(lang: str, country_name: str) -> None:
    starred = is_favorite(country_name)
    label = t("fav_remove_help", lang) if starred else t("fav_add_help", lang)
    clicked = st.button(
        label,
        key=f"fav_star_{lang}",
        icon=":material/star:" if starred else ":material/star_outline:",
        type="tertiary" if starred else "secondary",
        width="stretch",
    )
    if clicked:
        toggle_favorite(country_name)
        st.rerun()


def render_favorite_chips(lang: str, current_country: str) -> None:
    favs = get_favorites()
    idx = _country_index()["by_iso3"]
    entries = [(iso3, idx[iso3]) for iso3 in favs if iso3 in idx and idx[iso3] != current_country]
    if not entries:
        return
    st.caption(t("fav_switch_hint", lang))
    token = st.session_state.get(TOKEN_KEY, "base")
    chip_cols = st.columns(min(6, len(entries)))
    for i, (iso3, dataset_name) in enumerate(entries):
        with chip_cols[i % len(chip_cols)]:
            if st.button(
                cname(dataset_name, lang),
                key=f"fav_chip_{lang}_{token}_{iso3}",
                width="stretch",
            ):
                st.session_state[PENDING_KEY] = dataset_name
                st.rerun()


def consume_pending_country(lang: str, all_countries: list) -> str | None:
    pending = st.session_state.pop(PENDING_KEY, None)
    if pending and pending in all_countries:
        st.session_state.pop(f"cp_country_{lang}", None)
        st.session_state[TOKEN_KEY] = pending
        return pending
    st.session_state.setdefault(TOKEN_KEY, "base")
    return None


def profile_widget_key(lang: str) -> str:
    st.session_state.setdefault(TOKEN_KEY, "base")
    return f"cp_country_{lang}_{st.session_state[TOKEN_KEY]}"
