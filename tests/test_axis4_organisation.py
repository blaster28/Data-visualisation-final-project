"""Tests de l'axe 4 - Organisation (Alexis Hubert)."""
import pandas as pd

from soai.axes import organisation as O


def test_policy_labels_and_order():
    df = pd.DataFrame({"AIUse": ["AI use is mostly optional and left up to individuals"] * 3 + ["Not sure"]})
    res = O.policy(df)
    assert res.base == 4
    assert res.table["answer"].tolist()[: len(O.POLICY_ORDER)] == O.POLICY_ORDER
    lab = res.table.set_index("label")["pct"]
    assert lab["Laissé au choix de chacun"] == 75.0


def test_adoption_criteria_excludes_not_sure_from_counts():
    df = pd.DataFrame({"AIAdopt": ["Not sure", "The price is acceptable for the value it provides"]})
    res = O.adoption_criteria(df)
    assert set(res.table["answer"]) == {"The price is acceptable for the value it provides"}
    assert res.table["pct"].iloc[0] == 50.0   # base = tous les répondants à la question
