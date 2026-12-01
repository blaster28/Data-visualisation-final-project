"""Axe 4 - Organisation et gouvernance."""
import pandas as pd
import streamlit as st

import ui
from soai import population as P  # noqa: E402
from soai.axes import organisation as O  # noqa: E402

_ = ui.t
st.set_page_config(page_title=_("Axe 4 · Organisation"), layout="wide")

ctx = ui.sidebar()
fr, world = ctx["fr26"], ctx["w26"]
ui.page_header("Axe 4 · Organisation",
               "Comment les entreprises encadrent-elles l'IA : règles, choix des outils, pilotage des coûts ?",
               owner="Alexis Hubert")


def fr_world(func):
    r = func(fr)
    table, bases = r.table.assign(scope="France"), {"France 2026": r.base}
    if ctx["show_world"]:
        rw = func(world)
        table = pd.concat([table, rw.table.assign(scope="Monde")])
        bases["Tous pays 2026"] = rw.base
    return r, table, bases


tab1, tab2, tab3, tab4 = st.tabs([_("Règles d'usage"), _("Choix des outils"),
                                  _("Critères d'adoption"), _("Pilotage")])

with tab1:
    r, table, bases = fr_world(O.policy)
    if ui.enough(r.base):
        ui.hbar(table, y="label", color="scope")
        ui.population_caption(bases, ctx["filters"])
    st.subheader(_("Selon la taille de l'entreprise"))
    # Les options restent en français (clés de l'analyse) ; format_func traduit l'affichage
    answer = st.selectbox(_("Situation affichée"), list(O.POLICY_FR.values()), index=1, format_func=_)
    rb = O.policy_by(fr, "org_band", P.ORG_ORDER)
    sub = rb.table[rb.table["label"] == answer]
    if sub.empty:
        st.warning(_("Aucun groupe n'atteint le seuil de répondants."))
    else:
        ui.hbar(sub, y="group", sort=False)
        ui.population_caption({"France 2026": rb.base}, ctx["filters"], note=rb.note)

with tab2:
    r, table, bases = fr_world(O.strategy)
    if ui.enough(r.base):
        ui.hbar(table, y="label", color="scope")
        ui.population_caption(bases, ctx["filters"])

with tab3:
    r, table, bases = fr_world(O.adoption_criteria)
    if ui.enough(r.base):
        ui.hbar(table, color="scope")
        ui.population_caption(bases, ctx["filters"],
                              note=ui.note(r.note) + " "
                                   + _("Réponses « Not sure » retirées du décompte des critères."))

with tab4:
    r, table, bases = fr_world(O.governance_actions)
    if ui.enough(r.base):
        ui.hbar(table, color="scope")
        ui.population_caption(bases, ctx["filters"], note=r.note)
