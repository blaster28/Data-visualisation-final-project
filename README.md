# Coding assistants: adopted, but kept under control

Streamlit analytics app built on the **Stack Overflow Developer Survey 2026** (with an optional comparison
with 2025), designed for a sponsor of the French market: **an IT services company (ESN) that equips its
developers with AI coding assistants**.

- **Theme:** AI
- **Population:** volunteer respondents living in France, employed or self-employed (n = 661 in 2026, 1,190 in 2025)
- **Main dashboard message:** developers who responded in France have adopted coding assistants for daily use,
  but only trust them under control. Equipping teams is not enough: verification has to be organised.

> Respondents are volunteers who answered an online survey. Percentages describe these respondents,
> never all developers in France.

## Run the app (from a fresh clone)

Python 3.10 or later.

```bash
git clone https://github.com/blaster28/Data-visualisation-final-project.git
cd Data-visualisation-final-project
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python scripts/download_data.py      # ~260 MB, downloads 2026 and 2025 into data/raw/
streamlit run app/Accueil.py
```

If you skip the download step, the app downloads the files on first launch.
The data is **never** committed (`data/` is listed in `.gitignore`).

Tests: `pytest`

## What the app contains

| Page | Question | Owner |
|---|---|---|
| Home (`Accueil`) | Message for the sponsor: 4 key figures, trust profile, recommendations | Group |
| 1 · Adoption | Who uses AI at work, which tools, how intensively? | Illan Seghir |
| 2 · Tools (`Outils`) | Which coding assistants and model vendors are used, wanted, kept? | Johan Lin |
| 3 · Trust (`Confiance`) | How far do respondents trust AI, and what do its errors cost? | Maxime Curie |
| 4 · Organisation | How do companies frame the use of AI? | Alexis Hubert |
| 5 · Experience | How do developers experience AI day to day? | Thomas Ponchel |

In the sidebar, shared filters (role, experience, company size, position) apply to every page and are
kept when moving from one page to another. Two toggles add the "all countries" reference and the
comparison with 2025, only on harmonised variables.

The app is available in **French and English**: the `Langue / Language` selector at the top of the
sidebar switches every page (navigation, filters, charts, captions) and is kept from one page to another.
French is the source language; English texts live in `src/soai/i18n.py`.

Under **every figure**, a caption states the population (who, filters), the year and the number of
respondents who answered the question. Below 30 respondents, no percentage is shown.

## Documentation

- [`ARCHITECTURE.md`](ARCHITECTURE.md): features, files and functions, data flow, cache, session data
- [`docs/CADRAGE.md`](docs/CADRAGE.md): sponsor, message, five axes and mockup
- [`docs/HARMONISATION.md`](docs/HARMONISATION.md): mapping of questions and answers between 2025 and 2026
- [`docs/GIT_WORKFLOW.md`](docs/GIT_WORKFLOW.md): repository and branch organisation
- [`notebooks/01_exploration.ipynb`](notebooks/01_exploration.ipynb): shared exploration of the data

## Sources

- Data: [StackExchange/Survey](https://github.com/StackExchange/Survey), folders `packages/archive/2026` and `packages/archive/2025`
- Official results: [survey.stackoverflow.co/2026](https://survey.stackoverflow.co/2026) and [survey.stackoverflow.co/2025](https://survey.stackoverflow.co/2025)

## Team

| Member | Axis | Branch |
|---|---|---|
| Illan Seghir | 1 · Adoption | `feature/adoption` |
| Johan Lin | 2 · Tools | `feature/outils` |
| Maxime Curie | 3 · Trust | `feature/confiance` |
| Alexis Hubert | 4 · Organisation | `feature/organisation` |
| Thomas Ponchel | 5 · Experience | `feature/experience` |
