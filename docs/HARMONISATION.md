# Harmonisation 2025 ↔ 2026

Une comparaison entre 2025 et 2026 n'est affichée que pour les variables ci-dessous. Le code
correspondant se trouve dans `src/soai/population.py` (`build_2025`, `build_2026` et les tables de
correspondance en tête de fichier).

## 1. Population

| | 2025 | 2026 |
|---|---|---|
| Fichier | `packages/archive/2025/results.csv` | `packages/archive/2026/survey_results_public.csv` |
| Pays | `Country == "France"` | `Country == "France"` |
| En emploi | `Employment` ∈ {Employed ; Independent contractor, freelancer, or self-employed} | idem (mêmes libellés) |
| Effectif | 1 190 | 661 |

L'effectif français baisse fortement (1 409 → 794 répondants avant restriction à l'emploi). Une
variation entre années peut donc refléter un changement de **profil des répondants** autant qu'un
changement de pratiques.

## 2. Variables harmonisées

| Variable harmonisée | 2025 | 2026 | Règle |
|---|---|---|---|
| `uses_ai` (utilise l'IA) | `AISelect` : « Do you currently use AI tools in your development process? » ; vrai si la réponse commence par « Yes » | `AISelect` (choix multiple des types d'outils utilisés **au travail**) ; faux si « I don’t use AI tools » | Variable binaire. ⚠️ La question 2025 porte sur le « processus de développement », celle de 2026 sur le « travail » : écart de formulation signalé sous la figure. |
| `ai_sentiment3` (attitude) | `AISent` : Very favorable, Favorable → Favorable ; Indifferent → Neutre ; Unfavorable, Very unfavorable → Défavorable ; Unsure → exclu | `AISentiment` : Very / Somewhat favorable → Favorable ; Neutral → Neutre ; Somewhat / Very unfavorable → Défavorable ; Not sure → exclu | Regroupement en 3 niveaux, car les libellés intermédiaires diffèrent. ⚠️ 2025 : « How favorable is your stance on using AI tools as part of your development workflow? » ; 2026 : « How would you describe your attitude toward using AI tools or agents as part of your work? ». |
| `ai_complex` (tâches complexes) | `AIComplex` | `AIComplex` | Mêmes 6 modalités, mot pour mot : pas de recodage. |
| `llm_vendors` (fournisseurs de modèles) | `AIModelsHaveWorkedWith` liste des **modèles** : regroupés par fournisseur (ex. « openAI GPT », « openAI Reasoning models » → OpenAI ; « Gemini Flash », « Gemini Pro » → Google AI) | `LLMHaveWorkedWith` liste directement des **fournisseurs** | Seuls les fournisseurs présents les deux années sont comparés : OpenAI, Anthropic, Google AI, Mistral AI, DeepSeek, Meta AI, Microsoft, xAI, Alibaba Qwen. Perplexity et Amazon Titan (2025 seulement) sont exclus. ⚠️ 2025 porte sur les LLM utilisés « pour alimenter vos outils ou applications de développement », 2026 sur les fournisseurs des outils d'IA utilisés au travail : tendance à lire avec prudence. |
| `role_group` | `DevType` | `Role` | Même table `ROLE_GROUPS` ; libellés nouveaux en 2026 (« Software engineer », « Site reliability engineer », « Platform engineer »…) rattachés au groupe le plus proche. |
| `exp_band` | `WorkExp` (années) | `WorkExp` | Mêmes tranches : 0-2, 3-5, 6-10, 11-20, plus de 20 ans. |
| `org_band` | `OrgSize` | `OrgSize` | Mêmes libellés, regroupés en 5 tranches ; « I don’t know » → manquant. |
| `ic_pm` | `ICorPM` (2 modalités) | `ICorPM` (4 modalités) | 2026 ramené à 2 modalités : contributeur individuel (y compris senior/staff) / manager (y compris « both »). |
| `job_sat` | `JobSat` (0-10) | `JobSat` (0-10) | Identique. |
| `work_setting` (mode de travail) | `RemoteWork` | `WorkSetting` | Mêmes 5 libellés, mot pour mot : pas de recodage. Sert au filtre et au découpage de l'axe 1. |
| `Age` | `Age` | `Age` | Mêmes libellés ; « Under 18 years old » et « Prefer not to say » sont exclus du découpage de l'axe 1. |

## 3. Bases de calcul : une différence de routage à corriger

En **2026**, les questions d'attitude (`AISentiment`), de tâches complexes (`AIComplex`) et de confiance
(`AITrust`) ne sont posées **qu'aux répondants qui utilisent l'IA** : aucun répondant ayant coché
« I don’t use AI tools » n'y répond (vérifié dans `notebooks/01_exploration.ipynb`).

En **2025**, `AISent` et `AIComplex` sont posées à **tout le monde**, y compris aux non-utilisateurs.

Comparer les deux bases mélangerait des populations différentes. Les comparaisons d'attitude et de
tâches complexes sont donc **restreintes aux utilisateurs d'IA** (`uses_ai == 1`) les deux années
(`experience.sentiment_years`, `trust.complex_years`).

## 4. Variables non comparables (affichées pour 2026 seulement)

| 2026 | 2025 | Raison |
|---|---|---|
| `AITrust` (confiance, 6 modalités sur les usages) | `AIAcc` (confiance dans l'exactitude, échelle de Likert) | Question et échelle différentes. |
| `AIFreq_1..4` (fréquence par type d'outil) | fréquence globale dans `AISelect` | Granularité différente. |
| `AICodeAgent*` (assistants de code) | pas d'équivalent | Question nouvelle en 2026. |
| `AIUse`, `AITry`, `AIAdopt`, `AIToken` (organisation) | pas d'équivalent | Questions nouvelles en 2026. |
| `AIImpact_*`, `AISat_*`, `AIWorkCurrentlyUse` | `AIToolCurrently…` (structure différente) | Listes de tâches non alignées. |
| `Disruption`, `AIWorkNext` | `AIFrustration` (libellés différents) | Modalités non alignées. |

## 5. Comment ajouter une comparaison

1. Vérifier dans les deux schémas (`data/raw/schema_*.csv`) le libellé exact de la question et des réponses.
2. Vérifier qui a reçu la question (routage) dans les deux années.
3. Écrire la correspondance dans `population.py` et la documenter ici, **avant** d'afficher la figure.
