"""Axe 5 - Expérience développeur : attitude, utilité par tâche, satisfaction, freins."""
from __future__ import annotations

import pandas as pd

from .. import analysis as an
from ..config import MIN_N
from ..population import SENTIMENT_ORDER

TASKS = {
    "Conception": 1, "Implémentation": 2, "Revue de code": 3, "Débogage / refactoring": 4,
    "Documentation": 5, "Exploration d'architecture": 6, "Communication": 7,
}
IMPACT_ITEMS = {label: f"AIImpact_{i}" for label, i in TASKS.items()}
SAT_ITEMS = {label: f"AISat_{i}" for label, i in TASKS.items()}


def sentiment(df):
    return an.single(df, "ai_sentiment3", order=SENTIMENT_ORDER,
                     question="Attitude envers l'usage de l'IA au travail (3 niveaux)")


def sentiment_years(frames: dict):
    """2025 vs 2026 parmi les utilisateurs d'IA : en 2026 la question n'est posée qu'à eux."""
    users = {y: df[df["uses_ai"] == 1] for y, df in frames.items()}
    res = an.compare_years(users, an.single, "ai_sentiment3", order=SENTIMENT_ORDER)
    res.question = "Attitude envers l'IA : utilisateurs d'IA, 2025 vs 2026"
    return res


def usefulness(df):
    """Utilité perçue par tâche (« Not applicable » exclu du dénominateur)."""
    return an.matrix(df, IMPACT_ITEMS, positive=["Very useful", "Useful"],
                     exclude=["Not applicable"],
                     question="Part jugeant l'IA utile ou très utile, par tâche")


def satisfaction(df):
    """Effet de l'IA sur la satisfaction : amélioration vs dégradation, par tâche."""
    up = an.matrix(df, SAT_ITEMS, positive=["Greatly improved", "Somewhat improved"])
    down = an.matrix(df, SAT_ITEMS, positive=["Greatly decreased", "Somewhat decreased"])
    table = pd.concat([up.table.assign(effect="Satisfaction en hausse"),
                       down.table.assign(effect="Satisfaction en baisse")], ignore_index=True)
    return an.Result(table, up.base, "Effet de l'IA sur la satisfaction au travail, par tâche",
                     bases=up.bases)


def avoid_reasons(df):
    return an.single(df, "AIAvoid", drop=["Other, please specify:"],
                     question="Évite-t-il l'IA au travail, et pour quelle raison principale ?")


def workflow(df, top: int = 12):
    """Tâches déjà confiées à l'IA vs tâches où l'usage devrait augmenter."""
    cur = an.multi(df, "AIWorkCurrentlyUse", top=top)
    more = an.multi(df, "AIWorkExpectMore")
    table = cur.table[["answer", "pct"]].rename(columns={"pct": "Utilise déjà"}).merge(
        more.table[["answer", "pct"]].rename(columns={"pct": "Prévoit d'utiliser davantage"}),
        on="answer", how="left").fillna(0)
    return an.Result(table, cur.base, "Tâches confiées à l'IA",
                     bases={"Utilise déjà": cur.base, "Prévoit davantage": more.base})


def jobsat_by_usage(df):
    """Satisfaction au travail (0-10) selon la fréquence d'usage d'un assistant de code."""
    sub = df[["job_sat", "AISelect", "AIFreq_1"]].copy()
    sub = sub[sub["job_sat"].notna() & sub["AISelect"].notna()]
    sub["usage"] = "Utilisateur d'IA, sans assistant de code"
    sub.loc[sub["AIFreq_1"].eq("Daily"), "usage"] = "Assistant de code : tous les jours"
    sub.loc[sub["AIFreq_1"].isin(["Weekly", "Monthly or Infrequent"]), "usage"] = "Assistant de code : moins souvent"
    sub.loc[sub["AISelect"].eq("I don’t use AI tools"), "usage"] = "N'utilise pas d'IA"
    g = sub.groupby("usage")["job_sat"].agg(n="size", median="median", mean="mean").reset_index()
    g["mean"] = g["mean"].round(2)
    g = g[g["n"] >= MIN_N]
    order = ["N'utilise pas d'IA", "Utilisateur d'IA, sans assistant de code",
             "Assistant de code : moins souvent", "Assistant de code : tous les jours"]
    g = g.set_index("usage").reindex([o for o in order if o in set(g["usage"])]).reset_index()
    return an.Result(g, int(g["n"].sum()), "Satisfaction au travail (0-10) selon l'usage de l'IA",
                     note="Corrélation descriptive : ne prouve pas que l'IA rend plus ou moins satisfait.")
