# Organisation du dépôt Git

L'historique du dépôt est lu pour la notation : il doit montrer **qui a fait quoi**, étape par étape.
Chaque membre commite lui-même son travail, sous son propre compte GitHub.

## Une branche par membre

Chaque membre travaille sur **sa** branche, qui contient sa partie du tronc commun **et** son axe.
Les fichiers des cinq branches sont tous différents : aucune fusion ne crée de conflit.

| Branche | Membre | Partie du tronc commun | Axe |
|---|---|---|---|
| `main` | Johan Lin | `README.md`, `.gitignore`, `requirements.txt`, `pyproject.toml`, `.streamlit/config.toml` (premier commit) | — |
| `feature/outils` | Johan Lin | `src/soai/population.py`, `docs/HARMONISATION.md`, `app/ui.py` | `src/soai/axes/tools.py`, `app/pages/2_Outils.py`, `tests/test_axis2_tools.py` |
| `feature/chargement`, puis `feature/adoption` | Illan Seghir | `src/soai/__init__.py`, `src/soai/config.py`, `src/soai/loading.py`, `scripts/download_data.py` | `src/soai/axes/adoption.py`, `app/pages/1_Adoption.py`, `tests/test_axis1_adoption.py` |
| `feature/confiance` | Maxime Curie | `src/soai/analysis.py`, `tests/test_analysis.py` | `src/soai/axes/trust.py`, `app/pages/3_Confiance.py`, `tests/test_axis3_trust.py` |
| `feature/organisation` | Alexis Hubert | `ARCHITECTURE.md`, `docs/CADRAGE.md`, `docs/GIT_WORKFLOW.md`, `notebooks/01_exploration.ipynb` | `src/soai/axes/organisation.py`, `app/pages/4_Organisation.py`, `tests/test_axis4_organisation.py` |
| `feature/experience` | Thomas Ponchel | `src/soai/headline.py`, `app/Accueil.py` | `src/soai/axes/experience.py`, `app/pages/5_Experience.py`, `tests/test_axis5_experience.py` |

Chaque branche contient aussi `src/soai/axes/__init__.py`, identique pour tous (pas de conflit).

L'application ne tourne complètement qu'une fois les cinq branches fusionnées dans `main` : c'est le cas depuis le 1er décembre 2026 (PR #1 à #6).

## Commandes

```bash
# 1. Johan crée le dépôt sur GitHub, invite les membres et le formateur, puis :
git init && git branch -M main
git add README.md .gitignore requirements.txt pyproject.toml .streamlit/config.toml
git commit -m "Initialise le dépôt et l'environnement"
git remote add origin <url> && git push -u origin main

# 2. Chaque membre :
git clone <url> && cd <depot>
git switch -c feature/<axe>
# copier ses fichiers, puis un commit pour le tronc commun et un pour l'axe :
git add <fichiers du tronc commun> && git commit -m "Ajoute ma partie du tronc commun"
git add <fichiers de l'axe> && git commit -m "Ajoute l'axe N"
git push -u origin feature/<axe>
# 3. Pull Request feature/<axe> -> main sur GitHub, relue par un autre membre, puis fusion.
```

## Bonnes pratiques

- Des commits petits et fréquents, avec un message qui dit ce qui change (« Ajoute le filtre par taille
  d'entreprise à l'axe 4 »), plutôt qu'un gros commit final.
- Une Pull Request par axe, relue par un autre membre : la relecture prépare aussi la question
  « expliquez une partie de l'application tirée au hasard ».
- Ne jamais commiter `data/` (déjà dans `.gitignore`).
- GitHub Actions lance `pytest` sur chaque Pull Request. Une PR en rouge ne se fusionne pas :
  Streamlit Community Cloud redéploie `main` automatiquement.
- Avant la soutenance, chacun doit pouvoir expliquer tout le dépôt, pas seulement son axe.
