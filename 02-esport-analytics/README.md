# E-Sport Analytics

Analyse exploratoire des joueurs et des matchs d'esport (`esport_players.csv`, `esport_matches.csv`).

## Prérequis

- Python 3.10 à 3.13 avec `pip`
- Git
- VS Code avec les extensions Python et Jupyter (ou JupyterLab)

## Structure

```
02-esport-analytics/
├── data/
│   ├── esport_players.csv
│   ├── esport_matches.csv
│   └── dictionnaire_donnees.md
├── notebooks/
│   └── 02_esport_analysis.ipynb
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation

Depuis la racine du dépôt :

```bash
cd 02-esport-analytics
```

### Windows (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Si l'activation est bloquée : `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, puis relancer l'activation.

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Vérification : `python -m pip check` doit afficher `No broken requirements found.`

## Lancer le notebook

### VS Code

1. Ouvrir `notebooks/02_esport_analysis.ipynb`.
2. Cliquer sur **Sélectionner le noyau** (en haut à droite) puis **Environnements Python** et choisir celui de `.venv`.
3. Exécuter les cellules : la section « 0. Base d'opérations » affiche les versions de Python, pandas, Matplotlib et Seaborn.

### Navigateur

```bash
jupyter lab
```

Le noyau doit être celui de `.venv` (le notebook lancé depuis l'environnement activé l'utilise par défaut).

## Données

Les fichiers de `data/` sont décrits dans [data/dictionnaire_donnees.md](data/dictionnaire_donnees.md).

## Notes

L'environnement `.venv`, les caches et les checkpoints Jupyter sont ignorés par Git.
