# Cadrage du projet

## Thème et sponsor

- **Thème :** IA
- **Sponsor :** le département innovation / delivery d'une **ESN française** (entreprise de services du
  numérique) qui équipe ses développeurs d'assistants de code IA et veut décider comment encadrer ce
  déploiement.
- **Décision que l'application doit éclairer :** faut-il seulement distribuer des licences, ou
  accompagner le déploiement (outils approuvés, consignes, formation à la vérification) ?

## Message du tableau de bord principal

> Les développeurs répondants en France ont adopté l'assistant de code au quotidien, mais ils ne lui font
> confiance que sous contrôle : équiper les équipes ne suffit pas, il faut organiser la vérification.

Chiffres qui portent le message (France 2026, en emploi ou indépendants) :

| Indicateur | Valeur | Base (n) |
|---|---|---|
| Utilisent au moins un outil d'IA au travail | 78 % | 535 |
| Utilisent un assistant de code tous les jours (parmi ses utilisateurs) | 72 % | 335 |
| Lui confient aussi des décisions de travail importantes | 6 % | 412 |
| Ne lui font confiance que lorsqu'ils peuvent vérifier facilement | 48 % | 412 |
| Ont perdu du temps à cause de code plausible mais faux | 69 % | 412 |
| Usage de l'IA laissé à l'initiative de chacun dans leur organisation | 31 % | 490 |

## Les cinq axes

| # | Axe | Question | Variables principales (2026) | Comparaison 2025 | Responsable |
|---|---|---|---|---|---|
| 1 | Adoption | Qui utilise l'IA au travail, quels outils, avec quelle intensité ? | `AISelect`, `AIFreq_1..4`, `AIDaily`, `LearnAI` | `uses_ai` | Illan Seghir |
| 2 | Outils | Quels assistants et fournisseurs sont utilisés, souhaités, conservés ? | `AICodeAgent*`, `LLM*` | `llm_vendors` | Johan Lin |
| 3 | Confiance et qualité | Jusqu'où fait-on confiance à l'IA, et que coûtent ses erreurs ? | `AITrust`, `AIComplex`, `Disruption`, `AIWorkNext` | `ai_complex` | Maxime Curie |
| 4 | Organisation | Comment les entreprises encadrent-elles l'IA ? | `AIUse`, `AITry`, `AIAdopt`, `AIToken` | — | Alexis Hubert |
| 5 | Expérience développeur | Comment les développeurs vivent-ils l'IA ? | `AISentiment`, `AIImpact_*`, `AISat_*`, `AIWorkCurrentlyUse`, `AIAvoid`, `JobSat` | `ai_sentiment3` | Thomas Ponchel |

Chaque axe offre au lecteur ses propres filtres et vues (onglets, regroupement au choix, outil au
choix, nombre d'éléments affichés) en plus des filtres communs de la barre latérale.

## Maquette

```
┌──────────────────────┬──────────────────────────────────────────────────────────────┐
│ Accueil              │  Assistants de code : adoptés, mais sous contrôle             │
│ 1 Adoption           │  [ Message pour le sponsor ]                                  │
│ 2 Outils             │                                                               │
│ 3 Confiance          │  [ 78 % ]   [ 72 % ]    [ 6 % ]     [ 69 % ]                  │
│ 4 Organisation       │  IA au      Assistant   Confiance   Code plausible            │
│ 5 Expérience         │  travail    quotidien   totale      mais faux                 │
│──────────────────────│  n = …      n = …       n = …       n = …                     │
│ Population étudiée   │                                                               │
│  Rôle         [Tous] │  ┌ Profil de confiance ─────────┐  ┌ Ce que cela implique ┐   │
│  Expérience   [Tous] │  │ ███ France  ░░░ tous pays    │  │ 1. …                 │   │
│  Taille entr. [Tous] │  │ …                            │  │ 2. …                 │   │
│  Position     [Tous] │  └ Population : … n = …  ───────┘  │ 3. …                 │   │
│ Comparaison          │                                     └──────────────────────┘   │
│  [ ] 2025            │  (option) Évolution 2025 → 2026 de l'usage de l'IA             │
│  [x] tous pays       │                                                               │
└──────────────────────┴──────────────────────────────────────────────────────────────┘
```

## Choix de population

- **France** : sponsor du marché français. La référence « tous pays » ne sert que de point de repère.
- **En emploi ou indépendants** : le sponsor s'intéresse aux développeurs en activité ; les étudiants,
  retraités et sans-emploi sont exclus.
- **Pas de pondération** : l'enquête n'en fournit pas ; on décrit les répondants, on n'extrapole pas.
- **Seuil de 30 répondants** en dessous duquel aucun pourcentage n'est affiché.
