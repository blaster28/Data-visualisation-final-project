"""Axe 3 - Confiance et qualité : niveau de confiance, tâches complexes, erreurs, vérification."""
from __future__ import annotations

from .. import analysis as an
from ..headline import TRUST_FR, TRUST_ORDER, trust_profile  # noqa: F401 (réexporté)

COMPLEX_ORDER = [
    "Very well at handling complex tasks",
    "Good, but not great at handling complex tasks",
    "Neither good or bad at handling complex tasks",
    "Bad at handling complex tasks",
    "Very poor at handling complex tasks",
    "I don't use AI tools for complex tasks / I don't know",
]
COMPLEX_FR = {
    "Very well at handling complex tasks": "Très bien",
    "Good, but not great at handling complex tasks": "Bien, sans plus",
    "Neither good or bad at handling complex tasks": "Ni bien ni mal",
    "Bad at handling complex tasks": "Mal",
    "Very poor at handling complex tasks": "Très mal",
    "I don't use AI tools for complex tasks / I don't know": "Pas utilisé / ne sait pas",
}


def complex_tasks(df):
    res = an.single(df, "ai_complex", order=COMPLEX_ORDER,
                    question="Capacité des outils d'IA à traiter des tâches complexes")
    res.table["label"] = res.table["answer"].map(COMPLEX_FR)
    return res


def complex_years(frames: dict):
    """2025 vs 2026, restreint aux utilisateurs d'IA (base identique les deux années)."""
    users = {y: df[df["uses_ai"] == 1] for y, df in frames.items()}
    res = an.compare_years(users, an.single, "ai_complex", order=COMPLEX_ORDER)
    res.table["label"] = res.table["answer"].map(COMPLEX_FR)
    res.question = "Tâches complexes : utilisateurs d'IA, 2025 vs 2026"
    return res


def disruptions(df):
    return an.multi(df, "Disruption", drop=["Other, please specify"],
                    question="Erreurs d'IA qui ont fait perdre le plus de temps")


def verification(df):
    return an.multi(df, "AIWorkNext", drop=["I do not use AI tools."],
                    question="Ce que les répondants font avant d'utiliser une réponse générée")


def trust_by(df, group_col: str, order: list | None = None):
    res = an.by_group(df, group_col, "AITrust", group_order=order,
                      question="Confiance accordée à l'IA selon le groupe")
    res.table["label"] = res.table["answer"].map(TRUST_FR)
    return res
