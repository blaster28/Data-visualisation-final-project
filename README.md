# Assistants de code : adoptés, mais sous contrôle

Application Streamlit d'analyse du **Stack Overflow Developer Survey 2026** (avec comparaison 2025 en option),
réalisée pour un sponsor du marché français : **une ESN (entreprise de services du numérique) qui équipe
ses développeurs d'assistants de code IA**.

- **Thème :** IA
- **Population :** répondants volontaires résidant en France, en emploi ou indépendants (n = 661 en 2026, 1 190 en 2025)
- **Message du tableau de bord :** les développeurs répondants en France ont adopté l'assistant de code au quotidien,
  mais ne lui font confiance que sous contrôle. Équiper les équipes ne suffit pas, il faut organiser la vérification.

> Les répondants sont des volontaires ayant répondu à une enquête en ligne. Les pourcentages décrivent
> ces répondants, jamais l'ensemble des développeurs en France.

## Lancer l'application (depuis un clone neuf)

Python 3.10 ou plus récent.

```bash
git clone https://github.com/blaster28/Data-visualisation-final-project.git && cd Data-visualisation-final-project
python -m venv .venv
source .venv/bin/activate            # Windows : .venv\Scripts\activate
pip install -r requirements.txt
python scripts/download_data.py      # ~260 Mo, télécharge 2026 et 2025 dans data/raw/
streamlit run app/Accueil.py
```

Si vous sautez l'étape de téléchargement, l'application télécharge les fichiers au premier lancement.
Les données ne sont **jamais** versionnées (`data/` est dans `.gitignore`).

Tests : `pytest`

## Contenu de l'application

| Page | Question | Responsable |
|---|---|---|
| Accueil | Message pour le sponsor : 4 chiffres clés, profil de confiance, recommandations | Groupe |
| 1 · Adoption | Qui utilise l'IA au travail, quels outils, avec quelle intensité ? | Illan Seghir |
| 2 · Outils | Quels assistants et fournisseurs de modèles sont utilisés, souhaités, conservés ? | Johan Lin |
| 3 · Confiance | Jusqu'où fait-on confiance à l'IA, et que coûtent ses erreurs ? | Maxime Curie |
| 4 · Organisation | Comment les entreprises encadrent-elles l'IA ? | Alexis Hubert |
| 5 · Expérience | Comment les développeurs vivent-ils l'IA au quotidien ? | Thomas Ponchel |

Dans la barre latérale, des filtres communs (rôle, expérience, taille d'entreprise, position) s'appliquent
à toutes les pages et sont conservés d'une page à l'autre. Deux interrupteurs ajoutent la référence
« tous pays » et la comparaison avec 2025, uniquement sur les variables harmonisées.

Sous **chaque figure**, une légende indique la population (qui, filtres), l'année et le nombre de
répondants ayant répondu à la question. En dessous de 30 répondants, aucun pourcentage n'est affiché.

## Documentation

- [`ARCHITECTURE.md`](ARCHITECTURE.md) : fonctionnalités, fichiers et fonctions, flux de données, cache, session
- [`docs/CADRAGE.md`](docs/CADRAGE.md) : sponsor, message, cinq axes et maquette
- [`docs/HARMONISATION.md`](docs/HARMONISATION.md) : correspondance des questions et réponses 2025 ↔ 2026
- [`docs/GIT_WORKFLOW.md`](docs/GIT_WORKFLOW.md) : organisation du dépôt et des branches
- [`notebooks/01_exploration.ipynb`](notebooks/01_exploration.ipynb) : exploration commune des données

## Sources

- Données : [StackExchange/Survey](https://github.com/StackExchange/Survey), dossiers `packages/archive/2026` et `packages/archive/2025`
- Résultats officiels : [survey.stackoverflow.co/2026](https://survey.stackoverflow.co/2026) et [survey.stackoverflow.co/2025](https://survey.stackoverflow.co/2025)

## Équipe

| Membre | Axe | Branche |
|---|---|---|
| Illan Seghir | 1 · Adoption | `feature/adoption` |
| Johan Lin | 2 · Outils | `feature/outils` |
| Maxime Curie | 3 · Confiance | `feature/confiance` |
| Alexis Hubert | 4 · Organisation | `feature/organisation` |
| Thomas Ponchel | 5 · Expérience | `feature/experience` |
