# Jurassic Wait

Prédiction des temps d'attente de trois attractions (T-Rex Escape, Raptor River, Jurassic Safari).
Ce dépôt contient pour l'instant le pipeline de données (`model_pipeline/`) et MongoDB ; `backend/` et `frontend/` seront ajoutés plus tard.

## Structure

```
04-jurassic-wait/
├── docker-compose.yml        # service mongo (seul service pour l'instant)
├── .env.example              # variables attendues (copier vers .env)
├── model_pipeline/
│   ├── data/raw/*.csv        # 3 historiques bruts (ne pas modifier)
│   ├── data/dictionnaire_donnees.md
│   ├── notebook_pipeline.ipynb
│   └── requirements.txt
├── backend/                  # à venir
└── frontend/                 # à venir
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

# 3. MongoDB
docker compose up -d
docker compose ps
```

MongoDB écoute sur `127.0.0.1:27017` uniquement (non exposé sur le réseau) et ses données sont stockées dans le volume Docker `mongo_data`.
Pour l'arrêter : `docker compose down` (les données sont conservées ; `docker compose down -v` les supprime).

## Ouvrir le notebook

Ouvrir `model_pipeline/notebook_pipeline.ipynb`, choisir le noyau **Python (jurassic-wait)** (ou l'interpréteur `model_pipeline/.venv`), puis exécuter toutes les cellules : elles affichent les versions des bibliothèques et `Connexion MongoDB : OK`.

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
