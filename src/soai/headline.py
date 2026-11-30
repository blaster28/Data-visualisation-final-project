"""Indicateurs du tableau de bord principal (message pour le sponsor)."""
from __future__ import annotations

from . import analysis as an
from .population import NO_AI_2026

MESSAGE = (
    "Les développeurs répondants en France ont adopté l'assistant de code au quotidien, "
    "mais ils ne lui font confiance que sous contrôle : équiper les équipes ne suffit pas, "
    "il faut organiser la vérification."
)


def kpis(df) -> dict:
    """Quatre chiffres clés, chacun avec sa propre base de répondants."""
    return {
        "uses_ai": an.rate(df, "AISelect", lambda v: v != NO_AI_2026,
                           question="Utilise au moins un outil d'IA au travail"),
        "daily_coding": an.rate(df, "AIFreq_1", lambda v: v == "Daily",
                                question="Utilise un assistant de code tous les jours "
                                         "(parmi les utilisateurs d'assistants de code)"),
        "trust_important": an.rate(df, "AITrust",
                                   lambda v: v == "I trust it for many tasks, including important work decisions",
                                   question="Lui confie aussi des décisions de travail importantes "
                                            "(parmi les utilisateurs d'IA)"),
        "plausible_wrong": an.contains_rate(df, "Disruption", "Plausible but wrong code",
                                            question="A perdu du temps à cause de code plausible "
                                                     "mais faux"),
        "optional_policy": an.rate(df, "AIUse",
                                   lambda v: v == "AI use is mostly optional and left up to individuals",
                                   question="Usage de l'IA laissé à l'initiative de chacun "
                                            "dans son organisation"),
    }


TRUST_ORDER = [
    "I trust it for many tasks, including important work decisions",
    "I trust it for many tasks, but not important work decisions",
    "I trust it when I can easily verify the output",
    "I trust it for low-risk work tasks only",
    "I do not trust it for most work tasks",
    "Not sure / I do not use AI tools",
]

TRUST_FR = {
    "I trust it for many tasks, including important work decisions": "Y compris pour des décisions importantes",
    "I trust it for many tasks, but not important work decisions": "Beaucoup de tâches, pas les décisions importantes",
    "I trust it when I can easily verify the output": "Seulement si je peux vérifier facilement",
    "I trust it for low-risk work tasks only": "Seulement pour les tâches à faible risque",
    "I do not trust it for most work tasks": "Pas pour la plupart des tâches",
    "Not sure / I do not use AI tools": "Ne sait pas",
}


def trust_profile(df):
    res = an.single(df, "AITrust", order=TRUST_ORDER,
                    question="Confiance accordée aux résultats des outils d'IA")
    res.table["label"] = res.table["answer"].map(TRUST_FR)
    return res


def adoption_years(frames: dict):
    """Comparaison 2025/2026 de la variable harmonisée `uses_ai` (tableau de bord principal)."""
    return an.compare_years(frames, an.rate, "uses_ai", lambda v: v == 1,
                            question="Utilise des outils d'IA (variable harmonisée)")
