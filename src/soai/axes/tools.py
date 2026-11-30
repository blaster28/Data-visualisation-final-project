"""Axe 2 - Outils : assistants de code et fournisseurs de modèles utilisés, souhaités, conservés."""
from __future__ import annotations

import pandas as pd

from .. import analysis as an
from ..config import MIN_N
from ..population import COMPARABLE_VENDORS

AGENT_COLS = {
    "Utilisé (12 derniers mois)": "AICodeAgentHaveWorkedWith",
    "Souhaité (6 prochains mois)": "AICodeAgentWantToUseNext6Months",
}
VENDOR_COLS = {
    "Utilisé (12 derniers mois)": "LLMHaveWorkedWith",
    "Souhaité (année suivante)": "LLMWantToWorkWith",
}
EXCLUDE = ["Other, please specify", "Other (please specify):"]


def used_vs_wanted(df, family: str = "agents", top: int = 10):
    """Pour chaque outil : % l'ayant utilisé et % souhaitant l'utiliser."""
    cols = AGENT_COLS if family == "agents" else VENDOR_COLS
    tables, bases = [], {}
    for label, col in cols.items():
        res = an.multi(df, col, drop=EXCLUDE)
        tables.append(res.table.assign(status=label))
        bases[label] = res.base
    table = pd.concat(tables, ignore_index=True)
    used_label = list(cols)[0]
    keep = (table[table["status"] == used_label].nlargest(top, "n")["answer"].tolist())
    table = table[table["answer"].isin(keep)]
    q = "Assistants / agents de code" if family == "agents" else "Fournisseurs de modèles (LLM)"
    return an.Result(table, min(bases.values()), q,
                     note="Plusieurs réponses possibles : total > 100 %.", bases=bases)


def retention(df, family: str = "agents"):
    """Taux de fidélité : parmi les utilisateurs d'un outil, part qui veut continuer.

    Calculé comme (utilisé ET souhaité) / utilisé, à partir des colonnes *Admired*.
    Les outils avec moins de MIN_N utilisateurs sont retirés.
    """
    used_col = "AICodeAgentHaveWorkedWith" if family == "agents" else "LLMHaveWorkedWith"
    adm_col = "AICodeAgentAdmired" if family == "agents" else "LLMAdmired"
    used = an.multi(df, used_col, drop=EXCLUDE).table.set_index("answer")["n"]
    adm = an.multi(df, adm_col, drop=EXCLUDE).table.set_index("answer")["n"]
    table = pd.DataFrame({"users": used, "keep": adm}).fillna(0)
    table = table[table["users"] >= MIN_N]
    table["pct"] = (table["keep"] / table["users"] * 100).round(1)
    table = table.sort_values("pct", ascending=False).rename_axis("answer").reset_index()
    return an.Result(table, int(df[used_col].notna().sum()),
                     "Part des utilisateurs qui veulent continuer avec l'outil",
                     note=f"Outils utilisés par au moins {MIN_N} répondants.")


def vendor_years(frames: dict):
    """Fournisseurs de modèles 2025 vs 2026 sur la variable harmonisée `llm_vendors`."""
    res = an.compare_years(frames, an.multi, "llm_vendors")
    res.table = res.table[res.table["answer"].isin(COMPARABLE_VENDORS)]
    res.question = "Fournisseurs de modèles utilisés (variable harmonisée)"
    res.note = "2025 : modèles regroupés par fournisseur (voir docs/HARMONISATION.md)."
    return res


def tool_share(df, col: str, tool: str):
    return an.contains_rate(df, col, tool)
