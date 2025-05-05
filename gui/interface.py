from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QMenuBar, QAction, QFileDialog,
    QMessageBox, QSizePolicy, QSlider, QHBoxLayout
)
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QInputDialog
import cv2
from video.player import VideoPlayer


LABEL_STYLE = "font-size: 40px; font-family: Arial; padding: 0px;"

class VideoWindow(QWidget):
    def __init__(self, video_path=None):
        super().__init__()
        self.setWindowTitle("Interactive Webcam")

        self.change_webcam_callback = None
        self.video_frame = QLabel(self)
        self.video_frame.setStyleSheet("background-color: black;")
        self.video_frame.setMinimumSize(640, 360)
        self.video_frame.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        self.gesture_label = QLabel("Movements detected :", self)
        self.gesture_label.setAlignment(Qt.AlignCenter)
        self.gesture_label.setStyleSheet(LABEL_STYLE)
        self.gesture_label.setMaximumHeight(40)

        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        self.menu_bar = QMenuBar(self)
        self.layout.setMenuBar(self.menu_bar)
        self._create_menus()

        self.layout.addWidget(self.video_frame)
        self.layout.addWidget(self.gesture_label)

        self.player = None
        if video_path:
            self.player = VideoPlayer(video_path)
            self.player.set_output(int(self.video_frame.winId()))
            self.player.play()

        self.webcam_enabled = True
        self.toggle_webcam_callback = None

        self.progress_layout = QHBoxLayout()

        self.progress_bar = QSlider(Qt.Horizontal)
        self.progress_bar.setRange(0, 1000)
        self.progress_bar.setValue(0)
        self.progress_bar.setEnabled(False)

        self.time_label = QLabel("00:00 / 00:00")
        self.time_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.time_label.setStyleSheet(LABEL_STYLE + "padding-right: 10px;")

        self.progress_layout.addWidget(self.progress_bar)
        self.progress_layout.addWidget(self.time_label)

        self.layout.addLayout(self.progress_layout)

        # === Volume layout horizontal compact ===
        self.volume_layout = QHBoxLayout()

        self.volume_label = QLabel("Volume:")
        self.volume_label.setStyleSheet(LABEL_STYLE)

        self.volume_slider = QSlider(Qt.Horizontal)
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(50)
        self.volume_slider.setEnabled(False)
        self.volume_slider.setFixedWidth(150)

        self.volume_percent = QLabel("50%")
        self.volume_percent.setStyleSheet(LABEL_STYLE + "padding-left: 5px;")

        self.volume_layout.addStretch()
        self.volume_layout.addWidget(self.volume_label)
        self.volume_layout.addWidget(self.volume_slider)
        self.volume_layout.addWidget(self.volume_percent)
        self.volume_layout.addStretch()

        self.layout.addLayout(self.volume_layout)

    def _create_menus(self):
        media_menu = self.menu_bar.addMenu("Media")
        open_action = QAction("Importer une vidéo", self)
        open_action.triggered.connect(self.import_video)
        media_menu.addAction(open_action)

        webcam_menu = self.menu_bar.addMenu("Webcam")

        toggle_webcam_action = QAction("Webcam on / off", self)
        toggle_webcam_action.triggered.connect(self.toggle_webcam)
        webcam_menu.addAction(toggle_webcam_action)

        change_webcam_action = QAction("Choisir une webcam...", self)
        change_webcam_action.triggered.connect(self.change_webcam)
        webcam_menu.addAction(change_webcam_action)

        infos_menu = self.menu_bar.addMenu("Infos")
        help_action = QAction("Afficher les instructions", self)
        help_action.triggered.connect(self.show_help)
        infos_menu.addAction(help_action)

    def import_video(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Choisir une vidéo", "", "Videos (*.mp4 *.avi *.mov)"
        )
        if file_path:
            if self.player:
                self.player.stop()
            self.player = VideoPlayer(file_path)
            self.player.set_output(int(self.video_frame.winId()))
            self.player.play()
            
    def change_webcam(self):
        if not self.change_webcam_callback:
            return

        available = []
        for i in range(5):  # test jusqu'à 5 webcams
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                available.append(str(i))
                cap.release()

        if not available:
            QMessageBox.warning(self, "Webcam", "Aucune webcam détectée.")
            return

        index, ok = QInputDialog.getItem(
            self,
            "Sélectionner une webcam",
            "Webcams disponibles :",
            available,
            0,
            False
        )
        if ok:
            self.change_webcam_callback(int(index))

        index, ok = QInputDialog.getItem(self, "Sélectionner une webcam", "Webcams disponibles :", available, 0, False)
        if ok:
            self.change_webcam_callback(int(index))        

    def toggle_webcam(self):
        self.webcam_enabled = not self.webcam_enabled
        if self.toggle_webcam_callback:
            self.toggle_webcam_callback(self.webcam_enabled)

    def show_help(self):
        msg = QMessageBox()
        msg.setWindowTitle("Instructions de contrôle par gestes")
        msg.setText(
            "🖐️ Main ouverte : Play/Pause\n"
            "👍 Pouce levé : Volume +\n"
            "👎 Pouce baissé : Volume –\n"
            "➡️ Main droite → gauche : Reculer\n"
            "⬅️ Main gauche → droite : Avancer\n"
            "🙌 Deux mains levées : Stop"
        )
        msg.exec_()

    def update_gesture(self, gesture: str):
        self.gesture_label.setText(f"Movements detected : {gesture}")
        print(f"[GESTURE] {gesture}")

        if gesture == "STOP":
            if self.player:
                self.player.stop()
                self.player = None
            self.video_frame.clear()
            self.video_frame.setStyleSheet("background-color: black;")
            return

        if not self.player:
            print("[INFO] Aucune vidéo active - ignore le geste.")
            return

        actions = {
            "play": self.player.play,
            "pause": self.player.pause,
            "thumb_up": self.player.volume_up,
            "thumb_down": self.player.volume_down,
            "move_right": self.player.skip_forward,
            "move_left": self.player.skip_backward,
        }

        if gesture in actions:
            actions[gesture]()

