"""Tests de l'axe 3 - Confiance et qualité (Maxime Curie)."""
import pandas as pd

from soai.axes import trust as T


def test_complex_years_restricted_to_ai_users():
    f = {
        2025: pd.DataFrame({"uses_ai": [1.0, 0.0], "ai_complex": ["Bad at handling complex tasks"] * 2}),
        2026: pd.DataFrame({"uses_ai": [1.0], "ai_complex": ["Bad at handling complex tasks"]}),
    }
    res = T.complex_years(f)
    assert res.bases == {2025: 1, 2026: 1}   # le non-utilisateur 2025 est exclu


def test_trust_profile_has_french_labels():
    df = pd.DataFrame({"AITrust": ["I trust it when I can easily verify the output"] * 2})
    res = T.trust_profile(df)
    row = res.table[res.table["pct"] == 100.0]
    assert row["label"].iloc[0] == "Seulement si je peux vérifier facilement"


def test_disruptions_drop_other():
    df = pd.DataFrame({"Disruption": ["Plausible but wrong code;Other, please specify", "Missing context"]})
    res = T.disruptions(df)
    assert "Other, please specify" not in set(res.table["answer"])
    assert res.base == 2
