"""Point d'entrée : navigation (titres traduits) et tableau de bord principal pour le sponsor.

Lancement : streamlit run app/Accueil.py
"""
import pandas as pd
import streamlit as st

import ui
from soai import headline as H  # noqa: E402  (ui ajoute src/ au chemin d'import)

_ = ui.t


def home():
    st.set_page_config(page_title=_("IA & développeurs en France"), layout="wide")
    ctx = ui.sidebar()
    fr, world = ctx["fr26"], ctx["w26"]

    st.title(_("Assistants de code : adoptés, mais sous contrôle"))
    st.caption(_("Tableau de bord pour une ESN qui équipe ses développeurs d'assistants de code IA · "
                 "Stack Overflow Developer Survey 2026"))
    st.info(f"**Message.** {_(H.MESSAGE)}")

    # ---- Chiffres clés ------------------------------------------------------
    k_fr, k_w = H.kpis(fr), H.kpis(world)
    cards = [("uses_ai", _("Utilisent l'IA au travail"), _("utilisent au moins un outil d'IA au travail")),
             ("daily_coding", _("Assistant de code quotidien"),
              _("des utilisateurs d'assistants de code s'en servent chaque jour")),
             ("trust_important", _("Confiance totale"),
              _("des utilisateurs d'IA lui confient aussi des décisions importantes")),
             ("plausible_wrong", _("Code plausible mais faux"),
              _("ont perdu du temps à cause de code plausible mais faux"))]
    cols = st.columns(4)
    for col, (key, short, text) in zip(cols, cards):
        r, rw = k_fr[key], k_w[key]
        with col:
            if r.too_small:
                st.metric(short, _("n trop petit"))
            else:
                delta = (_("{delta:+.1f} pt vs tous pays").format(delta=r.table.pct[0] - rw.table.pct[0])
                         if ctx["show_world"] else None)
                st.metric(short, ui.pct(r.table.pct[0]), delta=delta, delta_color="off")
            st.caption(_("…{text}. France 2026 · n = {n} répondants à la question.")
                       .format(text=text, n=r.base))

    st.divider()

    # ---- Figure 1 : profil de confiance ------------------------------------
    left, right = st.columns([3, 2])
    with left:
        st.subheader(_("Une confiance presque toujours conditionnelle"))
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
                                  who=ui.population() + _(", utilisant des outils d'IA"))

    with right:
        st.subheader(_("Ce que cela implique pour le sponsor"))
        pol = k_fr["optional_policy"]
        st.markdown(_("""
1. **L'usage est déjà là.** L'enjeu n'est plus l'adoption mais l'encadrement :
   dans {pct} des cas (n = {n}), l'usage de l'IA est encore
   laissé à l'initiative de chacun.
2. **La vérification est le vrai coût caché.** Le premier motif de perte de temps
   est le code *plausible mais faux* ; former à la relecture et aux tests du code
   généré est prioritaire.
3. **Équiper avec un cadre.** Outils approuvés, consignes d'usage et indicateurs
   de qualité plutôt qu'un simple déploiement de licences.

Les cinq pages de gauche permettent d'explorer chaque point en détail.
""").format(pct=ui.pct(pol.table.pct[0]), n=pol.base))

    # ---- Figure 2 : adoption 2025 -> 2026 (option) --------------------------
    if ctx["compare_2025"]:
        st.divider()
        st.subheader(_("Évolution de l'usage de l'IA entre 2025 et 2026"))
        res = H.adoption_years({2025: ctx["fr25"], 2026: fr})
        if ui.enough(res.base):
            ui.hbar(res.table.assign(answer="Utilise des outils d'IA"), color="year", xmax=100)
            ui.population_caption({f"France {y}": n for y, n in res.bases.items()}, ctx["filters"],
                                  note=_("Variable harmonisée : formulation différente selon l'année, "
                                         "voir docs/HARMONISATION.md."))

    st.divider()
    st.caption(_(ui.SURVEY_CAVEAT))


# Navigation déclarée ici (et non déduite du dossier pages/) pour que les titres suivent la langue
st.navigation([
    st.Page(home, title=_("Accueil"), default=True),
    st.Page("pages/1_Adoption.py", title=_("Adoption")),
    st.Page("pages/2_Outils.py", title=_("Outils")),
    st.Page("pages/3_Confiance.py", title=_("Confiance")),
    st.Page("pages/4_Organisation.py", title=_("Organisation")),
    st.Page("pages/5_Experience.py", title=_("Expérience")),
]).run()
