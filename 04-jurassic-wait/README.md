# Jurassic Wait

Prédiction des temps d'attente de trois attractions (T-Rex Escape, Raptor River, Jurassic Safari).
Ce dépôt contient le pipeline de données (`model_pipeline/`), MongoDB, l'API FastAPI (`backend/`) et le frontend React (`frontend/`).

## Structure

```
04-jurassic-wait/
├── docker-compose.yml        # stack : frontend (Nginx), backend (FastAPI), mongo
├── .env.example              # variables attendues (copier vers .env)
├── model_pipeline/
│   ├── data/raw/*.csv        # 3 historiques bruts (ne pas modifier)
│   ├── data/dictionnaire_donnees.md
│   ├── notebook_pipeline.ipynb
│   └── requirements.txt
├── backend/                  # API FastAPI (main.py), modèle (assets/), tests/
└── frontend/                 # React + Vite + Tailwind CSS (src/, .env.example)
```

## Prérequis

- Git
- Python 3.11+ (testé avec 3.13)
- Docker avec Docker Compose v2
- VS Code avec les extensions Python et Jupyter (ou JupyterLab)

## Installation

Depuis `04-jurassic-wait/` :

```bash
# 1. Variables d'environnement
cp .env.example .env

# 2. Environnement Python
cd model_pipeline
python -m venv .venv
source .venv/bin/activate          # Windows : .venv\Scripts\activate
python -m pip install -r requirements.txt
python -m pip check
python -m ipykernel install --user --name jurassic-wait --display-name "Python (jurassic-wait)"
cd ..

# 3. MongoDB seul (suffisant pour l'ETL du notebook)
docker compose up -d mongo
docker compose ps
```

MongoDB écoute sur `127.0.0.1:27017` uniquement (non exposé sur le réseau) et ses données sont stockées dans le volume Docker `mongo_data`.
Pour l'arrêter : `docker compose down` (les données sont conservées ; `docker compose down -v` les supprime).

## Ouvrir le notebook

