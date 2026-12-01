"""Couche Streamlit partagée : langue, cache, filtres communs (session_state), graphiques, légendes.

Toute la logique de calcul est dans src/soai ; ce module ne fait qu'afficher.
"""
from __future__ import annotations

import sys
from pathlib import Path

import plotly.express as px
import streamlit as st

# Permet `streamlit run app/Accueil.py` même si le paquet n'a pas été installé avec pip -e
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from soai import i18n  # noqa: E402
from soai import population as P  # noqa: E402
from soai.config import MIN_N, POPULATION_LABEL, SURVEY_CAVEAT  # noqa: E402

COLORS = {"2026": "#1f5fa8", "2025": "#9bb8db", "France": "#1f5fa8", "Monde": "#c9ced6"}


# --------------------------------------------------------------------------
# Langue : le français est la langue source, l'anglais est traduit à l'affichage
# --------------------------------------------------------------------------
# Colonnes d'un tableau de résultats qui portent des libellés affichés
DISPLAY_COLS = ("answer", "label", "scope", "status", "freq", "effect", "group", "usage")
FILTER_NAMES = {"role_group": "rôle", "exp_band": "expérience", "org_band": "taille d'entreprise",
                "ic_pm": "position", "uses_ai": "usage de l'IA"}


def lang() -> str:
    """Langue choisie dans la barre latérale ('fr' ou 'en'), conservée d'une page à l'autre."""
    return st.session_state.get("p_lang", i18n.DEFAULT_LANG)


def t(text):
    """Traduit un texte de l'interface dans la langue choisie."""
    return i18n.translate(text, lang())


def note(text: str) -> str:
    """Traduit la note d'un `Result` (y compris les listes de groupes masqués)."""
    return i18n.note(text, lang())


def pct(value: float) -> str:
    return i18n.pct(value, lang())


def num(value: int) -> str:
    return i18n.num(value, lang())


def population() -> str:
    """Libellé de la population étudiée, dans la langue choisie."""
    return t(POPULATION_LABEL)


def tr_table(table):
    """Traduit les libellés d'un tableau de résultats juste avant l'affichage."""
    if lang() == "fr":
        return table
    out = table.copy()
    for col in DISPLAY_COLS:
        if col in out.columns:
            out[col] = out[col].map(t)
    return out


def describe_filters(filters: dict | None) -> str:
    """Texte lisible des filtres actifs, pour la légende de population."""
    parts = [f"{t(FILTER_NAMES.get(c, c))}{i18n.colon(lang())}{', '.join(t(str(x)) for x in v)}"
             for c, v in (filters or {}).items() if v]
    return (" ; " if lang() == "fr" else "; ").join(parts)


# --------------------------------------------------------------------------
# Données (cache)
# --------------------------------------------------------------------------
@st.cache_data(show_spinner="Chargement des réponses de l'enquête… / Loading survey responses…")
def load_year(year: int):
    """Lecture + harmonisation, mise en cache pour toute la session du serveur."""
    return P.load_year(year)


# --------------------------------------------------------------------------
# Filtres communs, conservés dans st.session_state d'une page à l'autre
# --------------------------------------------------------------------------
FILTERS = {
    "role_group": ("Rôle", P.ROLE_ORDER),
    "exp_band": ("Expérience professionnelle", P.EXP_LABELS),
    "org_band": ("Taille de l'entreprise", P.ORG_ORDER),
    "ic_pm": ("Position", ["Contributeur individuel", "Manager"]),
}


def _keep(key: str, default):
    """Recopie une valeur de widget dans une clé durable de session_state.

    Streamlit efface l'état d'un widget quand on change de page ; la clé « p_* »
    survit et sert de valeur initiale au widget sur la page suivante.
    """
    st.session_state[f"p_{key}"] = st.session_state.get(f"w_{key}", default)


