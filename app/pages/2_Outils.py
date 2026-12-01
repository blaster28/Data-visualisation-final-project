"""Axe 2 - Outils et fournisseurs."""
import streamlit as st

import ui
from soai.axes import tools as T  # noqa: E402

_ = ui.t
st.set_page_config(page_title=_("Axe 2 · Outils"), layout="wide")

ctx = ui.sidebar()
fr, world = ctx["fr26"], ctx["w26"]
ui.page_header("Axe 2 · Outils",
               "Quels assistants et quels fournisseurs de modèles sont utilisés, souhaités, conservés ?",
               owner="Johan Lin")

# Les options restent en français (clés de l'analyse) ; format_func traduit l'affichage
family_label = st.radio(_("Famille d'outils"),
                        ["Assistants / agents de code", "Fournisseurs de modèles (LLM)"],
                        format_func=_, horizontal=True)
family = "agents" if family_label.startswith("Assistants") else "vendors"
top = st.slider(_("Nombre d'outils affichés"), 5, 15, 10)

tab1, tab2, tab3 = st.tabs([_("Utilisé vs souhaité"), _("Fidélité"), _("Zoom sur un outil")])

with tab1:
    res = T.used_vs_wanted(fr, family, top)
    if ui.enough(res.base):
        ui.hbar(res.table, color="status",
                color_map={k: c for k, c in zip(res.bases, ["#1f5fa8", "#9bb8db"])})
        ui.population_caption({f"France 2026 · {k}": v for k, v in res.bases.items()},
                              ctx["filters"], who=ui.population() + _(", utilisant des outils d'IA"),
                              note=res.note)
    if family == "vendors" and ctx["compare_2025"]:
        st.subheader(_("Fournisseurs utilisés : 2025 vs 2026"))
        ry = T.vendor_years({2025: ctx["fr25"], 2026: fr})
        ui.hbar(ry.table, color="year")
        ui.population_caption({f"France {y}": n for y, n in ry.bases.items()}, ctx["filters"],
                              note=ry.note)

with tab2:
    res = T.retention(fr, family)
    if res.table.empty:
        st.warning(_("Aucun outil n'atteint le seuil de répondants."))
    else:
        st.markdown(_("Parmi les répondants qui ont utilisé l'outil, part qui souhaite **continuer** "
                      "à l'utiliser. Indicateur utile pour choisir l'outil à déployer."))
        ui.hbar(res.table.head(top), xmax=100)
        ui.population_caption({"France 2026": res.base}, ctx["filters"],
                              who=ui.population() + _(", utilisateurs de chaque outil"), note=res.note)

with tab3:
    col = "AICodeAgentHaveWorkedWith" if family == "agents" else "LLMHaveWorkedWith"
    options = T.used_vs_wanted(fr, family, 30).table["answer"].unique().tolist()
    default = "Mistral AI" if "Mistral AI" in options else options[0]
    tool = st.selectbox(_("Outil"), options, index=options.index(default))
    r_fr, r_w = T.tool_share(fr, col, tool), T.tool_share(world, col, tool)
    c1, c2 = st.columns(2)
    c1.metric(f"{tool} · France", ui.pct(r_fr.table.pct[0]))
    c1.caption(_("n = {n} répondants à la question").format(n=r_fr.base))
    c2.metric(f"{tool} · {_('tous pays')}", ui.pct(r_w.table.pct[0]))
    c2.caption(_("n = {n} répondants à la question").format(n=r_w.base))
    ui.population_caption({"France 2026": r_fr.base, "Tous pays 2026": r_w.base}, ctx["filters"],
                          who=_("répondants volontaires en emploi ou indépendants, utilisant des outils d'IA"))
