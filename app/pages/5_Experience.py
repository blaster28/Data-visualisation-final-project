"""Axe 5 - Expérience développeur."""
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Axe 5 · Expérience", layout="wide")
import ui  # noqa: E402
from soai.axes import experience as E  # noqa: E402

ctx = ui.sidebar()
fr, world = ctx["fr26"], ctx["w26"]
ui.page_header("Axe 5 · Expérience développeur",
               "Comment les développeurs vivent-ils l'IA : utilité par tâche, satisfaction, réticences ?",
               owner="Thomas Ponchel")
USERS = f"{ui.POPULATION_LABEL}, utilisant des outils d'IA"


def fr_world(func):
    r = func(fr)
    table, bases = r.table.assign(scope="France"), {"France 2026": r.base}
    if ctx["show_world"]:
        rw = func(world)
        table = pd.concat([table, rw.table.assign(scope="Monde")])
        bases["Tous pays 2026"] = rw.base
    return r, table, bases


tab1, tab2, tab3, tab4 = st.tabs(["Attitude", "Utilité et satisfaction par tâche",
                                  "Tâches confiées à l'IA", "Réticences"])

with tab1:
    r, table, bases = fr_world(E.sentiment)
    if ui.enough(r.base):
        ui.hbar(table, color="scope", xmax=100)
        ui.population_caption(bases, ctx["filters"], who=USERS,
                              note="« Not sure » exclu.")
    if ctx["compare_2025"]:
        st.subheader("2025 vs 2026")
        ry = E.sentiment_years({2025: ctx["fr25"], 2026: fr})
        if ui.enough(ry.base):
            ui.hbar(ry.table, color="year", xmax=100)
            ui.population_caption({f"France {y}": n for y, n in ry.bases.items()}, ctx["filters"],
                                  who=USERS, note="Libellés regroupés en 3 niveaux (voir docs/HARMONISATION.md).")
    st.subheader("Satisfaction au travail selon l'usage")
    rj = E.jobsat_by_usage(fr)
    if not rj.table.empty:
        st.dataframe(rj.table.rename(columns={"usage": "Usage", "n": "Répondants",
                                              "median": "Médiane (0-10)", "mean": "Moyenne"}),
                     hide_index=True, use_container_width=True)
        ui.population_caption({"France 2026": rj.base}, ctx["filters"], note=rj.note)

with tab2:
    view = st.radio("Indicateur", ["Utilité perçue", "Effet sur la satisfaction"], horizontal=True)
    if view == "Utilité perçue":
        r = E.usefulness(fr)
        if ui.enough(r.base):
            ui.hbar(r.table, xmax=100)
            ui.population_caption({"France 2026 (plus petite base par tâche)": r.base}, ctx["filters"],
                                  who=USERS, note="« Not applicable » retiré du dénominateur.")
    else:
        r = E.satisfaction(fr)
        if ui.enough(r.base):
            ui.hbar(r.table, color="effect", xmax=100,
                    color_map={"Satisfaction en hausse": "#1f5fa8", "Satisfaction en baisse": "#d9822b"})
            ui.population_caption({"France 2026 (plus petite base par tâche)": r.base}, ctx["filters"],
                                  who=USERS)

with tab3:
    top = st.slider("Nombre de tâches", 5, 15, 10)
    r = E.workflow(fr, top)
    if ui.enough(r.base):
        long = r.table.melt(id_vars="answer", var_name="status", value_name="pct")
        ui.hbar(long, color="status", color_map={"Utilise déjà": "#1f5fa8",
                                                  "Prévoit d'utiliser davantage": "#9bb8db"})
        ui.population_caption({f"France 2026 · {k}": v for k, v in r.bases.items()}, ctx["filters"],
                              who=USERS, note="Plusieurs réponses possibles.")

with tab4:
    r, table, bases = fr_world(E.avoid_reasons)
    if ui.enough(r.base):
        ui.hbar(table, color="scope")
        ui.population_caption(bases, ctx["filters"])
