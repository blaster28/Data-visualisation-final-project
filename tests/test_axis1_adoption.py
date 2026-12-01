"""Tests de l'axe 1 - Adoption (Illan Seghir)."""
import pandas as pd

from soai.axes import adoption as A


def test_usage_by_hides_small_groups():
    df = pd.DataFrame({"role_group": ["Data / IA"] * 40 + ["Management"] * 5,
                       "uses_ai": [1.0] * 30 + [0.0] * 10 + [1.0] * 5})
    res = A.usage_by(df, "Rôle")
    assert res.table["answer"].tolist() == ["Data / IA"]
    assert res.table["pct"].tolist() == [75.0]
    assert res.base == 45 and "Management" in res.note


def test_coding_indicator_keeps_non_users_in_base():
    df = pd.DataFrame({"ic_pm": ["Manager"] * 40,
                       "AISelect": ["AI coding assistants or coding agents"] * 10
                                   + ["General-purpose AI chat tools"] * 10 + ["I don’t use AI tools"] * 20,
                       "AIFreq_1": ["Daily"] * 10 + [None] * 30})
    for indicator in ("Utilise un assistant de code", "Assistant de code tous les jours"):
        res = A.usage_by(df, "Position", indicator)
        assert res.base == 40 and res.table["pct"].tolist() == [25.0]


def test_by_work_setting_filters_on_raw_labels():
    df = pd.DataFrame({"work_setting": ["Remote", "In-person", None]})
    assert A.by_work_setting(df, ["Télétravail complet"])["work_setting"].tolist() == ["Remote"]
    assert len(A.by_work_setting(df, [])) == 3


def test_frequency_drops_tools_below_min_n():
    df = pd.DataFrame({"AIFreq_1": ["Daily"] * 20 + ["Weekly"] * 20,
                       "AIFreq_2": ["Daily"] * 10 + [None] * 30,
                       "AIFreq_3": [None] * 40, "AIFreq_4": [None] * 40})
    res = A.frequency(df)
    assert set(res.table["answer"]) == {"Assistants / agents de code"}
    assert res.bases == {"Assistants / agents de code": 40}
    assert dict(zip(res.table["freq"], res.table["pct"])) == {"Tous les jours": 50.0, "Chaque semaine": 50.0,
                                                              "Mensuel ou moins": 0.0}


def test_tool_types_translates_labels():
    df = pd.DataFrame({"AISelect": ["AI coding assistants or coding agents;General-purpose AI chat tools",
                                    "I don’t use AI tools"]})
    res = A.tool_types(df)
    pct = dict(zip(res.table["answer"], res.table["pct"]))
    assert pct == {"Assistants / agents de code": 50.0, "Chat IA généraliste": 50.0,
                   "N'utilise pas d'outil d'IA": 50.0}
