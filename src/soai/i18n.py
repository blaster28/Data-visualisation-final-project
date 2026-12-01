"""Traduction français -> anglais de l'interface (sans Streamlit).

Le français reste la langue source : les modules d'analyse produisent des libellés
français, et l'interface les traduit au moment de l'affichage avec `translate`.
Un texte absent du dictionnaire est affiché tel quel (c'est le cas des réponses
brutes du questionnaire, déjà en anglais).
"""
from __future__ import annotations

import re

LANGS = {"fr": "Français", "en": "English"}
DEFAULT_LANG = "fr"

EN = {
    # ---- Navigation et titres de page ------------------------------------
    "Accueil": "Home",
    "Adoption": "Adoption",
    "Outils": "Tools",
    "Confiance": "Trust",
    "Organisation": "Organisation",
    "Expérience": "Experience",
    "IA & développeurs en France": "AI & developers in France",
    "Axe 1 · Adoption": "Axis 1 · Adoption",
    "Axe 2 · Outils": "Axis 2 · Tools",
    "Axe 3 · Confiance": "Axis 3 · Trust",
    "Axe 3 · Confiance et qualité": "Axis 3 · Trust and quality",
    "Axe 4 · Organisation": "Axis 4 · Organisation",
    "Axe 5 · Expérience": "Axis 5 · Experience",
    "Axe 5 · Expérience développeur": "Axis 5 · Developer experience",

    # ---- Barre latérale et éléments communs (app/ui.py) ------------------
    "Population étudiée": "Population studied",
    "Base : {population}.": "Base: {population}.",
    "Tous": "All",
    "Points de comparaison": "Comparison points",
    "Comparer avec 2025 (si harmonisé)": "Compare with 2025 (where harmonised)",
    "Afficher la référence « tous pays »": "Show the “all countries” reference",
    "Répondants dans la population filtrée (2026)": "Respondents in the filtered population (2026)",
    "répondants volontaires résidant en France, en emploi ou indépendants":
        "volunteer respondents living in France, employed or self-employed",
    "Les répondants sont des volontaires ayant répondu à une enquête en ligne. Les pourcentages "
    "décrivent ces répondants, jamais l'ensemble des développeurs en France.":
        "Respondents are volunteers who answered an online survey. Percentages describe these "
        "respondents, never all developers in France.",
    " ; filtres : ": "; filters: ",
    "**Population** — {who}. **Répondants à cette question** — {ns}.":
        "**Population** — {who}. **Respondents to this question** — {ns}.",
    "Pas assez de répondants {label}(n = {n} < {min_n}) pour afficher des pourcentages fiables. "
    "Élargissez les filtres.":
        "Not enough respondents {label}(n = {n} < {min_n}) to show reliable percentages. "
        "Widen the filters.",
    "% des répondants à la question": "% of respondents to the question",
    "**Question de l'axe :** {question}": "**Axis question:** {question}",
    "Responsable de l'axe : {owner}": "Axis owner: {owner}",
    "Élargissez les filtres.": "Widen the filters.",
    "Aucun groupe n'atteint le seuil de répondants.": "No group reaches the respondent threshold.",
    "n = {n} répondants à la question": "n = {n} respondents to the question",
    ", utilisant des outils d'IA": ", using AI tools",
    "tous pays": "all countries",
    # noms des filtres dans la légende de population
    "rôle": "role",
    "expérience": "experience",
    "taille d'entreprise": "company size",
    "position": "position",
    "usage de l'IA": "AI use",
    "mode de travail": "work setting",
    # périmètres et bases
    "Monde": "World",
    "Tous pays 2026": "All countries 2026",
    "France 2026 (plus petite base par tâche)": "France 2026 (smallest base across tasks)",

    # ---- Accueil ---------------------------------------------------------
    "Assistants de code : adoptés, mais sous contrôle": "Coding assistants: adopted, but kept under control",
    "Tableau de bord pour une ESN qui équipe ses développeurs d'assistants de code IA · "
    "Stack Overflow Developer Survey 2026":
        "Dashboard for an IT services company (ESN) equipping its developers with AI coding "
        "assistants · Stack Overflow Developer Survey 2026",
    "Les développeurs répondants en France ont adopté l'assistant de code au quotidien, "
    "mais ils ne lui font confiance que sous contrôle : équiper les équipes ne suffit pas, "
    "il faut organiser la vérification.":
        "Developers who responded in France have adopted coding assistants for daily use, "
        "but only trust them under control: equipping teams is not enough, "
        "verification has to be organised.",
    "Utilisent l'IA au travail": "Use AI at work",
    "utilisent au moins un outil d'IA au travail": "use at least one AI tool at work",
    "Assistant de code quotidien": "Daily coding assistant",
    "des utilisateurs d'assistants de code s'en servent chaque jour":
        "of coding-assistant users use one every day",
    "Confiance totale": "Full trust",
    "des utilisateurs d'IA lui confient aussi des décisions importantes":
        "of AI users also trust it with important decisions",
    "Code plausible mais faux": "Plausible but wrong code",
    "ont perdu du temps à cause de code plausible mais faux":
        "have lost time because of plausible but wrong code",
    "n trop petit": "n too small",
    "{delta:+.1f} pt vs tous pays": "{delta:+.1f} pts vs all countries",
    "…{text}. France 2026 · n = {n} répondants à la question.":
        "…{text}. France 2026 · n = {n} respondents to the question.",
    "Une confiance presque toujours conditionnelle": "Trust that is almost always conditional",
    "Ce que cela implique pour le sponsor": "What this means for the sponsor",
    """
1. **L'usage est déjà là.** L'enjeu n'est plus l'adoption mais l'encadrement :
   dans {pct} des cas (n = {n}), l'usage de l'IA est encore
   laissé à l'initiative de chacun.
2. **La vérification est le vrai coût caché.** Le premier motif de perte de temps
   est le code *plausible mais faux* ; former à la relecture et aux tests du code
   généré est prioritaire.
3. **Équiper avec un cadre.** Outils approuvés, consignes d'usage et indicateurs
   de qualité plutôt qu'un simple déploiement de licences.

Les cinq pages de gauche permettent d'explorer chaque point en détail.
""": """
1. **Usage is already there.** The issue is no longer adoption but governance:
   in {pct} of cases (n = {n}), AI use is still
   left up to each individual.
2. **Verification is the real hidden cost.** The leading cause of lost time
   is *plausible but wrong* code; training people to review and test generated
   code is the priority.
3. **Equip teams with a framework.** Approved tools, usage guidelines and quality
   indicators rather than simply rolling out licences.

The five pages on the left let you explore each point in detail.
""",
    "Évolution de l'usage de l'IA entre 2025 et 2026": "Change in AI use between 2025 and 2026",
    "Utilise des outils d'IA": "Uses AI tools",
    "Variable harmonisée : formulation différente selon l'année, voir docs/HARMONISATION.md.":
        "Harmonised variable: the wording differs between years, see docs/HARMONISATION.md.",

    # ---- Axe 1 · Adoption ------------------------------------------------
    "Qui utilise l'IA au travail, quels outils, avec quelle intensité ?":
        "Who uses AI at work, which tools, how intensively?",
    "Mode de travail (filtre de cet axe)": "Work setting (filter for this axis)",
    "Qui l'utilise": "Who uses it",
    "Quels outils": "Which tools",
    "Quelle intensité": "How intensively",
    "Indicateur": "Indicator",
    "Découper par": "Break down by",
    "Comparaison disponible pour « {indicator} » seulement : l'usage des assistants "
    "de code et sa fréquence ne sont pas interrogés de la même façon en 2025.":
        "Comparison available for “{indicator}” only: coding-assistant use and its "
        "frequency were not asked in the same way in 2025.",
    "Variable harmonisée : 2025 porte sur le processus de développement, 2026 sur le travail "
    "(voir docs/HARMONISATION.md). Âge et mode de travail : libellés identiques les deux années.":
        "Harmonised variable: 2025 is about the development process, 2026 about work "
        "(see docs/HARMONISATION.md). Age and work setting: identical labels in both years.",
    "Plusieurs réponses possibles : total > 100 %.": "Multiple answers allowed: total > 100%.",
    "Fréquence d'usage, par type d'outil": "Frequency of use, by tool type",
    ", utilisateurs de chaque type d'outil": ", users of each tool type",
    "Part de la journée passée avec l'IA": "Share of the day spent with AI",
    ", utilisant l'IA tous les jours": ", using AI every day",
    # segments
    "Rôle": "Role",
    "Expérience professionnelle": "Work experience",
    "Taille de l'entreprise": "Company size",
    "Position": "Position",
    "Âge": "Age",
    "Mode de travail": "Work setting",
    # indicateurs
    "Utilise l'IA au travail": "Uses AI at work",
    "Utilise un assistant de code": "Uses a coding assistant",
    "Assistant de code tous les jours": "Coding assistant every day",
    # mode de travail
    "Télétravail complet": "Fully remote",
    "Hybride, surtout à distance": "Hybrid, mostly remote",
    "Hybride, surtout sur site": "Hybrid, mostly on-site",
    "Sur site": "On-site",
    "Au choix": "Flexible (your choice)",
    # âge
    "18-24 ans": "18-24",
    "25-34 ans": "25-34",
    "35-44 ans": "35-44",
    "45-54 ans": "45-54",
    "55-64 ans": "55-64",
    "65 ans et plus": "65 or older",
    # types d'outils
    "Assistants / agents de code": "Coding assistants / agents",
    "Chat IA généraliste": "General-purpose AI chat",
    "Agents IA / workflows automatisés": "AI agents / automated workflows",
    "Outils IA internes à l'entreprise": "Internal company AI tools",
    "N'utilise pas d'outil d'IA": "Does not use AI tools",
    # fréquences
    "Tous les jours": "Daily",
    "Chaque semaine": "Weekly",
    "Mensuel ou moins": "Monthly or less",
    "4 h ou plus par jour": "4+ hours a day",
    "2 à 4 h par jour": "2 to 4 hours a day",
    "1 à 2 h par jour": "1 to 2 hours a day",
    "Moins d'1 h, chaque jour": "Less than 1 hour, every day",
    "Moins d'1 h, pas tous les jours": "Less than 1 hour, not every day",

    # ---- Population (filtres communs) ------------------------------------
    "Dév. full-stack": "Full-stack dev",
    "Dév. back-end": "Back-end dev",
    "Dév. front / mobile": "Front-end / mobile dev",
    "Dév. applicatif / embarqué": "Application / embedded dev",
    "Architecture / DevOps / Cloud": "Architecture / DevOps / Cloud",
    "Data / IA": "Data / AI",
    "Management": "Management",
    "Autres rôles": "Other roles",
    "0-2 ans": "0-2 years",
    "3-5 ans": "3-5 years",
    "6-10 ans": "6-10 years",
    "11-20 ans": "11-20 years",
    "Plus de 20 ans": "More than 20 years",
    "Indépendant": "Self-employed",
    "Moins de 100": "Fewer than 100",
    "100 à 999": "100 to 999",
    "1 000 à 9 999": "1,000 to 9,999",
    "10 000 et plus": "10,000 or more",
    "Contributeur individuel": "Individual contributor",
    "Manager": "Manager",
    "Favorable": "Favourable",
    "Neutre": "Neutral",
    "Défavorable": "Unfavourable",

    # ---- Axe 2 · Outils --------------------------------------------------
    "Quels assistants et quels fournisseurs de modèles sont utilisés, souhaités, conservés ?":
        "Which coding assistants and model vendors are used, wanted, kept?",
    "Famille d'outils": "Tool family",
    "Fournisseurs de modèles (LLM)": "Model vendors (LLM)",
    "Nombre d'outils affichés": "Number of tools shown",
    "Utilisé vs souhaité": "Used vs wanted",
    "Fidélité": "Retention",
    "Zoom sur un outil": "Focus on one tool",
    "Fournisseurs utilisés : 2025 vs 2026": "Vendors used: 2025 vs 2026",
    "Aucun outil n'atteint le seuil de répondants.": "No tool reaches the respondent threshold.",
    "Parmi les répondants qui ont utilisé l'outil, part qui souhaite **continuer** "
    "à l'utiliser. Indicateur utile pour choisir l'outil à déployer.":
        "Among respondents who have used the tool, the share who want to **keep** "
        "using it. A useful indicator for choosing which tool to roll out.",
    ", utilisateurs de chaque outil": ", users of each tool",
    "Outil": "Tool",
    "répondants volontaires en emploi ou indépendants, utilisant des outils d'IA":
        "volunteer respondents, employed or self-employed, using AI tools",
    "Utilisé (12 derniers mois)": "Used (past 12 months)",
    "Souhaité (6 prochains mois)": "Wanted (next 6 months)",
    "Souhaité (année suivante)": "Wanted (next year)",
    "2025 : modèles regroupés par fournisseur (voir docs/HARMONISATION.md).":
        "2025: models grouped by vendor (see docs/HARMONISATION.md).",

    # ---- Axe 3 · Confiance -----------------------------------------------
    "Jusqu'où les développeurs font-ils confiance à l'IA, et que leur coûtent ses erreurs ?":
        "How far do developers trust AI, and what do its errors cost them?",
    "Niveau de confiance": "Trust level",
    "Tâches complexes": "Complex tasks",
    "Erreurs coûteuses": "Costly errors",
    "Vérification": "Verification",
    "Selon le profil": "By profile",
    "Expérience": "Experience",
    "Taille d'entreprise": "Company size",
    "Comparer selon": "Compare by",
    "Niveau de confiance affiché": "Trust level shown",
    "Mêmes modalités les deux années ; base limitée aux utilisateurs d'IA "
    "(voir docs/HARMONISATION.md).":
        "Same answer options in both years; base limited to AI users "
        "(see docs/HARMONISATION.md).",
    # niveaux de confiance
    "Y compris pour des décisions importantes": "Including important decisions",
    "Beaucoup de tâches, pas les décisions importantes": "Many tasks, but not important decisions",
    "Seulement si je peux vérifier facilement": "Only when I can easily verify",
    "Seulement pour les tâches à faible risque": "Only for low-risk tasks",
    "Pas pour la plupart des tâches": "Not for most tasks",
    "Ne sait pas": "Not sure",
    # tâches complexes
    "Très bien": "Very well",
    "Bien, sans plus": "Good, but not great",
    "Ni bien ni mal": "Neither good nor bad",
    "Mal": "Badly",
    "Très mal": "Very poorly",
    "Pas utilisé / ne sait pas": "Not used / don't know",

    # ---- Axe 4 · Organisation --------------------------------------------
    "Comment les entreprises encadrent-elles l'IA : règles, choix des outils, pilotage des coûts ?":
        "How do companies frame AI: rules, tool choices, cost management?",
    "Règles d'usage": "Usage rules",
    "Choix des outils": "Tool selection",
    "Critères d'adoption": "Adoption criteria",
    "Pilotage": "Steering",
    "Selon la taille de l'entreprise": "By company size",
    "Situation affichée": "Situation shown",
    "Réponses « Not sure » retirées du décompte des critères.":
        "“Not sure” answers removed from the criteria count.",
    # règles d'usage
    "Pas d'IA dans l'organisation": "No AI in the organisation",
    "Laissé au choix de chacun": "Left up to individuals",
    "Encouragé par certaines équipes": "Encouraged by some teams",
    "Outils approuvés + consignes": "Approved tools + guidance",
    "Attendu pour certains travaux": "Expected for certain work",
    "Mesuré dans la performance": "Measured as part of performance",
    # choix des outils
    "Pas d'usage significatif": "No meaningful use",
    "Phase de test de plusieurs outils": "Trialling several tools",
    "Chaque équipe choisit": "Each team chooses",
    "Un outil approuvé principal": "One main approved tool",
    "Quelques outils approuvés": "A few approved tools",
    "Outils internes": "Internal tools",

    # ---- Axe 5 · Expérience ----------------------------------------------
    "Comment les développeurs vivent-ils l'IA : utilité par tâche, satisfaction, réticences ?":
        "How do developers experience AI: usefulness by task, satisfaction, reluctance?",
    "Attitude": "Attitude",
    "Utilité et satisfaction par tâche": "Usefulness and satisfaction by task",
    "Tâches confiées à l'IA": "Tasks handed to AI",
    "Réticences": "Reluctance",
    "« Not sure » exclu.": "“Not sure” excluded.",
    "Libellés regroupés en 3 niveaux (voir docs/HARMONISATION.md).":
        "Labels grouped into 3 levels (see docs/HARMONISATION.md).",
    "Satisfaction au travail selon l'usage": "Job satisfaction by AI use",
    "Usage": "Use",
    "Répondants": "Respondents",
    "Médiane (0-10)": "Median (0-10)",
    "Moyenne": "Mean",
    "Utilité perçue": "Perceived usefulness",
    "Effet sur la satisfaction": "Effect on satisfaction",
    "« Not applicable » retiré du dénominateur.": "“Not applicable” removed from the denominator.",
    "Nombre de tâches": "Number of tasks",
    "Plusieurs réponses possibles.": "Multiple answers allowed.",
    "Corrélation descriptive : ne prouve pas que l'IA rend plus ou moins satisfait.":
        "Descriptive correlation: it does not prove that AI makes people more or less satisfied.",
    # tâches
    "Conception": "Design",
    "Implémentation": "Implementation",
    "Revue de code": "Code review",
    "Débogage / refactoring": "Debugging / refactoring",
    "Documentation": "Documentation",
    "Exploration d'architecture": "Architecture exploration",
    "Communication": "Communication",
    "Satisfaction en hausse": "Satisfaction up",
    "Satisfaction en baisse": "Satisfaction down",
    "Utilise déjà": "Already uses",
    "Prévoit d'utiliser davantage": "Plans to use more",
    "Prévoit davantage": "Plans more",
    "N'utilise pas d'IA": "Does not use AI",
    "Utilisateur d'IA, sans assistant de code": "AI user, no coding assistant",
    "Assistant de code : moins souvent": "Coding assistant: less often",
    "Assistant de code : tous les jours": "Coding assistant: every day",
}

