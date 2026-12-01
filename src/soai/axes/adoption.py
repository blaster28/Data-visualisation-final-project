"""Axe 1 - Adoption : qui utilise l'IA au travail, quels outils, avec quelle intensité."""
from __future__ import annotations

import pandas as pd

from .. import analysis as an
from ..config import MIN_N
from ..population import EXP_LABELS, NO_AI_2026, ORG_ORDER, ROLE_ORDER

# Harmonisation : libellés identiques mot pour mot en 2025 (RemoteWork, Age) et 2026 (WorkSetting, Age)
WORK_FR = {
    "Remote": "Télétravail complet",
    "Hybrid (some in-person, leans heavy to flexibility)": "Hybride, surtout à distance",
    "Hybrid (some remote, leans heavy to in-person)": "Hybride, surtout sur site",
    "In-person": "Sur site",
    "Your choice (very flexible, you can come in when you want or just as needed)": "Au choix",
}
AGE_FR = {"18-24 years old": "18-24 ans", "25-34 years old": "25-34 ans", "35-44 years old": "35-44 ans",
          "45-54 years old": "45-54 ans", "55-64 years old": "55-64 ans", "65 years or older": "65 ans et plus"}

# libellé : (colonne, ordre d'affichage, traduction éventuelle)
SEGMENTS = {
    "Rôle": ("role_group", ROLE_ORDER, None),
    "Expérience professionnelle": ("exp_band", EXP_LABELS, None),
    "Taille de l'entreprise": ("org_band", ORG_ORDER, None),
    "Position": ("ic_pm", ["Contributeur individuel", "Manager"], None),
    "Âge": ("Age", list(AGE_FR.values()), AGE_FR),
    "Mode de travail": ("work_setting", list(WORK_FR.values()), WORK_FR),
}

CODING = "AI coding assistants or coding agents"
COMPARABLE = "Utilise l'IA au travail"  # seul indicateur harmonisé 2025/2026 (uses_ai)
# Même base pour les trois : les répondants à AISelect (utilisateurs ou non de l'IA)
INDICATORS = {
    COMPARABLE: lambda d: d["uses_ai"],
    "Utilise un assistant de code": lambda d: d["AISelect"].str.contains(CODING, regex=False)
                                              .astype(float).where(d["AISelect"].notna()),
    "Assistant de code tous les jours": lambda d: d["AIFreq_1"].eq("Daily")
                                                  .astype(float).where(d["AISelect"].notna()),
}

# Options de AISelect ; AIFreq_1..4 suivent le même ordre
TOOL_TYPES = {
    "AI coding assistants or coding agents": "Assistants / agents de code",
    "General-purpose AI chat tools": "Chat IA généraliste",
    "AI agents or automated workflows": "Agents IA / workflows automatisés",
    "Internal AI tools built by my company": "Outils IA internes à l'entreprise",
    NO_AI_2026: "N'utilise pas d'outil d'IA",
}
FREQ_ITEMS = {label: f"AIFreq_{i}" for i, label in enumerate(list(TOOL_TYPES.values())[:4], start=1)}
FREQ_FR = {"Daily": "Tous les jours", "Weekly": "Chaque semaine",
           "Monthly or Infrequent": "Mensuel ou moins"}
FREQ_COLORS = dict(zip(FREQ_FR.values(), ["#1f5fa8", "#9bb8db", "#c9ced6"]))
DAILY_FR = {
    "4+ hours/day": "4 h ou plus par jour",
    "2-4 hours/day": "2 à 4 h par jour",
    "1-2 hours/day": "1 à 2 h par jour",
    "<1 hour every day": "Moins d'1 h, chaque jour",
    "<1 hour and not every day": "Moins d'1 h, pas tous les jours",
}


def by_work_setting(df, settings: list):
    """Filtre propre à l'axe : garde les modes de travail choisis (libellés français), tous si vide."""
    raw = [k for k, v in WORK_FR.items() if v in settings]
    return df[df["work_setting"].isin(raw)] if settings else df


def usage_by(df, segment: str, indicator: str = COMPARABLE):
    """Part des répondants concernés par l'indicateur dans chaque groupe d'un segment.

    Les groupes de moins de MIN_N répondants sont masqués et cités dans la note.
    """
    col, order, labels = SEGMENTS[segment]
    sub = pd.DataFrame({"y": INDICATORS[indicator](df),
                        "g": df[col].map(labels) if labels else df[col]}).dropna()
    g = sub.groupby("g")["y"].agg(n="sum", base="size")
    g = g.reindex([o for o in order if o in g.index])
    hidden = g.index[g["base"] < MIN_N].tolist()
    g = g[g["base"] >= MIN_N].astype(int)
    g["pct"] = (g["n"] / g["base"] * 100).round(1)
    note = (f"Groupes de moins de {MIN_N} répondants masqués : {', '.join(hidden)}." if hidden else "")
    return an.Result(g.rename_axis("answer").reset_index(), len(sub),
                     f"{indicator}, selon : {segment.lower()}", note=note)


def usage_by_years(frames: dict, segment: str):
    """2025 vs 2026 sur `uses_ai` (harmonisée, mais la formulation de la question change)."""
    res = an.compare_years(frames, usage_by, segment)
    res.question = f"Utilise des outils d'IA (variable harmonisée), selon : {segment.lower()}"
    return res


def tool_types(df):
    """Types d'outils d'IA utilisés au travail (plusieurs réponses possibles)."""
    res = an.multi(df, "AISelect", question="Types d'outils d'IA utilisés au travail")
    res.table["answer"] = res.table["answer"].map(TOOL_TYPES).fillna(res.table["answer"])
    return res


def frequency(df):
    """Fréquence d'usage de chaque type d'outil, parmi ses utilisateurs."""
    tables, bases, hidden = [], {}, []
    for label, col in FREQ_ITEMS.items():
        r = an.single(df, col, order=list(FREQ_FR))
        if r.base < MIN_N:
            hidden.append(label)
            continue
        tables.append(r.table.assign(freq=r.table["answer"].map(FREQ_FR), answer=label))
        bases[label] = r.base
    table = pd.concat(tables, ignore_index=True) if tables else pd.DataFrame(columns=["answer", "freq", "pct"])
    note = (f"Types d'outils de moins de {MIN_N} utilisateurs masqués : {', '.join(hidden)}."
            if hidden else "")
    return an.Result(table, min(bases.values(), default=0),
                     "Fréquence d'usage au travail, par type d'outil", note=note, bases=bases)


def daily_share(df):
    """Part de la journée de travail passée avec l'IA (question posée aux utilisateurs quotidiens)."""
    res = an.single(df, "AIDaily", order=list(DAILY_FR),
                    question="Part de la journée de travail passée avec des outils d'IA")
    res.table["answer"] = res.table["answer"].map(DAILY_FR)
    return res
