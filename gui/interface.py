from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QMenuBar, QAction, QFileDialog,
    QMessageBox, QSizePolicy, QSlider, QHBoxLayout, QPushButton
)
from PyQt5.QtCore import Qt
from video.player import VideoPlayer
from PyQt5.QtGui import QIcon
import os
from glob import glob

# Style pour les étiquettes
LABEL_STYLE = "font-size: 22px; font-family: Arial; padding: 0px;"
BUTTON_SIZE = 50  # Taille des boutons de la barre de contrôle

class VideoWindow(QWidget):
    def __init__(self, video_path=None):
        super().__init__()
        # Définir le titre de la fenêtre avec le nom du fichier vidéo
        filename = os.path.splitext(os.path.basename(video_path))[0] if video_path else ""
        self.setWindowTitle(f"{filename} - Interactive Webcam")
        self.setWindowIcon(QIcon("assets/icon.png"))

        # Cadre pour afficher la vidéo
        self.video_frame = QLabel(self)
        self.video_frame.setStyleSheet("background-color: black;")
        self.video_frame.setMinimumSize(640, 360)
        self.video_frame.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        # Étiquette pour afficher les gestes détectés
        self.gesture_label = QLabel("En attente de mouvements", self)
        self.gesture_label.setAlignment(Qt.AlignCenter)
        self.gesture_label.setStyleSheet(LABEL_STYLE)
        self.gesture_label.setMaximumHeight(26)

        # Mise en page principale
        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        # Barre de menu
        self.menu_bar = QMenuBar(self)
        self.layout.setMenuBar(self.menu_bar)
        self._create_menus()  # Création des menus

        # Ajouter les widgets à la mise en page
        self.layout.addWidget(self.video_frame)
        self.layout.addWidget(self.gesture_label)

        # Initialisation des variables
        self.player = None  # Lecteur vidéo
        self.video_playlist = []  # Liste des vidéos
        self.current_video_index = -1  # Index de la vidéo actuelle

        self.webcam_enabled = True  # État de la webcam
        self.toggle_webcam_callback = None  # Callback pour activer/désactiver la webcam

        # === Barre de contrôle compacte ===
        self.controls_layout = QHBoxLayout()

        # Bouton pour basculer en plein écran
        self.fullscreen_btn = QPushButton()
        self.fullscreen_btn.setIcon(QIcon("assets/full-screen.png"))
        self.fullscreen_btn.setFixedSize(BUTTON_SIZE-10, BUTTON_SIZE-10)
        self.fullscreen_btn.clicked.connect(self.toggle_fullscreen)

        # Bouton pour passer à la vidéo précédente
        self.prev_btn = QPushButton()
        self.prev_btn.setIcon(QIcon("assets/back.png"))
        self.prev_btn.setFixedSize(BUTTON_SIZE-10, BUTTON_SIZE-10)
        self.prev_btn.clicked.connect(self.play_previous)

        # Bouton pour lire/mettre en pause la vidéo
        self.play_pause_btn = QPushButton()
        self.play_pause_btn.setIcon(QIcon("assets/play.png"))
        self.play_pause_btn.clicked.connect(self.toggle_play_pause)
        self.play_pause_btn.setFixedSize(BUTTON_SIZE, BUTTON_SIZE)

        # Bouton pour arrêter la vidéo
        self.stop_btn = QPushButton()
        self.stop_btn.setIcon(QIcon("assets/stop.png"))
        self.stop_btn.clicked.connect(self.stop_video)
        self.stop_btn.setFixedSize(BUTTON_SIZE, BUTTON_SIZE)

        # Bouton pour passer à la vidéo suivante
        self.next_btn = QPushButton()
        self.next_btn.setIcon(QIcon("assets/next.png"))
        self.next_btn.setFixedSize(BUTTON_SIZE-10, BUTTON_SIZE-10)
        self.next_btn.clicked.connect(self.play_next)

        # Barre de progression pour la vidéo
        self.progress_bar = QSlider(Qt.Horizontal)
        self.progress_bar.setRange(0, 1000)
        self.progress_bar.setValue(0)
        self.progress_bar.setEnabled(False)

        # Étiquette pour afficher le temps écoulé et total
        self.time_label = QLabel("00:00 / 00:00")
        self.time_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.time_label.setStyleSheet("font-size: 18px; padding-left: 8px;")

        # Curseur pour régler le volume
        self.volume_slider = QSlider(Qt.Horizontal)
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(50)
        self.volume_slider.setEnabled(False)
        self.volume_slider.setFixedWidth(100)

        # Étiquette pour afficher le pourcentage du volume
        self.volume_percent = QLabel("50%")
        self.volume_percent.setStyleSheet("font-size: 16px; padding-left: 4px;")

        # Ajouter les widgets à la barre de contrôle
        self.controls_layout.addWidget(self.fullscreen_btn)
        self.controls_layout.addWidget(self.prev_btn)
        self.controls_layout.addWidget(self.play_pause_btn)
        self.controls_layout.addWidget(self.stop_btn)
        self.controls_layout.addWidget(self.next_btn)
        self.controls_layout.addWidget(self.progress_bar)
        self.controls_layout.addWidget(self.time_label)
        self.controls_layout.addWidget(self.volume_slider)
        self.controls_layout.addWidget(self.volume_percent)

        # Ajouter la barre de contrôle à la mise en page principale
        self.layout.addLayout(self.controls_layout)

        # Si un chemin vidéo est fourni, lire la vidéo
        if video_path:
            self.play_video(video_path)

    def _create_menus(self):
        # Création des menus
        media_menu = self.menu_bar.addMenu("Media")
        open_action = QAction("Ouvrir une vidéo", self)
        open_action.triggered.connect(self.import_video)
        media_menu.addAction(open_action)

        open_folder_action = QAction("Ouvrir un dossier", self)
        open_folder_action.triggered.connect(self.open_folder)
        media_menu.addAction(open_folder_action)

        webcam_menu = self.menu_bar.addMenu("Webcam")
        toggle_webcam_action = QAction("Webcam on / off", self)
        toggle_webcam_action.triggered.connect(self.toggle_webcam)
        webcam_menu.addAction(toggle_webcam_action)

        infos_menu = self.menu_bar.addMenu("Infos")
        help_action = QAction("Afficher les instructions", self)
        help_action.triggered.connect(self.show_help)
        infos_menu.addAction(help_action)

    def import_video(self):
        # Importer une vidéo depuis un fichier
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Choisir une vidéo", "", "Videos (*.mp4 *.avi *.mov *.mkv)"
        )
        if file_path:
            self.video_playlist = [file_path]
            self.current_video_index = 0
            self.play_video(file_path)
            self.update_nav_buttons()

    def open_folder(self):
        # Ouvrir un dossier contenant des vidéos
        folder_path = QFileDialog.getExistingDirectory(self, "Choisir un dossier contenant des vidéos")
        if folder_path:
            video_extensions = ("*.mp4", "*.avi", "*.mov", "*.mkv")
            video_files = []
            for ext in video_extensions:
                video_files.extend(glob(os.path.join(folder_path, ext)))

            if video_files:
                video_files.sort()
                self.video_playlist = video_files
                self.current_video_index = 0
                self.play_video(video_files[0])
                self.update_nav_buttons()
            else:
                QMessageBox.information(self, "Aucune vidéo", "Aucun fichier vidéo trouvé dans ce dossier.")

    def update_nav_buttons(self):
        # Mettre à jour l'état des boutons de navigation
        self.prev_btn.setEnabled(self.current_video_index > 0)
        self.next_btn.setEnabled(self.current_video_index + 1 < len(self.video_playlist))

    def play_video(self, path):
        # Lire une vidéo
        if self.player:
            self.player.stop()
        self.player = VideoPlayer(path)
        self.player.set_output(int(self.video_frame.winId()))
        self.player.play()
        self.play_pause_btn.setIcon(QIcon("assets/pause.png"))
        filename = os.path.splitext(os.path.basename(path))[0]
        self.setWindowTitle(f"{filename} - Interactive Webcam")

    def stop_video(self):
        # Arrêter la vidéo
        if self.player:
            self.player.stop()
            self.video_frame.clear()
            self.video_frame.setStyleSheet("background-color: black;")
            self.play_pause_btn.setIcon(QIcon("assets/play.png"))

    def toggle_play_pause(self):
        # Basculer entre lecture et pause
        if not self.player:
            return
        if self.player.is_playing():
            self.player.pause()
            self.play_pause_btn.setIcon(QIcon("assets/play.png"))
        else:
            self.player.play()
            self.play_pause_btn.setIcon(QIcon("assets/pause.png"))

    def toggle_fullscreen(self):
        # Basculer entre plein écran et mode normal
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()

    def play_previous(self):
        # Lire la vidéo précédente
        if self.current_video_index > 0:
            self.current_video_index -= 1
            self.play_video(self.video_playlist[self.current_video_index])
            self.update_nav_buttons()

    def play_next(self):
        # Lire la vidéo suivante
        if self.current_video_index + 1 < len(self.video_playlist):
            self.current_video_index += 1
            self.play_video(self.video_playlist[self.current_video_index])
            self.update_nav_buttons()

    def toggle_webcam(self):
        # Activer/désactiver la webcam
        visible = self.toggle_webcam_callback and self.toggle_webcam_callback("toggle")
        self.webcam_enabled = visible

    def show_help(self):
        # Afficher les instructions pour les gestes
        msg = QMessageBox()
        msg.setWindowTitle("Instructions de contrôle par gestes")
        msg.setWindowIcon(QIcon("assets/icon.png"))

        # Texte bien formaté avec retours à la ligne
        msg.setText(
            "Contrôlez la vidéo avec des gestes de la main :\n\n"
            "🤛 / 👊 Poing fermé : Geste neutre (prêt à détecter)\n"
            "🖐️ Main ouverte : Play / Pause\n"
            "👍 Pouce levé : Volume +\n"
            "👎 Pouce baissé : Volume –\n"
            "✌️ Index + Majeur : Avancer\n"
            "🤟 Index + Auriculaire : Reculer\n"
            "🙌 Deux mains ouvertes : Stop\n"
            "🔁 Certains gestes peuvent être maintenus pour répéter l'action."
        )

        # Astuce : élargir avec un stylesheet (visuellement propre)
        msg.setStyleSheet("QLabel{min-width: 500px; font-size: 12pt;}")

        msg.exec_()


    def update_gesture(self, gesture: str):
        # Mettre à jour l'affichage en fonction du geste détecté
        display_names = {
            "play": "Play ▶️",
            "pause": "Pause ⏸",
            "STOP": "Stop ⏹",
            "thumb_up": "Volume + 🔊",
            "thumb_down": "Volume – 🔉",
            "move_right": "Avancer ⏩",
            "move_left": "Reculer ⏪",
            "closed": "Prêt à détecter un geste..."
        }

        # Afficher le geste détecté
        if gesture in display_names:
            self.gesture_label.setText(f"Action : {display_names[gesture]}")
        else:
            self.gesture_label.setText(f"Mouvement détecté : {gesture}")

        # Exécuter l'action associée au geste
        if gesture == "STOP":
            self.stop_video()
            self.player = None
            return

        if not self.player:
            print("[INFO] Aucune vidéo active - ignore le geste.")
            return

        actions = {
            "play": self.toggle_play_pause,
            "pause": self.toggle_play_pause,
            "thumb_up": self.player.volume_up,
            "thumb_down": self.player.volume_down,
            "move_right": self.player.skip_forward,
            "move_left": self.player.skip_backward,
        }

        if gesture in actions:
            actions[gesture]()

    def closeEvent(self, event):
        # Gérer la fermeture de la fenêtre
        if self.toggle_webcam_callback:
            self.toggle_webcam_callback(False)
        event.accept()
