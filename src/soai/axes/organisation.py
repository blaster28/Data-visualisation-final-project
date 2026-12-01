"""Axe 4 - Organisation : comment les entreprises cadrent, choisissent et pilotent l'IA."""
from __future__ import annotations

from .. import analysis as an

POLICY_FR = {
    "My organization does not currently use AI tools or agents for work": "Pas d'IA dans l'organisation",
    "AI use is mostly optional and left up to individuals": "Laissé au choix de chacun",
    "Some teams actively encourage AI use, but practices vary across the organization": "Encouragé par certaines équipes",
    "My organization provides approved AI tools and guidance for how to use them": "Outils approuvés + consignes",
    "My organization expects some employees to use AI tools for certain types of work": "Attendu pour certains travaux",
    "My organization measures or evaluates AI use as part of employee or team performance": "Mesuré dans la performance",
    "Not sure": "Ne sait pas",
}
POLICY_ORDER = list(POLICY_FR)

STRATEGY_FR = {
    "We are not using AI tools or models in a meaningful way": "Pas d'usage significatif",
    "We are trying multiple tools or models before deciding what to use longer-term": "Phase de test de plusieurs outils",
    "Different teams choose their own tools or models": "Chaque équipe choisit",
    "We mostly use one approved tool or model": "Un outil approuvé principal",
    "We use a few approved tools or models": "Quelques outils approuvés",
    "We are building internal tools or models": "Outils internes",
    "Not sure": "Ne sait pas",
}
STRATEGY_ORDER = list(STRATEGY_FR)


def policy(df):
    res = an.single(df, "AIUse", order=POLICY_ORDER,
                    question="Place de l'IA dans l'organisation du répondant")
    res.table["label"] = res.table["answer"].map(POLICY_FR)
    return res


def strategy(df):
    res = an.single(df, "AITry", order=STRATEGY_ORDER,
                    question="Approche de l'organisation pour choisir ses outils d'IA")
    res.table["label"] = res.table["answer"].map(STRATEGY_FR)
    return res


def adoption_criteria(df):
    return an.multi(df, "AIAdopt", drop=["Not sure", "Other, please specify"],
                    question="Critères qui comptent pour adopter ou étendre un outil d'IA (3 max.)")


def governance_actions(df):
    return an.multi(df, "AIToken", question="Actions de l'organisation sur l'usage ou le coût de l'IA")


def policy_by(df, group_col: str, order: list | None = None):
    res = an.by_group(df, group_col, "AIUse", group_order=order,
                      question="Place de l'IA dans l'organisation selon le groupe")
    res.table["label"] = res.table["answer"].map(POLICY_FR)
    return res
