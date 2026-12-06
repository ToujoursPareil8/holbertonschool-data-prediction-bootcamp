# Opération Glitch

Nettoyage du jeu de données `retro_games_corrupted.csv`.

## Prérequis

- Python 3 avec `pip`
- Git pour cloner le dépôt
- Docker avec Docker Compose, uniquement pour lancer MongoDB

## Installation

Toutes les commandes se lancent depuis le dossier `01-operation-glitch`.

```bash
cd 01-operation-glitch
```

Créez l'environnement virtuel, activez-le, puis installez les dépendances.

### Windows (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Si PowerShell bloque le script d'activation, autorisez-le pour la session en cours, puis relancez l'activation :

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
```

### Windows (Git Bash)

```bash
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
```

### Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Ouvrir le notebook

L'environnement virtuel doit être activé.

```bash
jupyter notebook notebooks/01_data_cleaning.ipynb
```

Le notebook s'ouvre dans le navigateur. Si ce n'est pas le cas, copiez dans le navigateur l'adresse `http://localhost:...` affichée dans le terminal. Pour arrêter le serveur, appuyez sur `Ctrl+C` dans le terminal.

Pour utiliser JupyterLab à la place :

```bash
jupyter lab notebooks/01_data_cleaning.ipynb
```

Dans VS Code (extensions Python et Jupyter), ouvrez le fichier `.ipynb`, puis choisissez l'interpréteur de `.venv` avec **Select Kernel**.

## MongoDB (développement local)

Le fichier `docker-compose.yml`, à la racine du projet (`01-operation-glitch`), fournit une instance MongoDB accessible sur `mongodb://localhost:27017`. Il est réservé au développement local. Docker doit être démarré.

```bash
docker compose up -d     # démarrer
docker compose ps        # vérifier l'état
docker compose down      # arrêter (les données sont conservées)
```

## Structure

```
holbertonschool-data-prediction-bootcamp/
└── 01-operation-glitch/
    ├── data/
    │   ├── retro_games_corrupted.csv   # fourni - à conserver intact
    │   └── clean_games.csv             # généré par le notebook
    ├── notebooks/
    │   └── 01_data_cleaning.ipynb
    ├── assets/
    │   └── captures/                   # captures MongoDB Compass
    ├── docker-compose.yml              # fourni - MongoDB local de développement
    ├── .gitignore
    ├── requirements.txt
    ├── README.md
    ├── cleaner.py                      # bonus uniquement
    └── app.py                          # bonus uniquement
```
