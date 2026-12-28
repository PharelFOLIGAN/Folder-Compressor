# Folder Compressor

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Français](https://img.shields.io/badge/Langue-Français-blue)](README_FR.md)

A desktop app (Python + Tkinter, AMOLED dark theme) that compresses **each
subfolder of a parent folder into its own archive** — handy for comics
(`.cbz`), documents, photos, and other collections.

![Folder Compressor interface](docs/screenshot.png)

## Features

- Browse a parent folder and auto-detect all its subfolders
- Remove folders you don't want from the list before compressing
- Choose the output extension (`zip`, `cbz`, `cbr`, `7z`, …)
- Optionally overwrite existing archives, or skip them
- Background compression with a progress bar — the window stays responsive
- Scrollable, resizable dark interface

## Requirements

- Python 3.8 or newer
- `tkinter` — included with Python on Windows/macOS. On Linux:
  `sudo apt install python3-tk`
- No third-party dependencies

## Usage

```bash
git clone https://github.com/PharelFOLIGAN/Folder-Compressor.git
cd Folder-Compressor
python compresseur_dossiers.py
```

1. Click **Parcourir** and select the parent folder.
2. Check the detected subfolders; remove any you want to skip.
3. Set the output extension and, if needed, tick
   *Écraser les archives existantes*.
4. Click **Compresser les dossiers listés**.

Each subfolder is archived next to the original folder, e.g.
`Batman — Tome 01.cbz`.

> **Good to know:** compression always produces ZIP data internally; the file
> is then renamed with your chosen extension. So `.cbz` works as expected,
> while `.cbr`/`.7z` files contain ZIP data under that name — open them
> accordingly.

## Project structure

```
Folder-Compressor/
├── compresseur_dossiers.py   # Application (Tkinter GUI, in French)
├── docs/
│   └── screenshot.png        # Interface preview
├── README.md                 # This file
├── README_FR.md              # Documentation en français
└── LICENSE                   # MIT
```

## License

[MIT](LICENSE) © 2026 Pharel FOLIGAN
