# Zombie ML : le Rapport du Bunker

Premier modèle de classification (régression logistique et arbre de décision) sur 1 000 archives fictives, pour prédire l'étiquette `survived` (0 = mort, 1 = survivant) à partir de l'âge, de la vitesse, de l'arme et des rations.

## Prérequis

- Python 3.10 à 3.13 avec `pip`
- Git
- VS Code avec les extensions Python et Jupyter

## Installation

Depuis la racine du dépôt :

```bash
cd 03-zombie-ml
```

### Windows (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Vérification : `python -m pip check`.

## Lancer le notebook

1. Placer `zombie_survival.csv` dans `data/` (le fichier initial n'est jamais modifié).
2. Ouvrir `notebooks/03_machine_learning.ipynb` dans VS Code.
3. Choisir le noyau Python de `03-zombie-ml/.venv`.
4. Exécuter **Restart & Run All**.

## Structure

```
03-zombie-ml/
├── data/
│   ├── zombie_survival.csv
│   └── dictionnaire_donnees.md
├── notebooks/
│   └── 03_machine_learning.ipynb
├── requirements.txt
├── .gitignore
└── README.md
```

## Limites

- Les données et le scénario sont fictifs.
- Une prédiction de classe n'est pas une probabilité réelle de survie.
- Un bon score sur ce jeu ne prouve pas que le modèle fonctionnerait dans la réalité.
- Les associations observées ne démontrent aucune causalité.
- Ce projet sert à découvrir le Machine Learning, pas à décider du sort de vraies personnes.
