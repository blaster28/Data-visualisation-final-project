"""Tests de l'axe 2 - Outils (Johan Lin)."""
import pandas as pd

from soai.axes import tools as T


def _df():
    used = ["Claude Code;GitHub Copilot"] * 30 + ["GitHub Copilot"] * 10
    admired = ["Claude Code"] * 30 + [None] * 10
    want = ["Claude Code"] * 30 + ["Cursor"] * 10
    return pd.DataFrame({"AICodeAgentHaveWorkedWith": used, "AICodeAgentAdmired": admired,
                         "AICodeAgentWantToUseNext6Months": want})


def test_retention_is_admired_over_users():
    res = T.retention(_df())
    pct = dict(zip(res.table["answer"], res.table["pct"]))
    assert pct["Claude Code"] == 100.0       # 30 utilisateurs, 30 veulent continuer
    assert pct["GitHub Copilot"] == 0.0      # 40 utilisateurs, aucun dans Admired


def test_used_vs_wanted_keeps_top_used_tools():
    res = T.used_vs_wanted(_df(), "agents", top=1)
    assert set(res.table["answer"]) == {"GitHub Copilot"}   # outil le plus utilisé
    assert res.bases["Utilisé (12 derniers mois)"] == 40


def test_vendor_years_keeps_comparable_vendors_only():
    f = {2025: pd.DataFrame({"llm_vendors": ["OpenAI;Reka"]}), 2026: pd.DataFrame({"llm_vendors": ["OpenAI"]})}
    res = T.vendor_years(f)
    assert set(res.table["answer"]) == {"OpenAI"}
