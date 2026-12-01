"""Tableau de bord principal : le message pour le sponsor.

Lancement : streamlit run app/Accueil.py
"""
import pandas as pd
import streamlit as st

st.set_page_config(page_title="IA & développeurs en France", layout="wide")

import ui  # noqa: E402  (après set_page_config)
from soai import headline as H  # noqa: E402

ctx = ui.sidebar()
fr, world = ctx["fr26"], ctx["w26"]

st.title("Assistants de code : adoptés, mais sous contrôle")
st.caption("Tableau de bord pour une ESN qui équipe ses développeurs d'assistants de code IA · "
           "Stack Overflow Developer Survey 2026")
st.info(f"**Message.** {H.MESSAGE}")

# ---- Chiffres clés ----------------------------------------------------------
k_fr, k_w = H.kpis(fr), H.kpis(world)
cards = [("uses_ai", "Utilisent l'IA au travail", "utilisent au moins un outil d'IA au travail"),
         ("daily_coding", "Assistant de code quotidien",
          "des utilisateurs d'assistants de code s'en servent chaque jour"),
         ("trust_important", "Confiance totale",
          "des utilisateurs d'IA lui confient aussi des décisions importantes"),
         ("plausible_wrong", "Code plausible mais faux",
          "ont perdu du temps à cause de code plausible mais faux")]
cols = st.columns(4)
for col, (key, short, text) in zip(cols, cards):
    r, rw = k_fr[key], k_w[key]
    with col:
        if r.too_small:
            st.metric(short, "n trop petit")
        else:
            delta = (f"{r.table.pct[0] - rw.table.pct[0]:+.1f} pt vs tous pays"
                     if ctx["show_world"] else None)
            st.metric(short, f"{r.table.pct[0]:.0f} %", delta=delta, delta_color="off")
        st.caption(f"…{text}. France 2026 · n = {r.base} répondants à la question.")

st.divider()

# ---- Figure 1 : profil de confiance ----------------------------------------
left, right = st.columns([3, 2])
with left:
    st.subheader("Une confiance presque toujours conditionnelle")
    t_fr = H.trust_profile(fr)
    if ui.enough(t_fr.base):
        bases = {"France 2026": t_fr.base}
        table = t_fr.table.assign(scope="France")
        if ctx["show_world"]:
            t_w = H.trust_profile(world)
            table = pd.concat([table, t_w.table.assign(scope="Monde")])
            bases["Tous pays 2026"] = t_w.base
        ui.hbar(table, y="label", color="scope", xmax=70)
        ui.population_caption(bases, ctx["filters"],
                              who=f"{ui.POPULATION_LABEL}, utilisant des outils d'IA")

with right:
    st.subheader("Ce que cela implique pour le sponsor")
    pol = k_fr["optional_policy"]
    st.markdown(
        f"""
1. **L'usage est déjà là.** L'enjeu n'est plus l'adoption mais l'encadrement :
   dans {pol.table.pct[0]:.0f} % des cas (n = {pol.base}), l'usage de l'IA est encore
   laissé à l'initiative de chacun.
2. **La vérification est le vrai coût caché.** Le premier motif de perte de temps
   est le code *plausible mais faux* ; former à la relecture et aux tests du code
   généré est prioritaire.
3. **Équiper avec un cadre.** Outils approuvés, consignes d'usage et indicateurs
   de qualité plutôt qu'un simple déploiement de licences.

Les cinq pages de gauche permettent d'explorer chaque point en détail.
"""
    )

# ---- Figure 2 : adoption 2025 -> 2026 (option) ------------------------------
if ctx["compare_2025"]:
    st.divider()
    st.subheader("Évolution de l'usage de l'IA entre 2025 et 2026")
    res = H.adoption_years({2025: ctx["fr25"], 2026: fr})
    if ui.enough(res.base):
        ui.hbar(res.table.assign(answer="Utilise des outils d'IA"), color="year", xmax=100)
        ui.population_caption({f"France {y}": n for y, n in res.bases.items()}, ctx["filters"],
                              note="Variable harmonisée : formulation différente selon l'année, "
                                   "voir docs/HARMONISATION.md.")

st.divider()
st.caption(ui.SURVEY_CAVEAT)
