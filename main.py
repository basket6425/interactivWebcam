import sys
import cv2
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QTimer
from gui.interface import VideoWindow
from gestures.detector import HandDetector
from gui.webcam_view import WebcamWindow

def main():
    app = QApplication(sys.argv)
    window = VideoWindow("video.mp4")
    webcam_view = WebcamWindow()
    window.show()
    webcam_view.show()

    cap = cv2.VideoCapture(0)
    detector = HandDetector()
    last_action = ""

    def update():
        nonlocal last_action
        ret, frame = cap.read()
        if not ret:
            return

        frame, hands = detector.detect_hands(frame)
        gesture = ""

        if len(hands) >= 2:
            gesture = "STOP"
        elif len(hands) == 1:
            gesture = detector.get_gesture(hands[0].landmark)

        if gesture and gesture != last_action:
            window.update_gesture(gesture)
            last_action = gesture

        # Met à jour la fenêtre webcam avec le frame traité
        webcam_view.update_frame(frame)

    timer = QTimer()
    timer.timeout.connect(update)
    timer.start(30)

    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
