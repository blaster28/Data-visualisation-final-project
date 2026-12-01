"""Télécharge les réponses 2026 et 2025 (~260 Mo) dans data/raw/.

Usage : python scripts/download_data.py [--force]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from soai.loading import download, raw_path  # noqa: E402

for year in (2026, 2025):
    print(f"{year} …", flush=True)
    download(year, force="--force" in sys.argv)
    print(f"  {raw_path(year)}")
print("Terminé.")
