"""Axe 1 - Adoption."""
import pandas as pd
import streamlit as st

import ui
from soai.axes import adoption as A  # noqa: E402

_ = ui.t
st.set_page_config(page_title=_("Axe 1 · Adoption"), layout="wide")

ctx = ui.sidebar()
ui.page_header("Axe 1 · Adoption",
               "Qui utilise l'IA au travail, quels outils, avec quelle intensité ?",
               owner="Illan Seghir")

# Filtre propre à l'axe, appliqué à toutes ses vues (2026, tous pays et 2025).
# Les options restent en français (clés de l'analyse) ; format_func traduit l'affichage.
settings = st.columns([1, 2])[0].multiselect(_("Mode de travail (filtre de cet axe)"),
                                             list(A.WORK_FR.values()), format_func=_,
                                             placeholder=_("Tous"))
fr, world, fr25 = (A.by_work_setting(ctx[k], settings) for k in ("fr26", "w26", "fr25"))
filters = {**ctx["filters"], "mode de travail": settings}


def fr_world(func, *args):
    r = func(fr, *args)
    table, bases = r.table.assign(scope="France"), {"France 2026": r.base}
    if ctx["show_world"]:
        rw = func(world, *args)
        table = pd.concat([table, rw.table.assign(scope="Monde")])
        bases["Tous pays 2026"] = rw.base
    return r, table, bases


tab1, tab2, tab3 = st.tabs([_("Qui l'utilise"), _("Quels outils"), _("Quelle intensité")])

with tab1:
    c1, c2 = st.columns(2)
    indicator = c1.selectbox(_("Indicateur"), list(A.INDICATORS), format_func=_)
    segment = c2.selectbox(_("Découper par"), list(A.SEGMENTS), format_func=_)
    r, table, bases = fr_world(A.usage_by, segment, indicator)
    if ui.enough(r.base):
        if r.table.empty:
            st.warning(ui.note(r.note) + " " + _("Élargissez les filtres."))
        else:
            ui.hbar(table, color="scope", xmax=100)
            ui.population_caption(bases, filters, note=r.note)
    if ctx["compare_2025"]:
        st.subheader("2025 vs 2026")
        if indicator != A.COMPARABLE:
            st.info(_("Comparaison disponible pour « {indicator} » seulement : l'usage des assistants "
                      "de code et sa fréquence ne sont pas interrogés de la même façon en 2025.")
                    .format(indicator=_(A.COMPARABLE)))
        else:
            ry = A.usage_by_years({2025: fr25, 2026: fr}, segment)
            if ui.enough(ry.base) and not ry.table.empty:
                ui.hbar(ry.table, color="year", xmax=100)
                ui.population_caption({f"France {y}": n for y, n in ry.bases.items()}, filters,
                                      note=_("Variable harmonisée : 2025 porte sur le processus de "
                                             "développement, 2026 sur le travail (voir docs/HARMONISATION.md). "
                                             "Âge et mode de travail : libellés identiques les deux années."))

with tab2:
    r, table, bases = fr_world(A.tool_types)
    if ui.enough(r.base):
        ui.hbar(table, color="scope", xmax=100)
        ui.population_caption(bases, filters, note=_("Plusieurs réponses possibles : total > 100 %."))

with tab3:
    st.subheader(_("Fréquence d'usage, par type d'outil"))
    r = A.frequency(fr)
    if r.table.empty:
        st.warning(ui.note(r.note) + " " + _("Élargissez les filtres."))
    else:
        ui.hbar(r.table, color="freq", xmax=100, color_map=A.FREQ_COLORS)
        ui.population_caption({f"France 2026 · {k}": v for k, v in r.bases.items()}, filters,
                              who=ui.population() + _(", utilisateurs de chaque type d'outil"),
                              note=r.note)

    st.subheader(_("Part de la journée passée avec l'IA"))
    r, table, bases = fr_world(A.daily_share)
    if ui.enough(r.base):
        ui.hbar(table, color="scope", xmax=100)
        ui.population_caption(bases, filters,
                              who=ui.population() + _(", utilisant l'IA tous les jours"))