def sidebar() -> dict:
    """Affiche le sélecteur de langue et les filtres communs, renvoie le contexte d'analyse."""
    st.session_state.setdefault("p_lang", i18n.DEFAULT_LANG)
    st.session_state["w_lang"] = st.session_state["p_lang"]
    st.sidebar.radio("Langue / Language", list(i18n.LANGS), format_func=i18n.LANGS.get,
                     horizontal=True, key="w_lang", on_change=_keep,
                     args=("lang", i18n.DEFAULT_LANG))
    st.sidebar.header(t("Population étudiée"))
    st.sidebar.caption(t("Base : {population}.").format(population=population()))
    filters = {}
    for col, (label, options) in FILTERS.items():
        st.session_state.setdefault(f"p_{col}", [])
        st.session_state[f"w_{col}"] = st.session_state[f"p_{col}"]
        # les valeurs restent en français (elles filtrent les données) ; seul l'affichage est traduit
        filters[col] = st.sidebar.multiselect(t(label), options, key=f"w_{col}", format_func=t,
                                              on_change=_keep, args=(col, []),
                                              placeholder=t("Tous"))
    st.sidebar.divider()
    st.sidebar.header(t("Points de comparaison"))
    for key, label, default in [("compare_2025", "Comparer avec 2025 (si harmonisé)", False),
                                ("show_world", "Afficher la référence « tous pays »", True)]:
        st.session_state.setdefault(f"p_{key}", default)
        st.session_state[f"w_{key}"] = st.session_state[f"p_{key}"]
        st.sidebar.toggle(t(label), key=f"w_{key}", on_change=_keep, args=(key, default))
    st.sidebar.divider()
    st.sidebar.caption(t(SURVEY_CAVEAT))

    d26, d25 = load_year(2026), load_year(2025)
    ctx = {
        "filters": filters,
        "fr26": P.select(d26, "France", filters=filters),
        "fr25": P.select(d25, "France", filters=filters),
        "w26": P.select(d26, "Monde", filters=filters),
        "compare_2025": st.session_state["p_compare_2025"],
        "show_world": st.session_state["p_show_world"],
    }
    st.sidebar.metric(t("Répondants dans la population filtrée (2026)"), num(len(ctx["fr26"])))
    return ctx


# --------------------------------------------------------------------------
# Légende de population : obligatoire sous chaque figure
# --------------------------------------------------------------------------
def population_caption(bases: dict, filters: dict | None = None, who: str = "",
                       note: str = "") -> None:
    """bases : {libellé (ex. 'France 2026'): n répondants ayant répondu}.

    `who` est attendu déjà traduit ; les libellés de `bases` et `note` sont traduits ici.
    """
    flt = describe_filters(filters)
    who_txt = who or population()
    if flt:
        who_txt += t(" ; filtres : ") + flt
    sep = i18n.colon(lang())
    ns = " · ".join(f"{' · '.join(t(part) for part in str(k).split(' · '))}{sep}n = {num(v)}"
                    for k, v in bases.items())
    note_txt = i18n.note(note, lang())
    st.caption(t("**Population** — {who}. **Répondants à cette question** — {ns}.")
               .format(who=who_txt, ns=ns) + (f" {note_txt}" if note_txt else ""))


def enough(n: int, label: str = "") -> bool:
    if n < MIN_N:
        st.warning(t("Pas assez de répondants {label}(n = {n} < {min_n}) pour afficher des pourcentages "
                     "fiables. Élargissez les filtres.").format(label=label, n=n, min_n=MIN_N))
        return False
    return True


# --------------------------------------------------------------------------
# Graphiques
# --------------------------------------------------------------------------
def hbar(table, y: str = "answer", x: str = "pct", color: str | None = None,
         title: str = "", height: int | None = None, xmax: float | None = None,
         sort: bool = True, color_map: dict | None = None):
    """Barres horizontales en pourcentage, étiquetées, axe partant de 0.

    Le tableau et `color_map` sont fournis en français ; ils sont traduits ici.
    """
    df = tr_table(table).copy()
    if sort and color is None:
        df = df.sort_values(x)
    n_cat = df[y].nunique()
    fig = px.bar(df, x=x, y=y, color=color, orientation="h", barmode="group",
                 text=df[x].map(pct),
                 color_discrete_map={t(k): c for k, c in (color_map or COLORS).items()},
                 color_discrete_sequence=["#1f5fa8", "#9bb8db", "#c9ced6"],
                 hover_data=[c for c in ("n", "base") if c in df.columns])
    fig.update_traces(textposition="outside", cliponaxis=False)
    if color:
        # Plotly dessine la 1re série en bas du groupe : on inverse pour la mettre en haut
        fig.data = fig.data[::-1]
        fig.update_layout(legend_traceorder="reversed")
    fig.update_layout(title=title, xaxis_title=t("% des répondants à la question"), yaxis_title=None,
                      xaxis_range=[0, xmax or min(100, df[x].max() * 1.2 + 5)],
                      height=height or max(260, 38 * n_cat * (2 if color else 1) + 90),
                      legend_title=None, margin=dict(l=10, r=30, t=50 if title else 20, b=10),
                      yaxis=dict(categoryorder="array",
                                 categoryarray=list(dict.fromkeys(df[y]))[::-1] if color else None))
    st.plotly_chart(fig, use_container_width=True)


def with_reference(res_fr, res_world, label_col: str = "answer"):
    """Assemble un résultat France et un résultat tous pays pour un graphique groupé."""
    import pandas as pd
    return pd.concat([res_fr.table.assign(scope="France"),
                      res_world.table.assign(scope="Monde")], ignore_index=True)


def page_header(title: str, question: str, owner: str = "") -> None:
    """`title` et `question` sont fournis en français et traduits ici."""
    st.title(t(title))
    st.markdown(t("**Question de l'axe :** {question}").format(question=t(question)))
    if owner:
        st.caption(t("Responsable de l'axe : {owner}").format(owner=owner))