# Notes construites dynamiquement par les modules d'analyse : (motif français, gabarit anglais).
# Le groupe « items » est une liste de libellés séparés par des virgules, traduits un à un.
_NOTE_PATTERNS = [
    (re.compile(r"^Groupes de moins de (?P<n>\d+) répondants masqués : (?P<items>.*)\.$"),
     "Groups with fewer than {n} respondents hidden: {items}."),
    (re.compile(r"^Types d'outils de moins de (?P<n>\d+) utilisateurs masqués : (?P<items>.*)\.$"),
     "Tool types with fewer than {n} users hidden: {items}."),
    (re.compile(r"^Groupes masqués car trop petits : (?P<items>.*)$"),
     "Groups hidden because they are too small: {items}"),
    (re.compile(r"^Outils utilisés par au moins (?P<n>\d+) répondants\.$"),
     "Tools used by at least {n} respondents."),
]
_WITH_COUNT = re.compile(r"^(?P<label>.*) (?P<count>\(n=\d+\))$")


def translate(text, lang: str = DEFAULT_LANG):
    """Traduit un texte source (français) ; renvoie le texte inchangé s'il n'est pas connu."""
    if lang == "fr" or not isinstance(text, str):
        return text
    return EN.get(text, text)


def _item(text: str, lang: str) -> str:
    """Traduit un libellé éventuellement suivi de « (n=12) »."""
    m = _WITH_COUNT.match(text)
    if m:
        return f"{translate(m['label'], lang)} {m['count']}"
    return translate(text, lang)


