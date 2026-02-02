# Hand Control

Un système professionnel de contrôle du volume et de la luminosité par vision par ordinateur (Computer Vision).
Contrôlez votre PC sans toucher clavier ni souris, simplement en levant le doigt.

## Fonctionnalités
- **Contrôle Vertical (Fader)** : Utilisez la hauteur de votre main comme un curseur.
- **Support Universel** : Fonctionne avec la main gauche ou droite.
- **Zéro Jitter** : Algorithme de lissage intelligent pour une précision parfaite.
- **Interface Pro** : Overlay visuel clair et réactif.

## Prérequis
- Python 3.10+
- Webcam fonctionnelle
- Windows (pour le contrôle du volume via `pycaw`)

## Installation

1. Clonez le projet :
```bash
git https://github.com/machideau/hand-controle.git
cd hand-controle
```

2. Installez les dépendances :
```bash
pip install -r requirements.txt
```

## Utilisation

Lancez l'application :
```bash
python main.py
```

### Guide des Gestes

Le système utilise une logique de **"Slider Vertical"** (Haut/Bas).

| Mode | Geste (Doigt Levé) | Action |
| :--- | :--- | :--- |
| **VOLUME** | **Index** (Seul) | Levez la main (Fort) ou Baissez (Faible) |
| **LUMINOSITÉ** | **Majeur** (Seul) | Levez la main (Fort) ou Baissez (Faible) |
| **VERROUILLER** | **Main Ouverte** | Bloque la valeur (Stop) |

> **Astuce** : Pour arrêter de modifier un réglage, ouvrez simplement la main. Le curseur se figera instantanément.

## Technologies
- **OpenCV** : Traitement d'image temps réel.
- **MediaPipe** : Tracking de la main haute performance.
- **NumPy** : Calculs mathématiques.
- **Pycaw** : Contrôle audio Windows.
