"""Paramètres communs : population étudiée, seuil d'affichage, sources des données."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "data" / "raw"

COUNTRY = "France"
# Libellés identiques en 2025 et 2026 (question à choix unique les deux années)
WORKING_STATUSES = ["Employed", "Independent contractor, freelancer, or self-employed"]

# En dessous de MIN_N répondants à une question, aucun pourcentage n'est affiché
MIN_N = 30

POPULATION_LABEL = "répondants volontaires résidant en France, en emploi ou indépendants"
SURVEY_CAVEAT = (
    "Les répondants sont des volontaires ayant répondu à une enquête en ligne. Les pourcentages "
    "décrivent ces répondants, jamais l'ensemble des développeurs en France."
)

# Les CSV sont stockés en Git LFS : l'URL « media » sert le fichier, l'URL « raw » un simple pointeur
_ARCHIVE = "https://media.githubusercontent.com/media/StackExchange/Survey/main/packages/archive"
SOURCES = {
    2026: {"survey": f"{_ARCHIVE}/2026/survey_results_public.csv",
           "schema": f"{_ARCHIVE}/2026/survey_results_schema.csv"},
    2025: {"survey": f"{_ARCHIVE}/2025/results.csv",
           "schema": f"{_ARCHIVE}/2025/schema.csv"},
}
