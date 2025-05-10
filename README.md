## Interactiv Webcam — Projet Traitement d'Image

### Objectif

Ce projet a pour but de permettre le contrôle de base d’un lecteur vidéo en local ou sur YouTube grâce aux gestes de la main détectés par une webcam, sans contact.

---

### Fonctionnalités principales

#### Mode Vidéo Locale (via PyQt5 + VLC)

* 📂 Ouvrir une vidéo ou un dossier de vidéos
* 📷 Affichage de la webcam
* ✋ Détection des gestes :

  * `Poigné Fermé` → **Geste Neutre pour détecter le prochain mouvement**
  * `Main ouverte` → **Play / Pause**
  * `Pouce levé` → **Volume +**
  * `Pouce baissé` → **Volume –**
  * `Index et Majeur levés` → **Avancer**
  * `Index et Auriculaire levés` → **Reculer**
  * `Deux mains ouvertes` → **Stop**
* 🔁 Maintien du geste = répétition automatique (volume et avancer / reculer)
* Interface graphique moderne (icônes, boutons, curseur de progression, plein écran)

#### Mode YouTube (via extension Chrome)

* Lancement d’un serveur Flask local (`localhost:5000`)
* Injection d’un script JS sur les pages YouTube pour :

  * Lire / mettre en pause
  * Avancer / reculer
  * Augmenter / descendre le volume
* Communication avec l’application Python pour obtenir le geste en temps réel

---

### Technologies utilisées

* **Python 3.11+**
* `OpenCV`, `MediaPipe` → traitement d’image
* `PyQt5` → interface graphique
* `python-vlc` → lecture vidéo locale
* `Flask` → API pour l’extension navigateur
* `JavaScript` + `manifest.json` → extension Chrome injectée sur YouTube

---

### 📁 Arborescence du projet

```
Interactiv_Webcam/
├── main.py                     # point d’entrée principal
├── gesture_api.py              # serveur Flask pour l'extension
├── assets/                     # icônes (png)
├── youtube-gesture-extension/
│   ├── content.js              # script injecté dans YouTube
│   └── manifest.json           # config extension Chrome
├── gui/
│   ├── interface.py            # interface VLC locale
│   └── webcam_view.py          # fenêtre webcam
├── gestures/
│   └── detector.py             # détection des gestes
├── video/
│   └── player.py               # wrapper VLC
└── requirements.txt            # dépendances
```

---

### ▶️ Lancer le projet

#### 1. Installer les dépendances :

```bash
pip install -r requirements.txt
```

#### 2. Lancer l'application :

```bash
python main.py
```

---

### 🌐 Utiliser avec YouTube (extension Chrome)

1. Ouvrir Chrome → `chrome://extensions/`
2. Activer le **mode développeur**
3. Charger le dossier `youtube-gesture-extension/` dans l'option -> **charger l'extension non empaquetée**
4. Lancer l'application (`main.py`) et sélectionner le **mode Extension YouTube**
5. Naviguer sur une page YouTube et faire les gestes devant la webcam

---

### 📷 Détection des gestes

| Geste détecté                          | Action       |
| ---------------------------------------| ------------ |
| ✊ Poing fermé                        | Geste neutre pour détecté un mouvement|
| ✋ Main ouverte                       | Play / Pause |
| 👍 Pouce levé                         | Volume +     |
| 👎 Pouce baissé                       | Volume –     |
| ✌️ Index et Majeur levés              | Avancer      |
| 🤟 Index et Auriculaire levés         | Reculer      |
| 🙌 Deux mains levées                  | Stop vidéo   |

---

### Améliorations possibles

* Refonte UI / UX (icônes, animation)
* Améliorer les fonctionnalités disponible sur l'extension
* Ajout d’un feedback visuel en overlay sur YouTube
* Personnalisation des gestes ou seuils

---

### 👨‍💻 Auteurs

- Julien Annen & Simon Berthoud
- Projet dans le cadre du cours de **Traitement d’image**

