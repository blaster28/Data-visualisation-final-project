"""Définition de la population et harmonisation 2025 -> 2026.

Chaque table produite ici contient :
- les colonnes brutes utiles de l'année (noms d'origine du questionnaire) ;
- des colonnes *harmonisées* en minuscules (role_group, exp_band, uses_ai...),
  calculées de la même façon pour 2025 et 2026. Seules ces colonnes peuvent
  servir à une comparaison entre années (voir docs/HARMONISATION.md).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .config import COUNTRY, WORKING_STATUSES
from .loading import load_survey

# --------------------------------------------------------------------------
# Colonnes lues dans chaque fichier (lecture partielle = chargement rapide)
# --------------------------------------------------------------------------
COLUMNS_2026 = [
    "ResponseId", "Age", "CodeMain", "Employment", "ICorPM", "WorkSetting", "LearnAI",
    "LearnAIHow", "WorkExp", "Role", "OrgSize", "Industry", "JobSat", "Country",
    "AISelect", "AIFreq_1", "AIFreq_2", "AIFreq_3", "AIFreq_4", "AIDaily",
    "AISentiment", "AIComplex", "AITrust", "AIWorkCurrentlyUse", "AIWorkExpectMore",
    "AIWorkExpectLess", "AIWorkDoNotPlanToUse", "AIWorkNext", "AIToolCount",
    *[f"AIImpact_{i}" for i in range(1, 8)], *[f"AISat_{i}" for i in range(1, 8)],
    "AICodeAgentHaveWorkedWith", "AICodeAgentWantToUseNext6Months", "AICodeAgentAdmired",
    "LLMHaveWorkedWith", "LLMWantToWorkWith", "LLMAdmired",
    "AIUse", "AIAvoid", "AITry", "AIAdopt", "AIToken", "AICost", "Disruption",
    "KnowAgentTrust", "AIRetain",
]

COLUMNS_2025 = [
    "ResponseId", "Age", "MainBranch", "Employment", "ICorPM", "RemoteWork", "WorkExp",
    "DevType", "OrgSize", "Industry", "JobSat", "Country", "AISelect", "AISent",
    "AIComplex", "AIAcc", "AIAgents", "AIModelsHaveWorkedWith",
]

# --------------------------------------------------------------------------
# Tables de correspondance (identiques pour les deux années)
# --------------------------------------------------------------------------
ROLE_GROUPS = {
    "Developer, full-stack": "Dév. full-stack",
    "Developer, back-end": "Dév. back-end",
    "Developer, front-end": "Dév. front / mobile",
    "Developer, mobile": "Dév. front / mobile",
    "Developer, desktop or enterprise applications": "Dév. applicatif / embarqué",
    "Developer, embedded applications or devices": "Dév. applicatif / embarqué",
    "Developer, game or graphics": "Dév. applicatif / embarqué",
    "Developer, QA or test": "Dév. applicatif / embarqué",
    "Software engineer": "Dév. applicatif / embarqué",  # libellé apparu en 2026
    "Architect, software or solutions": "Architecture / DevOps / Cloud",
    "DevOps engineer or professional": "Architecture / DevOps / Cloud",
    "Cloud infrastructure engineer": "Architecture / DevOps / Cloud",
    "Site reliability engineer": "Architecture / DevOps / Cloud",
    "Platform engineer": "Architecture / DevOps / Cloud",
    "System administrator": "Architecture / DevOps / Cloud",
    "AI/ML engineer": "Data / IA",
    "Data engineer": "Data / IA",
    "Data scientist": "Data / IA",
    "Data or business analyst": "Data / IA",
    "Applied scientist": "Data / IA",
    "Developer, AI apps or physical AI": "Data / IA",
    "Engineering manager": "Management",
    "Senior executive (C-suite, VP, etc.)": "Management",
    "Project manager": "Management",
    "Product manager": "Management",
    "Founder, technology or otherwise": "Management",
    "Founder or entrepreneur": "Management",
}
ROLE_ORDER = [
    "Dév. full-stack", "Dév. back-end", "Dév. front / mobile", "Dév. applicatif / embarqué",
    "Architecture / DevOps / Cloud", "Data / IA", "Management", "Autres rôles",
]

EXP_BINS = [0, 2, 5, 10, 20, np.inf]
EXP_LABELS = ["0-2 ans", "3-5 ans", "6-10 ans", "11-20 ans", "Plus de 20 ans"]

ORG_GROUPS = {
    "Just me - I am a freelancer, sole proprietor, etc.": "Indépendant",
    "Less than 20 employees": "Moins de 100",
    "20 to 99 employees": "Moins de 100",
    "100 to 499 employees": "100 à 999",
    "500 to 999 employees": "100 à 999",
    "1,000 to 4,999 employees": "1 000 à 9 999",
    "5,000 to 9,999 employees": "1 000 à 9 999",
    "10,000 or more employees": "10 000 et plus",
}
ORG_ORDER = ["Indépendant", "Moins de 100", "100 à 999", "1 000 à 9 999", "10 000 et plus"]

# ICorPM : 4 modalités en 2026, 2 en 2025 -> regroupement en 2 modalités
IC_PM = {
    "Individual contributor": "Contributeur individuel",
    "Individual contributor in a senior or staff-level role": "Contributeur individuel",
    "People manager": "Manager",
    "Both people manager and individual contributor": "Manager",
}

# Attitude envers l'IA : libellés différents selon l'année -> 3 modalités communes
SENTIMENT_3 = {
    # 2026
    "Very favorable": "Favorable", "Somewhat favorable": "Favorable",
    "Neutral": "Neutre", "Somewhat unfavorable": "Défavorable",
    "Very unfavorable": "Défavorable",
    # 2025
    "Favorable": "Favorable", "Indifferent": "Neutre",
    "Unfavorable": "Défavorable",
    # "Not sure" (2026) et "Unsure" (2025) -> exclus (NaN)
}
SENTIMENT_ORDER = ["Favorable", "Neutre", "Défavorable"]

# Fournisseurs de modèles : 2025 listait des modèles, 2026 des fournisseurs
MODEL_TO_VENDOR_2025 = {
    "openAI GPT (chatbot models)": "OpenAI",
    "openAI Reasoning models": "OpenAI",
    "openAI Image generating models": "OpenAI",
    "Anthropic: Claude Sonnet": "Anthropic",
    "Gemini (Flash general purpose models)": "Google AI",
    "Gemini (Pro Reasoning models)": "Google AI",
    "DeepSeek (R- Reasoning models)": "DeepSeek",
    "DeepSeek (V- General purpose models)": "DeepSeek",
    "Meta Llama (all models)": "Meta AI",
    "X Grok models": "xAI",
    "Mistral AI models": "Mistral AI",
    "Alibaba Cloud Qwen models": "Alibaba Qwen",
    "Microsoft Phi-4 models": "Microsoft",
    "Cohere: Command A": "Cohere",
    "Reka (Flash 3 or other Reka models)": "Reka",
    # Perplexity Sonar et Amazon Titan : pas d'équivalent en 2026 -> exclus
}
COMPARABLE_VENDORS = [
    "OpenAI", "Anthropic", "Google AI", "Mistral AI", "DeepSeek", "Meta AI",
    "Microsoft", "xAI", "Alibaba Qwen",
]

NO_AI_2026 = "I don’t use AI tools"


# --------------------------------------------------------------------------
# Fonctions de construction
# --------------------------------------------------------------------------
def _common(df: pd.DataFrame, role_col: str) -> pd.DataFrame:
    out = df.copy()
    out["working"] = out["Employment"].isin(WORKING_STATUSES)
    out["role_group"] = out[role_col].map(ROLE_GROUPS).fillna("Autres rôles")
    out.loc[out[role_col].isna(), "role_group"] = np.nan
    out["exp_band"] = pd.cut(out["WorkExp"], bins=EXP_BINS, labels=EXP_LABELS).astype("object")
    out["org_band"] = out["OrgSize"].map(ORG_GROUPS)
    out["ic_pm"] = out["ICorPM"].map(IC_PM)
    out["job_sat"] = pd.to_numeric(out["JobSat"], errors="coerce")
    return out


def build_2026(raw: pd.DataFrame) -> pd.DataFrame:
    out = _common(raw, "Role")
    out["year"] = 2026
    out["uses_ai"] = np.where(out["AISelect"].isna(), np.nan, out["AISelect"] != NO_AI_2026)
    out["ai_sentiment3"] = out["AISentiment"].map(SENTIMENT_3)
    out["ai_complex"] = out["AIComplex"]
    out["llm_vendors"] = out["LLMHaveWorkedWith"]
    out["work_setting"] = out["WorkSetting"]
    return out


def build_2025(raw: pd.DataFrame) -> pd.DataFrame:
    out = _common(raw, "DevType")
    out["year"] = 2025
    sel = out["AISelect"]
    out["uses_ai"] = np.where(sel.isna(), np.nan, sel.str.startswith("Yes", na=False))
    out["ai_sentiment3"] = out["AISent"].map(SENTIMENT_3)
    out["ai_complex"] = out["AIComplex"]
    out["llm_vendors"] = (
        out["AIModelsHaveWorkedWith"].str.split(";")
        .apply(lambda xs: ";".join(sorted({MODEL_TO_VENDOR_2025[x] for x in xs
                                           if x in MODEL_TO_VENDOR_2025}))
               if isinstance(xs, list) else np.nan)
        .replace("", np.nan)
    )
    out["work_setting"] = out["RemoteWork"]
    return out


def load_year(year: int) -> pd.DataFrame:
    """Charge une année et ajoute les colonnes harmonisées (tous pays)."""
    if year == 2026:
        return build_2026(load_survey(2026, COLUMNS_2026))
    if year == 2025:
        return build_2025(load_survey(2025, COLUMNS_2025))
    raise ValueError(year)


def select(df: pd.DataFrame, scope: str = "France", working_only: bool = True,
           filters: dict | None = None) -> pd.DataFrame:
    """Restreint une table à la population étudiée.

    scope : 'France' ou 'Monde' (tous pays, utilisé comme point de repère).
    filters : {colonne harmonisée: [valeurs gardées]} ; une liste vide = pas de filtre.
    """
    mask = pd.Series(True, index=df.index)
    if scope == "France":
        mask &= df["Country"].eq(COUNTRY)
    if working_only:
        mask &= df["working"]
    for col, values in (filters or {}).items():
        if values:
            mask &= df[col].isin(values)
    return df.loc[mask]


def describe_filters(filters: dict | None) -> str:
    """Texte lisible des filtres actifs, pour la légende de population."""
    names = {"role_group": "rôle", "exp_band": "expérience", "org_band": "taille d'entreprise",
             "ic_pm": "position", "uses_ai": "usage de l'IA"}
    parts = [f"{names.get(c, c)} : {', '.join(map(str, v))}" for c, v in (filters or {}).items() if v]
    return " ; ".join(parts)
