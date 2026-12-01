"""Tests de la traduction français -> anglais de l'interface."""
import ast
from pathlib import Path

import pytest

from soai import config, headline, i18n
from soai import population as P
from soai.axes import adoption, experience, organisation, tools, trust

APP = Path(__file__).resolve().parents[1] / "app"


def _labels():
    """Tous les libellés français produits par l'analyse et affichés par l'interface."""
    groups = [
        P.ROLE_ORDER, P.EXP_LABELS, P.ORG_ORDER, P.IC_PM.values(), P.SENTIMENT_ORDER,
        adoption.WORK_FR.values(), adoption.AGE_FR.values(), adoption.SEGMENTS, adoption.INDICATORS,
        adoption.TOOL_TYPES.values(), adoption.FREQ_FR.values(), adoption.DAILY_FR.values(),
        tools.AGENT_COLS, tools.VENDOR_COLS,
        headline.TRUST_FR.values(), trust.COMPLEX_FR.values(),
        organisation.POLICY_FR.values(), organisation.STRATEGY_FR.values(),
        experience.TASKS,
        [config.POPULATION_LABEL, config.SURVEY_CAVEAT, headline.MESSAGE, "Monde"],
    ]
    return sorted({label for group in groups for label in group})


def _ui_literals():
    """Chaînes littérales passées à `_()`, `t()`, `ui.t()` ou `ui.page_header()` dans app/."""
    found = []
    for path in APP.rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if not isinstance(node, ast.Call):
                continue
            name = getattr(node.func, "id", getattr(node.func, "attr", ""))
            if name in ("_", "t"):
                args = node.args[:1]
            elif name == "page_header":
                args = node.args[:2]
            else:
                continue
            found += [(path.name, a.value) for a in args
                      if isinstance(a, ast.Constant) and isinstance(a.value, str)]
    return found


@pytest.mark.parametrize("label", _labels())
def test_every_analysis_label_has_an_english_translation(label):
    assert label in i18n.EN


def test_every_interface_text_has_an_english_translation():
    literals = _ui_literals()
    assert len(literals) > 50  # garde-fou : le balayage trouve bien les appels
    missing = [(f, text) for f, text in literals if text not in i18n.EN]
    assert not missing


def test_translations_keep_the_same_placeholders():
    for fr, en in i18n.EN.items():
        fields = lambda s: sorted(n for _, n, _, _ in __import__("string").Formatter().parse(s) if n)
        assert fields(fr) == fields(en), fr


def test_french_is_returned_unchanged():
    assert i18n.translate("Dév. full-stack", "fr") == "Dév. full-stack"
    assert i18n.note("Groupes masqués car trop petits : Indépendant (n=12)", "fr").startswith("Groupes")


def test_unknown_text_is_left_as_is():
    # réponses brutes du questionnaire, déjà en anglais
    assert i18n.translate("Plausible but wrong code", "en") == "Plausible but wrong code"


def test_dynamic_notes_are_translated_with_their_groups():
    assert i18n.note("Groupes de moins de 30 répondants masqués : Hybride, surtout à distance, Au choix.",
                     "en") == ("Groups with fewer than 30 respondents hidden: "
                               "Hybrid, mostly remote, Flexible (your choice).")
    assert i18n.note("Groupes masqués car trop petits : Indépendant (n=12), 10 000 et plus (n=7)",
                     "en") == "Groups hidden because they are too small: Self-employed (n=12), 10,000 or more (n=7)"
    assert i18n.note("Outils utilisés par au moins 30 répondants.", "en") == "Tools used by at least 30 respondents."


def test_number_and_percent_formats():
    assert (i18n.pct(37.6, "fr"), i18n.pct(37.6, "en")) == ("38 %", "38%")
    assert (i18n.num(1190, "fr"), i18n.num(1190, "en")) == ("1 190", "1,190")
