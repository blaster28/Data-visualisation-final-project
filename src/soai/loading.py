"""Téléchargement (au besoin) et lecture des fichiers bruts de l'enquête."""
from __future__ import annotations

import urllib.request
from pathlib import Path

import pandas as pd

from .config import RAW_DIR, SOURCES


def raw_path(year: int, kind: str = "survey") -> Path:
    """data/raw/survey_2026.csv, data/raw/schema_2025.csv, etc."""
    return RAW_DIR / f"{kind}_{year}.csv"


def download(year: int, force: bool = False) -> None:
    """Télécharge le fichier de réponses et le schéma d'une année s'ils sont absents."""
    for kind, url in SOURCES[year].items():
        dest = raw_path(year, kind)
        if dest.exists() and not force:
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        part = dest.with_suffix(".csv.part")  # un téléchargement interrompu ne laisse pas de CSV tronqué
        urllib.request.urlretrieve(url, part)
        if part.read_bytes()[:40].startswith(b"version https://git-lfs"):
            part.unlink()
            raise RuntimeError(f"{url} a renvoyé un pointeur Git LFS au lieu des données.")
        part.replace(dest)


def load_survey(year: int, columns: list[str] | None = None) -> pd.DataFrame:
    """Lit les colonnes demandées (toutes si None) ; télécharge le fichier au premier appel."""
    download(year)
    return pd.read_csv(raw_path(year), usecols=columns, low_memory=False)