Ouvrir `model_pipeline/notebook_pipeline.ipynb`, choisir le noyau **Python (jurassic-wait)** (ou l'interpréteur `model_pipeline/.venv`), puis exécuter toutes les cellules : elles affichent les versions des bibliothèques et `Connexion MongoDB : OK`.

## API et journal des prédictions

```bash
python -m venv backend/.venv
source backend/.venv/bin/activate          # Windows : backend\.venv\Scripts\activate
python -m pip install -r backend/requirements.txt
docker compose up -d mongo
uvicorn backend.main:app --reload          # depuis 04-jurassic-wait/
python -m pytest                           # tests (MongoDB non requis)
```

Une fois lancée, l'API est sur http://127.0.0.1:8000 et sa documentation interactive sur http://127.0.0.1:8000/docs.

`GET /health` renvoie `{"status": "ok", "model_version": ...}` quand le modèle est chargé, et **503** (jamais « ok ») s'il n'a pas pu l'être ; dans ce cas `/predict` renvoie aussi 503, avec un message générique sans trace technique.

`POST /predict` reçoit `day_of_week`, `hour` (9-20), `weather` (Sunny, Cloudy, Rainy, Storm) et `is_school_holiday` (0/1) (tout autre champ ou valeur hors contrat donne **422**), et renvoie `predictions` (une estimation en minutes par attraction), `model_name` et `model_version`. Le modèle est chargé une seule fois au démarrage.

**Journal.** Chaque réponse 200 écrit un document dans `jurassic_park.prediction_logs` (collection distincte de `historical_waits`) : `input`, `predictions`, `model_name`, `model_version` et `timestamp_utc` (date BSON, UTC). Les mêmes valeurs que la réponse HTTP sont stockées ; ni IP, ni en-têtes, ni identité. Une requête invalide (422) n'est pas journalisée. La connexion se configure par `MONGO_URI` (`127.0.0.1` en local, `mongo` dans le réseau Docker).

**Panne de MongoDB.** Si l'écriture du journal échoue, l'API renvoie **503** avec un message générique et aucune prédiction (pas de fausse réussite). Le détail technique n'est écrit que dans les logs du serveur ; la chaîne de connexion n'est jamais renvoyée au client. Dès que MongoDB revient, les requêtes suivantes fonctionnent à nouveau.

**Ce que les logs permettent / ne permettent pas.** Ils tracent qui a demandé quoi (conditions), quand, avec quel modèle et quelle version, et quelles estimations ont été données (volume, répartition des conditions, dérive des demandes, comparaison de versions). Ils ne contiennent pas les temps d'attente réellement observés : sans cette valeur observée après la prédiction, on ne peut pas calculer une MAE de production ni savoir si les estimations étaient justes.

## Frontend (React, Vite, Tailwind CSS)

Prérequis : Node.js 20 ou plus. Le frontend appelle seulement `POST /predict` : il n'accède ni à MongoDB, ni au modèle, et ne calcule aucune prédiction.

```bash
# 1. MongoDB et API (depuis 04-jurassic-wait/)
docker compose up -d mongo
uvicorn backend.main:app --reload          # http://127.0.0.1:8000

# 2. Frontend (autre terminal)
cd frontend
npm ci
npm run dev                                # http://localhost:5173
npm run build                              # build de production dans frontend/dist
```

Ouvrir http://localhost:5173, choisir le jour, l'heure (9 à 20 h), la météo et les vacances scolaires, puis cliquer sur « Estimer les temps d'attente » : une requête `POST /predict` part et les trois estimations reçues s'affichent, associées à leur `attraction_id`. Les libellés sont en français, mais les valeurs envoyées sont celles du contrat (`Saturday`, `Sunny`, `1`...). En cas d'erreur (API arrêtée, 422, 503), un message s'affiche, les anciennes estimations disparaissent et le bouton permet de réessayer.

**Configuration.** L'URL de l'API se règle avec `VITE_API_URL` (voir `frontend/.env.example`, à copier vers `frontend/.env` pour la changer) ; par défaut `http://127.0.0.1:8000`. Les variables `VITE_*` sont publiques (visibles dans le navigateur) : n'y mettre aucun secret. Cette URL est celle vue par le **navigateur** : jamais un nom de service Docker comme `mongo` ou `backend`.

**CORS.** Le backend n'autorise que des origines explicites, jamais `*` : par défaut `http://localhost:5173` et `http://127.0.0.1:5173`. Pour un autre déploiement, définir `CORS_ORIGINS` (liste séparée par des virgules, voir `.env.example`). Une origine refusée se corrige dans cette variable, pas en désactivant la sécurité du navigateur.

Dans la stack Docker (section suivante), le frontend est servi par Nginx et appelle l'API via `/api`.

## Préparation initiale (installation neuve)

La stack Docker **ne lance ni l'ETL ni l'entraînement** : elle utilise l'artefact déjà entraîné `backend/assets/jurassic_model.joblib` (versionné dans le dépôt) et une base MongoDB déjà remplie. Sur une installation neuve :

1. `docker compose up -d mongo`, puis exécuter `model_pipeline/notebook_pipeline.ipynb` (noyau du `.venv` de `model_pipeline/`) : le notebook charge les trois historiques dans `jurassic_park.historical_waits` (26 280 documents, chargement idempotent) et exporte l'artefact `backend/assets/jurassic_model.joblib`.
2. Vérifier que le fichier existe : `ls backend/assets/jurassic_model.joblib`. L'image backend doit être reconstruite si l'artefact change.

Le volume Docker `mongo_data` conserve ensuite `historical_waits` et `prediction_logs`.

## Stack Docker complète

Depuis `04-jurassic-wait/` (Docker et Docker Compose v2 suffisent, sans Python, Node.js ni MongoDB installés sur l'hôte) :

```bash
docker compose config --quiet
docker compose up --build -d
docker compose ps                  # les trois services doivent être "healthy"
docker compose logs --tail=50 backend
```

| Service | Rôle | Accès |
|---|---|---|
| `frontend` | build Vite servi par Nginx (sans privilèges) ; proxy `/api/` vers le backend | http://localhost:8088 (`FRONTEND_PORT` pour changer) |
| `backend` | FastAPI + pipeline Joblib chargé au démarrage | réseau Compose uniquement, via `/api` |
| `mongo` | MongoDB 8, volume `mongo_data` | `127.0.0.1:27017` (poste local uniquement) |

- Le navigateur n'appelle que `http://localhost:8088/api/...` : Nginx retire le préfixe `/api` (`/api/predict` devient `/predict`). Aucun nom interne (`backend`, `mongo`) n'est utilisé côté navigateur.
- Le backend joint MongoDB par le réseau Compose (`MONGO_URI=mongodb://mongo:27017`, défini dans `docker-compose.yml`, sans secret) ; la base n'est pas exposée au réseau.
- Contrôles de santé : `mongo` (ping), `backend` (`GET /health`, prêt quand le modèle est chargé) et `frontend`. `backend` attend que `mongo` soit sain, et `frontend` que `backend` le soit.
- Arrêt : `docker compose down` conserve les données. **N'utilisez pas `down -v`** : il supprime le volume.
- Sous Windows, lancer `docker compose up --build` depuis PowerShell si Git Bash affiche `failed to execute bake`.

## Recette de bout en bout

Stack lancée (`docker compose up --build -d`), puis :

| # | Action | Résultat attendu (constaté) |
|---|---|---|
| 1 | Ouvrir http://localhost:8088 | Interface React avec T-Rex Escape, Raptor River et Jurassic Safari |
| 2 | `curl http://localhost:8088/api/health` | `200` : `{"status":"ok","model_version":"random-forest-v1-..."}` |
| 3 | Soumettre le formulaire (samedi, 14 h, ensoleillé, vacances) | Requête `POST http://localhost:8088/api/predict` ; 3 cartes en minutes, identiques à la réponse JSON (associées par `attraction_id`) |
| 4 | Compter les logs avant/après (voir ci-dessous) | **+1** document dans `jurassic_park.prediction_logs` |
| 5 | `curl -X POST http://localhost:8088/api/predict -H "Content-Type: application/json" -d '{"day_of_week":"Saturday","hour":99,"weather":"Sunny","is_school_holiday":1}'`, puis un corps `{"hour":14}` | `422` dans les deux cas, **0** nouveau document |
| 6 | `docker compose stop mongo`, puis soumettre une demande valide | `503`, message « Service temporairement indisponible… » dans l'interface, sans secret ni fausse estimation ; `/api/health` reste `200` (il ne porte que sur le modèle) |
| 7 | `docker compose start mongo`, attendre `healthy`, soumettre de nouveau | Prédiction affichée et journalisée (+1) |
| 8 | `docker compose down` puis `docker compose up -d` | `historical_waits` et `prediction_logs` inchangés (volume conservé) |

Compter les documents :

```bash
docker compose exec -T mongo mongosh --quiet --eval "const d=db.getSiblingDB('jurassic_park'); print('historical_waits='+d.historical_waits.countDocuments({})+' prediction_logs='+d.prediction_logs.countDocuments({}))"
```

Recette réalisée sur Windows (Docker Desktop) : les huit étapes ci-dessus ont été vérifiées dans Chrome, avec 26 280 documents `historical_waits` avant et après redémarrage.

## Intégration continue

`.github/workflows/ci.yml` (à la racine du dépôt, seul emplacement lu par GitHub) s'exécute sur les Pull Requests vers `develop`, `preprod` et `main` qui touchent `04-jurassic-wait/` :

- **Tests backend** : `python -m pytest` (Python 3.13). MongoDB est simulé par une collection factice et le test utilise l'artefact versionné : aucun service ni secret n'est requis.
- **Build frontend** : `npm ci` puis `npm run build` (Node 22).
- **Compose** : `docker compose config --quiet`.

Le résultat s'affiche dans les « Checks » de la Pull Request. La CI n'a été vérifiée qu'en local (mêmes commandes) : son exécution réelle se constate en ouvrant une Pull Request.

## Workflow Git

| Branche | Rôle |
|---|---|
| `main` | Production : code stable et livré. Jamais de commit direct. |
| `preprod` | Recette : validation avant mise en production. Reçoit `develop`. |
| `develop` | Intégration : reçoit les branches `feature/*` via Pull Request. |
| `feature/*` | Une branche par tâche, créée depuis `develop`. |

Flux : `feature/*` → `develop` → `preprod` → `main`. Pour l'instant seul `feature/*` → `develop` est utilisé.

```bash
git switch develop
git switch -c feature/ma-tache
# ... commits ...
git push -u origin feature/ma-tache   # puis ouvrir une PR vers develop
```
