"""Tests de l'axe 5 - Expérience développeur (Thomas Ponchel)."""
import pandas as pd

from soai.axes import experience as E


def test_usefulness_excludes_not_applicable():
    df = pd.DataFrame({f"AIImpact_{i}": ["Useful", "Not applicable", "No strong opinion"] for i in range(1, 8)})
    res = E.usefulness(df)
    assert (res.table["base"] == 2).all() and (res.table["pct"] == 50.0).all()


def test_sentiment_years_only_ai_users():
    f = {2025: pd.DataFrame({"uses_ai": [1.0, 0.0], "ai_sentiment3": ["Favorable", "Défavorable"]}),
         2026: pd.DataFrame({"uses_ai": [1.0], "ai_sentiment3": ["Neutre"]})}
    res = E.sentiment_years(f)
    t = res.table[res.table["year"] == "2025"].set_index("answer")["pct"]
    assert t["Favorable"] == 100.0


def test_jobsat_groups_need_min_n():
    df = pd.DataFrame({"job_sat": [7.0] * 35 + [5.0] * 5,
                       "AISelect": ["AI coding assistants or coding agents"] * 35 + ["I don’t use AI tools"] * 5,
                       "AIFreq_1": ["Daily"] * 35 + [None] * 5})
    res = E.jobsat_by_usage(df)
    assert res.table["usage"].tolist() == ["Assistant de code : tous les jours"]
