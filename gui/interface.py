import sys
import vlc
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QLabel
from PyQt5.QtGui import QPalette, QColor
from PyQt5.QtCore import Qt
from video.player import VideoPlayer  # même fichier que précédemment

class VideoWindow(QWidget):
    def __init__(self, video_path):
        super().__init__()
        self.setWindowTitle("Contrôle vidéo par gestes")
        self.setGeometry(200, 200, 800, 600)

        # Zone vidéo
        self.video_frame = QLabel(self)
        self.video_frame.setStyleSheet("background-color: black;")
        self.video_frame.setFixedSize(800, 450)

        # Texte du geste
        self.gesture_label = QLabel("Geste détecté : ", self)
        self.gesture_label.setAlignment(Qt.AlignCenter)
        self.gesture_label.setStyleSheet("font-size: 20px;")

        # Layout principal
        layout = QVBoxLayout()
        layout.addWidget(self.video_frame)
        layout.addWidget(self.gesture_label)
        self.setLayout(layout)

        # VLC Player
        self.player = VideoPlayer(video_path)
        win_id = int(self.video_frame.winId())
        self.player.set_output(win_id)
        self.player.play()

    def update_gesture(self, gesture):
        self.gesture_label.setText(f"Geste détecté : {gesture}")
        print(f"[GESTURE] → {gesture}")
        print(f"[PLAYER STATUS] playing={self.player.is_playing()}")

        if gesture == "open":
            self.player.toggle_play_pause()
        elif gesture == "thumb_up":
            print("→ VOLUME +")
            self.player.volume_up()
        elif gesture == "thumb_down":
            print("→ VOLUME -")
            self.player.volume_down()
        elif gesture == "move_right":
            print("→ AVANCE")
            self.player.skip_forward()
        elif gesture == "move_left":
            print("→ RETOUR")
            self.player.skip_backward()
        elif gesture == "STOP":
            print("→ STOP")
            self.player.stop()


