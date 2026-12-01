"""Couche Streamlit partagée : cache, filtres communs (session_state), graphiques, légendes.

Toute la logique de calcul est dans src/soai ; ce module ne fait qu'afficher.
"""
from __future__ import annotations

import sys
from pathlib import Path

import plotly.express as px
import streamlit as st

# Permet `streamlit run app/Accueil.py` même si le paquet n'a pas été installé avec pip -e
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from soai import population as P  # noqa: E402
from soai.config import MIN_N, POPULATION_LABEL, SURVEY_CAVEAT  # noqa: E402

COLORS = {"2026": "#1f5fa8", "2025": "#9bb8db", "France": "#1f5fa8", "Monde": "#c9ced6"}


# --------------------------------------------------------------------------
# Données (cache)
# --------------------------------------------------------------------------
@st.cache_data(show_spinner="Chargement des réponses de l'enquête…")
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
    """Affiche les filtres communs et renvoie le contexte d'analyse."""
    st.sidebar.header("Population étudiée")
    st.sidebar.caption(f"Base : {POPULATION_LABEL}.")
    filters = {}
    for col, (label, options) in FILTERS.items():
        st.session_state.setdefault(f"p_{col}", [])
        st.session_state[f"w_{col}"] = st.session_state[f"p_{col}"]
        filters[col] = st.sidebar.multiselect(label, options, key=f"w_{col}",
                                              on_change=_keep, args=(col, []),
                                              placeholder="Tous")
    st.sidebar.divider()
    st.sidebar.header("Points de comparaison")
    for key, label, default in [("compare_2025", "Comparer avec 2025 (si harmonisé)", False),
                                ("show_world", "Afficher la référence « tous pays »", True)]:
        st.session_state.setdefault(f"p_{key}", default)
        st.session_state[f"w_{key}"] = st.session_state[f"p_{key}"]
        st.sidebar.toggle(label, key=f"w_{key}", on_change=_keep, args=(key, default))
    st.sidebar.divider()
    st.sidebar.caption(SURVEY_CAVEAT)

    d26, d25 = load_year(2026), load_year(2025)
    ctx = {
        "filters": filters,
        "fr26": P.select(d26, "France", filters=filters),
        "fr25": P.select(d25, "France", filters=filters),
        "w26": P.select(d26, "Monde", filters=filters),
        "compare_2025": st.session_state["p_compare_2025"],
        "show_world": st.session_state["p_show_world"],
    }
    st.sidebar.metric("Répondants dans la population filtrée (2026)", f"{len(ctx['fr26']):,}".replace(",", " "))
    return ctx


# --------------------------------------------------------------------------
# Légende de population : obligatoire sous chaque figure
# --------------------------------------------------------------------------
def population_caption(bases: dict, filters: dict | None = None, who: str = "",
                       note: str = "") -> None:
    """bases : {libellé (ex. 'France 2026'): n répondants ayant répondu}."""
    flt = P.describe_filters(filters)
    who_txt = who or POPULATION_LABEL
    if flt:
        who_txt += f" ; filtres : {flt}"
    ns = " · ".join(f"{k} : n = {v:,}".replace(",", " ") for k, v in bases.items())
    st.caption(f"**Population** — {who_txt}. **Répondants à cette question** — {ns}."
               + (f" {note}" if note else ""))


def enough(n: int, label: str = "") -> bool:
    if n < MIN_N:
        st.warning(f"Pas assez de répondants {label}(n = {n} < {MIN_N}) pour afficher des "
                   "pourcentages fiables. Élargissez les filtres.")
        return False
    return True


# --------------------------------------------------------------------------
# Graphiques
# --------------------------------------------------------------------------
def hbar(table, y: str = "answer", x: str = "pct", color: str | None = None,
         title: str = "", height: int | None = None, xmax: float | None = None,
         sort: bool = True, color_map: dict | None = None):
    """Barres horizontales en pourcentage, étiquetées, axe partant de 0."""
    t = table.copy()
    if sort and color is None:
        t = t.sort_values(x)
    n_cat = t[y].nunique()
    fig = px.bar(t, x=x, y=y, color=color, orientation="h", barmode="group",
                 text=t[x].map(lambda v: f"{v:.0f} %"),
                 color_discrete_map=color_map or COLORS,
                 color_discrete_sequence=["#1f5fa8", "#9bb8db", "#c9ced6"],
                 hover_data=[c for c in ("n", "base") if c in t.columns])
    fig.update_traces(textposition="outside", cliponaxis=False)
    if color:
        # Plotly dessine la 1re série en bas du groupe : on inverse pour la mettre en haut
        fig.data = fig.data[::-1]
        fig.update_layout(legend_traceorder="reversed")
    fig.update_layout(title=title, xaxis_title="% des répondants à la question", yaxis_title=None,
                      xaxis_range=[0, xmax or min(100, t[x].max() * 1.2 + 5)],
                      height=height or max(260, 38 * n_cat * (2 if color else 1) + 90),
                      legend_title=None, margin=dict(l=10, r=30, t=50 if title else 20, b=10),
                      yaxis=dict(categoryorder="array",
                                 categoryarray=list(dict.fromkeys(t[y]))[::-1] if color else None))
    st.plotly_chart(fig, use_container_width=True)


def with_reference(res_fr, res_world, label_col: str = "answer"):
    """Assemble un résultat France et un résultat tous pays pour un graphique groupé."""
    import pandas as pd
    return pd.concat([res_fr.table.assign(scope="France"),
                      res_world.table.assign(scope="Monde")], ignore_index=True)


def page_header(title: str, question: str, owner: str = "") -> None:
    st.title(title)
    st.markdown(f"**Question de l'axe :** {question}")
    if owner:
        st.caption(f"Responsable de l'axe : {owner}")
