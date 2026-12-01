"""Tests de la logique partagée sur de petites tables construites à la main (sans téléchargement)."""
import numpy as np
import pandas as pd

from soai import analysis as an
from soai import population as P


def test_single_share_and_base():
    df = pd.DataFrame({"q": ["a", "b", "a", None]})
    res = an.single(df, "q", order=["a", "b", "c"])
    assert res.base == 3                      # les non-réponses sont exclues
    assert res.table["answer"].tolist() == ["a", "b", "c"]
    assert res.table["pct"].tolist() == [66.7, 33.3, 0.0]


def test_multi_uses_respondents_as_denominator():
    df = pd.DataFrame({"q": ["x;y", "x", np.nan]})
    res = an.multi(df, "q")
    assert res.base == 2
    assert dict(zip(res.table["answer"], res.table["pct"])) == {"x": 100.0, "y": 50.0}


def test_by_group_masks_small_groups():
    df = pd.DataFrame({"g": ["A"] * 40 + ["B"] * 5, "q": ["oui"] * 45})
    res = an.by_group(df, "g", "q")
    assert set(res.table["group"]) == {"A"}
    assert "B (n=5)" in res.note


def test_matrix_excludes_not_applicable():
    df = pd.DataFrame({"c1": ["Useful", "Not applicable", "Not useful"]})
    res = an.matrix(df, {"Tâche": "c1"}, positive=["Useful"], exclude=["Not applicable"])
    assert res.table.loc[0, "base"] == 2 and res.table.loc[0, "pct"] == 50.0


def test_harmonised_sentiment_maps_both_years():
    assert P.SENTIMENT_3["Somewhat favorable"] == P.SENTIMENT_3["Favorable"] == "Favorable"
    assert P.SENTIMENT_3["Indifferent"] == P.SENTIMENT_3["Neutral"] == "Neutre"
    assert "Not sure" not in P.SENTIMENT_3 and "Unsure" not in P.SENTIMENT_3


def test_select_keeps_france_and_working_only():
    df = pd.DataFrame({
        "Country": ["France", "France", "Germany"],
        "working": [True, False, True],
        "role_group": ["Dév. back-end"] * 3,
    })
    assert len(P.select(df)) == 1
    assert len(P.select(df, "Monde")) == 2
    assert len(P.select(df, filters={"role_group": ["Management"]})) == 0
