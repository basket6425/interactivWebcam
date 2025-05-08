from PyQt5.QtWidgets import QWidget, QLabel, QVBoxLayout
from PyQt5.QtGui import QImage, QPixmap
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QIcon
import cv2
from PIL import Image
import numpy as np

class WebcamWindow(QWidget):
    def __init__(self):
        super().__init__()
        # Définir le titre de la fenêtre
        self.setWindowTitle("Webcam")
        # Définir l'icône de la fenêtre
        self.setWindowIcon(QIcon("assets/icon.png"))
        # Définir la position et la taille de la fenêtre
        self.setGeometry(1050, 200, 640, 480)
        # Fixer la taille de la fenêtre pour qu'elle ne soit pas redimensionnable
        self.setFixedSize(self.width(), self.height())

        # Créer un QLabel pour afficher la vidéo ou un message d'initialisation
        self.video_label = QLabel(self)
        self.video_label.setText("📷 Initialisation de la webcam...")
        # Appliquer un style au texte du QLabel
        self.video_label.setStyleSheet("font-size: 18px; color: gray;")
        # Centrer le texte dans le QLabel
        self.video_label.setAlignment(Qt.AlignCenter)

        # Créer un layout vertical et y ajouter le QLabel
        layout = QVBoxLayout()
        layout.addWidget(self.video_label)
        self.setLayout(layout)

    def update_frame(self, frame):
        # Convertir l'image capturée (frame) en format RGB pour l'affichage avec PyQt
        rgb_image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        # Obtenir les dimensions de l'image
        h, w, ch = rgb_image.shape
        # Calculer le nombre d'octets par ligne
        bytes_per_line = ch * w
        # Créer un objet QImage à partir des données de l'image
        q_image = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format_RGB888)
        # Mettre à jour le QLabel avec l'image convertie sous forme de QPixmap
        self.video_label.setPixmap(QPixmap.fromImage(q_image))
