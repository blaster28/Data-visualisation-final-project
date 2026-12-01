"""Logique d'analyse partagée par tous les axes (pandas uniquement, sans Streamlit).

Toutes les fonctions renvoient un `Result` qui transporte, avec le tableau,
la base de calcul (nombre de répondants ayant répondu à la question).
C'est ce qui permet à l'interface d'afficher la population derrière chaque figure.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd

from .config import MIN_N


@dataclass
class Result:
    table: pd.DataFrame
    base: int                      # répondants ayant répondu (dénominateur)
    question: str = ""
    note: str = ""
    bases: dict = field(default_factory=dict)  # bases par groupe/année si utile

    @property
    def too_small(self) -> bool:
        return self.base < MIN_N


def _pct(n: pd.Series, base: int) -> pd.Series:
    return (n / base * 100).round(1) if base else n * 0.0


def single(df: pd.DataFrame, col: str, order: list | None = None,
           drop: list | None = None, question: str = "") -> Result:
    """Question à réponse unique : part de chaque modalité parmi les répondants."""
    s = df[col].dropna()
    if drop:
        s = s[~s.isin(drop)]
    counts = s.value_counts()
    if order:
        # ordre imposé ; les modalités absentes de `order` sont ajoutées à la fin
        extra = [a for a in counts.index if a not in order]
        counts = counts.reindex(list(order) + extra, fill_value=0)
    table = counts.rename_axis("answer").reset_index(name="n")
    table["pct"] = _pct(table["n"], len(s))
    return Result(table, len(s), question)


def multi(df: pd.DataFrame, col: str, top: int | None = None, drop: list | None = None,
          question: str = "") -> Result:
    """Question à choix multiples (valeurs séparées par ';').

    Le pourcentage est calculé sur les répondants ayant répondu à la question :
    la somme peut donc dépasser 100 %.
    """
    s = df[col].dropna()
    exploded = s.str.split(";").explode().str.strip()
    if drop:
        exploded = exploded[~exploded.isin(drop)]
    counts = exploded.value_counts()
    if top:
        counts = counts.head(top)
    table = counts.rename_axis("answer").reset_index(name="n")
    table["pct"] = _pct(table["n"], len(s))
    return Result(table, len(s), question, note="Plusieurs réponses possibles : total > 100 %.")


def rate(df: pd.DataFrame, col: str, condition, question: str = "") -> Result:
    """Part des répondants (non manquants) pour lesquels `condition(valeur)` est vraie."""
    s = df[col].dropna()
    n = int(s.map(condition).sum()) if len(s) else 0
    table = pd.DataFrame({"n": [n], "pct": [round(n / len(s) * 100, 1) if len(s) else float("nan")]})
    return Result(table, len(s), question)


def contains_rate(df: pd.DataFrame, col: str, value: str, question: str = "") -> Result:
    """Part des répondants ayant coché `value` dans une question à choix multiples."""
    return rate(df, col, lambda x: value in str(x).split(";"), question)


def by_group(df: pd.DataFrame, group_col: str, col: str, multi_choice: bool = False,
             group_order: list | None = None, answers: list | None = None,
             question: str = "") -> Result:
    """Croisement : part de chaque réponse à `col` dans chaque groupe de `group_col`.

    Les groupes de moins de MIN_N répondants sont retirés (et listés dans `note`).
    """
    sub = df[[group_col, col]].dropna()
    rows, bases, removed = [], {}, []
    groups = group_order or sorted(sub[group_col].unique(), key=str)
    for g in groups:
        part = sub[sub[group_col] == g]
        if part.empty:
            continue
        if len(part) < MIN_N:
            removed.append(f"{g} (n={len(part)})")
            continue
        res = multi(part, col) if multi_choice else single(part, col)
        t = res.table.assign(group=g)
        rows.append(t)
        bases[g] = res.base
    table = pd.concat(rows, ignore_index=True) if rows else pd.DataFrame(columns=["answer", "n", "pct", "group"])
    if answers is not None:
        table = table[table["answer"].isin(answers)]
    note = ("Groupes masqués car trop petits : " + ", ".join(removed)) if removed else ""
    return Result(table, int(sum(bases.values())), question, note=note, bases=bases)


def matrix(df: pd.DataFrame, items: dict, positive: list, question: str = "",
           exclude: list | None = None) -> Result:
    """Grille de questions (ex. AIImpact_1..7) : part de réponses « positives » par item.

    items : {libellé: colonne} ; exclude : réponses retirées du dénominateur
    (par ex. « Not applicable »).
    """
    rows, bases = [], {}
    for label, col in items.items():
        s = df[col].dropna()
        if exclude:
            s = s[~s.isin(exclude)]
        n_pos = int(s.isin(positive).sum())
        rows.append({"answer": label, "n": n_pos, "base": len(s),
                     "pct": round(n_pos / len(s) * 100, 1) if len(s) else float("nan")})
        bases[label] = len(s)
    table = pd.DataFrame(rows)
    return Result(table, int(table["base"].min()) if len(table) else 0, question, bases=bases)


def compare_years(frames: dict, func, *args, **kwargs) -> Result:
    """Applique la même fonction à plusieurs années et empile les tableaux."""
    tables, bases = [], {}
    for year, df in frames.items():
        res = func(df, *args, **kwargs)
        tables.append(res.table.assign(year=str(year)))
        bases[year] = res.base
    table = pd.concat(tables, ignore_index=True)
    return Result(table, min(bases.values()), kwargs.get("question", ""), bases=bases)


def median_numeric(df: pd.DataFrame, col: str) -> Result:
    s = pd.to_numeric(df[col], errors="coerce").dropna()
    table = pd.DataFrame({"median": [s.median() if len(s) else float("nan")],
                          "mean": [round(s.mean(), 2) if len(s) else float("nan")]})
    return Result(table, len(s))
