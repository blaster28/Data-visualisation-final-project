"""Axe 3 - Confiance et qualité."""
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Axe 3 · Confiance", layout="wide")
import ui  # noqa: E402
from soai import population as P  # noqa: E402
from soai.axes import trust as T  # noqa: E402

ctx = ui.sidebar()
fr, world = ctx["fr26"], ctx["w26"]
ui.page_header("Axe 3 · Confiance et qualité",
               "Jusqu'où les développeurs font-ils confiance à l'IA, et que leur coûtent ses erreurs ?",
               owner="Maxime Curie")
USERS = f"{ui.POPULATION_LABEL}, utilisant des outils d'IA"


def fr_world(func, label="answer"):
    r = func(fr)
    table, bases = r.table.assign(scope="France"), {"France 2026": r.base}
    if ctx["show_world"]:
        rw = func(world)
        table = pd.concat([table, rw.table.assign(scope="Monde")])
        bases["Tous pays 2026"] = rw.base
    return r, table, bases


tab1, tab2, tab3, tab4 = st.tabs(["Niveau de confiance", "Tâches complexes",
                                  "Erreurs coûteuses", "Vérification"])

with tab1:
    r, table, bases = fr_world(T.trust_profile)
    if ui.enough(r.base):
        ui.hbar(table, y="label", color="scope")
        ui.population_caption(bases, ctx["filters"], who=USERS)
    st.subheader("Selon le profil")
    groups = {"Expérience": ("exp_band", P.EXP_LABELS), "Rôle": ("role_group", P.ROLE_ORDER),
              "Taille d'entreprise": ("org_band", P.ORG_ORDER)}
    g = st.selectbox("Comparer selon", list(groups))
    answer = st.selectbox("Niveau de confiance affiché", list(T.TRUST_FR.values()), index=2)
    rb = T.trust_by(fr, *groups[g])
    sub = rb.table[rb.table["label"] == answer]
    if sub.empty:
        st.warning("Aucun groupe n'atteint le seuil de répondants.")
    else:
        ui.hbar(sub, y="group", sort=False)
        ui.population_caption({"France 2026": rb.base}, ctx["filters"], who=USERS, note=rb.note)

with tab2:
    r, table, bases = fr_world(T.complex_tasks)
    if ui.enough(r.base):
        ui.hbar(table, y="label", color="scope")
        ui.population_caption(bases, ctx["filters"], who=USERS)
    if ctx["compare_2025"]:
        st.subheader("2025 vs 2026")
        ry = T.complex_years({2025: ctx["fr25"], 2026: fr})
        ui.hbar(ry.table, y="label", color="year")
        ui.population_caption({f"France {y}": n for y, n in ry.bases.items()}, ctx["filters"],
                              who=USERS, note="Mêmes modalités les deux années ; base limitée aux "
                                              "utilisateurs d'IA (voir docs/HARMONISATION.md).")

with tab3:
    r, table, bases = fr_world(T.disruptions)
    if ui.enough(r.base):
        ui.hbar(table, color="scope")
        ui.population_caption(bases, ctx["filters"], note=r.note)

with tab4:
    r, table, bases = fr_world(T.verification)
    if ui.enough(r.base):
        ui.hbar(table, color="scope")
        ui.population_caption(bases, ctx["filters"], note=r.note)
