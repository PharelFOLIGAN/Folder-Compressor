# Compresseur de dossiers

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://www.python.org/)
[![Licence : MIT](https://img.shields.io/badge/Licence-MIT-green)](LICENSE)
[![English](https://img.shields.io/badge/Language-English-blue)](README.md)

Une application de bureau (Python + Tkinter, thème sombre AMOLED) qui
comprime **chaque sous-dossier d'un dossier parent en une archive
séparée** — pratique pour les comics (`.cbz`), documents, photos et
autres collections.

![Interface du compresseur de dossiers](docs/screenshot.png)

## Fonctionnalités

- Parcours d'un dossier parent et détection automatique de ses sous-dossiers
- Retrait, avant compression, des dossiers que vous ne voulez pas traiter
- Extension de sortie au choix (`zip`, `cbz`, `cbr`, `7z`, …)
- Écrasement optionnel des archives existantes, ou conservation
- Compression en arrière-plan avec barre de progression — la fenêtre reste fluide
- Interface sombre, redimensionnable et défilante

## Prérequis

- Python 3.8 ou plus récent
- `tkinter` — inclus avec Python sous Windows/macOS. Sous Linux :
  `sudo apt install python3-tk`
- Aucune dépendance externe

## Utilisation

```bash
git clone https://github.com/PharelFOLIGAN/Folder-Compressor.git
cd Folder-Compressor
python compresseur_dossiers.py
```

1. Cliquez sur **Parcourir** et sélectionnez le dossier parent.
2. Vérifiez la liste des sous-dossiers détectés ; retirez ceux à exclure.
3. Indiquez l'extension de sortie et, si besoin, cochez
   *Écraser les archives existantes*.
4. Cliquez sur **Compresser les dossiers listés**.

Chaque sous-dossier est archivé à côté du dossier d'origine, par exemple
`Batman — Tome 01.cbz`.

> **À savoir :** la compression produit toujours des données ZIP en
> interne ; le fichier est ensuite renommé avec l'extension choisie.
> Le `.cbz` fonctionne donc tel quel, tandis que les fichiers `.cbr`/`.7z`
> contiennent des données ZIP sous ce nom — ouvrez-les en conséquence.

## Structure du projet

```
Folder-Compressor/
├── compresseur_dossiers.py   # Application (interface Tkinter, en français)
├── docs/
│   └── screenshot.png        # Aperçu de l'interface
├── README.md                 # English documentation
├── README_FR.md              # Ce fichier
└── LICENSE                   # MIT
```

## Licence

[MIT](LICENSE) © 2026 Pharel FOLIGAN
