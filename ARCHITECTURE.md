# Architecture technique

Principe : **l'analyse est séparée de l'interface.**

- `src/soai/` ne contient que du pandas : chargement, population, harmonisation, calculs. Aucun `import streamlit`.
- `app/` ne contient que de l'affichage : widgets, cache, graphiques, légendes de population.

Chaque fonction d'analyse renvoie un objet `Result` (`src/soai/analysis.py`) qui transporte le tableau
calculé **et** la base de calcul (nombre de répondants ayant répondu). C'est ce qui permet d'afficher
la population sous chaque figure sans la recalculer à part.

## Arborescence

```
Data-visualisation-final-project/
├── .github/workflows/tests.yml  # CI : pytest sur chaque PR et chaque push sur main
├── app/                        # Interface Streamlit
│   ├── Accueil.py              # Tableau de bord principal (point d'entrée)
│   ├── ui.py                   # Cache, filtres communs, graphiques, légende de population
│   └── pages/
│       ├── 1_Adoption.py       # Axe 1
│       ├── 2_Outils.py         # Axe 2
│       ├── 3_Confiance.py      # Axe 3
│       ├── 4_Organisation.py   # Axe 4
│       └── 5_Experience.py     # Axe 5
├── src/soai/                   # Analyse (sans Streamlit)
│   ├── config.py               # Sources, chemins, définition de la population, seuil MIN_N
│   ├── loading.py              # Téléchargement et lecture des CSV
│   ├── population.py           # Colonnes harmonisées 2025/2026, sélection de la population
│   ├── analysis.py             # Fonctions de calcul partagées + objet Result
│   ├── headline.py             # Indicateurs du tableau de bord principal
│   ├── i18n.py                 # Traduction français -> anglais de l'interface (dictionnaire EN)
│   └── axes/                   # Une logique par axe (un module par membre)
│       ├── adoption.py  tools.py  trust.py  organisation.py  experience.py
├── scripts/download_data.py    # Téléchargement des données officielles
├── notebooks/                  # Explorations partagées
├── tests/                      # Tests de la logique (pytest)
└── docs/                       # Cadrage, harmonisation, organisation Git
```

## Langue (français / anglais)

Le français est la langue source : les modules d'analyse produisent des libellés français et ne
connaissent pas la langue d'affichage. La traduction se fait au dernier moment, dans `app/` :

- `src/soai/i18n.py` contient le dictionnaire `EN` (texte français -> texte anglais), la traduction
  des notes dynamiques (groupes masqués) et les formats de nombres (`38 %` / `38%`, `1 190` / `1,190`).
  Un texte absent du dictionnaire est affiché tel quel (réponses brutes du questionnaire, déjà en anglais).
- `ui.sidebar()` affiche le sélecteur `Langue / Language` ; le choix est gardé dans
  `st.session_state["p_lang"]`, comme les filtres communs.
- `ui.t()` traduit un texte, `ui.hbar()` et `ui.population_caption()` traduisent les tableaux,
  les légendes et les notes. Les widgets gardent des valeurs françaises (elles servent à filtrer)
  et n'en traduisent que l'affichage avec `format_func=ui.t`.
- `app/Accueil.py` déclare la navigation avec `st.navigation` pour que les titres des pages
  suivent la langue.

Pour ajouter un texte : l'écrire en français dans `_("...")` et ajouter sa traduction dans `EN`.
`tests/test_i18n.py` échoue si une traduction manque.

## Flux des données

```mermaid
flowchart LR
    A[GitHub StackExchange/Survey<br/>CSV 2026 + 2025] -->|scripts/download_data.py<br/>loading.download| B[data/raw/*.csv]
    B -->|loading.load_survey<br/>lecture des seules colonnes utiles| C[DataFrame brut]
    C -->|population.build_2026 / build_2025<br/>colonnes harmonisées| D[Table harmonisée<br/>tous pays]
    D -->|ui.load_year<br/>@st.cache_data| E[(Cache Streamlit)]
    E -->|population.select<br/>France, en emploi + filtres| F[Population filtrée<br/>fr26, fr25, w26]
    F -->|analysis.* / axes.*| G[Result<br/>tableau + base n]
    G -->|ui.hbar + ui.population_caption| H[Figure + légende de population]
```

1. **Téléchargement** (`loading.download`) : depuis `media.githubusercontent.com` (le lien « raw »
   ne renvoie qu'un pointeur Git LFS : `download` refuse un fichier qui commence par l'en-tête d'un
   pointeur). Le fichier est d'abord écrit en `.part`, puis renommé : une coupure ne laisse pas de CSV tronqué.
2. **Lecture** (`loading.load_survey`) : seules les colonnes listées dans `population.COLUMNS_2026`
   et `COLUMNS_2025` sont lues, ce qui accélère le chargement.
3. **Harmonisation** (`population.build_2026`, `build_2025`) : ajout de colonnes en minuscules,
   construites de la même façon les deux années (`role_group`, `exp_band`, `org_band`, `ic_pm`,
   `uses_ai`, `ai_sentiment3`, `ai_complex`, `llm_vendors`, `job_sat`). Détail dans
   [`docs/HARMONISATION.md`](docs/HARMONISATION.md).