def _items(text: str, lang: str) -> str:
    """Traduit une liste « a, b, c » dont certains libellés contiennent eux-mêmes une virgule."""
    parts, out, i = text.split(", "), [], 0
    while i < len(parts):
        # on essaie d'abord le libellé le plus long (« Hybride, surtout à distance »)
        for j in range(len(parts), i, -1):
            candidate = ", ".join(parts[i:j])
            translated = _item(candidate, lang)
            if translated != candidate or j == i + 1:
                out.append(translated)
                i = j
                break
    return ", ".join(out)


def note(text: str, lang: str = DEFAULT_LANG) -> str:
    """Traduit une note de `Result`, y compris celles qui citent des groupes masqués."""
    if lang == "fr" or not text:
        return text
    if text in EN:
        return EN[text]
    for pattern, template in _NOTE_PATTERNS:
        m = pattern.match(text)
        if m:
            groups = m.groupdict()
            if "items" in groups:
                groups["items"] = _items(groups["items"], lang)
            return template.format(**groups)
    return text


def pct(value: float, lang: str = DEFAULT_LANG) -> str:
    """« 38 % » en français, « 38% » en anglais."""
    return f"{value:.0f} %" if lang == "fr" else f"{value:.0f}%"


def num(value: int, lang: str = DEFAULT_LANG) -> str:
    """Séparateur de milliers : espace en français, virgule en anglais."""
    text = f"{value:,}"
    return text.replace(",", " ") if lang == "fr" else text


def colon(lang: str = DEFAULT_LANG) -> str:
    return " : " if lang == "fr" else ": "