4. **Population** (`population.select`) : France + en emploi ou indépendant + filtres de la barre latérale.
   La version « Monde » (tous pays, en emploi) sert de point de repère.
5. **Calcul** (`analysis`, `headline`, `axes/*`) : chaque fonction renvoie un `Result`.
   Les groupes ou questions de moins de `MIN_N = 30` répondants ne sont pas affichés en pourcentage.
6. **Affichage** (`ui.hbar`, `ui.population_caption`) : barres horizontales en %, axe partant de 0,
   et légende « Population, filtres, année, n répondants à la question ».

## Fonctionnalités → fichiers et fonctions

| Fonctionnalité | Interface (`app/`) | Logique (`src/soai/`) |
|---|---|---|
| Téléchargement reproductible | — | `loading.download`, `scripts/download_data.py` |
| Population et filtres communs | `ui.sidebar` | `population.select`, `population.describe_filters` |
| Légende de population sous chaque figure | `ui.population_caption`, `ui.enough` | `analysis.Result.base`, `config.MIN_N` |
| Message et chiffres clés | `Accueil.py` | `headline.kpis`, `headline.trust_profile` |
| Comparaison 2025 (option) | interrupteur `compare_2025` | `analysis.compare_years`, fonctions `*_years` des axes |
| Référence « tous pays » | interrupteur `show_world` | `population.select(scope="Monde")` |
| Axe 1 · Adoption | `pages/1_Adoption.py` | `axes/adoption.py` : `usage_by`, `usage_by_years`, `tool_types`, `frequency`, `daily_share`, `by_work_setting` |
| Axe 2 · Outils | `pages/2_Outils.py` | `axes/tools.py` : `used_vs_wanted`, `retention`, `vendor_years`, `tool_share` |
| Axe 3 · Confiance | `pages/3_Confiance.py` | `axes/trust.py` : `trust_profile`, `trust_by`, `complex_tasks`, `complex_years`, `disruptions`, `verification` |
| Axe 4 · Organisation | `pages/4_Organisation.py` | `axes/organisation.py` : `policy`, `policy_by`, `strategy`, `adoption_criteria`, `governance_actions` |
| Axe 5 · Expérience | `pages/5_Experience.py` | `axes/experience.py` : `sentiment`, `sentiment_years`, `usefulness`, `satisfaction`, `workflow`, `avoid_reasons`, `jobsat_by_usage` |
| Fonctions de calcul communes | — | `analysis.single`, `multi`, `rate`, `contains_rate`, `by_group`, `matrix`, `compare_years` |

## Ce qui est mis en cache

| Élément | Mécanisme | Pourquoi |
|---|---|---|
| Table harmonisée d'une année (tous pays) | `@st.cache_data` sur `ui.load_year(year)` | Lire et harmoniser un CSV de ~120 Mo prend quelques secondes : fait une seule fois par année et par serveur. |
| Fichiers CSV | disque (`data/raw/`) | Téléchargés une seule fois. |

Les filtres et agrégations **ne sont pas** mis en cache : sur quelques centaines à quelques dizaines
de milliers de lignes, ils sont recalculés instantanément à chaque interaction, ce qui évite des
entrées de cache inutiles pour chaque combinaison de filtres.

## Ce qui est gardé dans `st.session_state`

| Clé | Contenu |
|---|---|
| `p_role_group`, `p_exp_band`, `p_org_band`, `p_ic_pm` | Filtres communs choisis (listes) |
| `p_compare_2025`, `p_show_world` | Interrupteurs de comparaison |
| `w_*` | État des widgets de la page en cours |

Streamlit efface l'état d'un widget quand on change de page. Les clés `p_*` survivent au changement
de page et servent de valeur initiale aux widgets `w_*` de la page suivante (`ui._keep`). Les filtres
propres à un axe (onglet, regroupement, outil choisi) restent locaux à la page.

## Règles de rigueur et où elles sont appliquées

1. **Population sous chaque figure** : `ui.population_caption`, appelé après chaque `ui.hbar`.
2. **Harmonisation explicite avant toute comparaison 2025/2026** : seules les colonnes construites dans
   `population.build_*` sont comparées ; règles écrites dans `docs/HARMONISATION.md`.
3. **Répondants volontaires** : `config.SURVEY_CAVEAT`, affiché dans la barre latérale et en bas de l'accueil ;
   les textes parlent de « répondants », jamais de « développeurs français ».

## Tests et déploiement

GitHub Actions lance `pytest` sur chaque Pull Request et chaque push sur `main`
(`.github/workflows/tests.yml`). Les tests portent sur `src/soai/` avec de petits tableaux écrits à la
main : ils ne téléchargent pas les données. Streamlit Community Cloud redéploie `main` à chaque push ;
au premier lancement, l'application télécharge les données (une à deux minutes).
