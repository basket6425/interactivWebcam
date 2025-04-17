import sys
import cv2
import time
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QTimer

from gui.interface import VideoWindow
from gui.webcam_view import WebcamWindow
from gestures.detector import HandDetector

# === Constantes ===
CAMERA_INDEX = 0
TOGGLE_DELAY = 0.8
STOP_TRIGGER_FRAMES = 5

def main():
    app = QApplication(sys.argv)

    video_window = VideoWindow(video_path=None)
    webcam_window = WebcamWindow()
    video_window.showMaximized()
    webcam_window.show()

    def toggle_webcam(active):
        webcam_window.setVisible(active)

    video_window.toggle_webcam_callback = toggle_webcam

    cap = cv2.VideoCapture(CAMERA_INDEX)
    if not cap.isOpened():
        print("❌ Erreur : Impossible d'ouvrir la webcam.")
        sys.exit(1)

    detector = HandDetector()

    last_action = ""
    toggle_ready = True
    toggle_state = False
    last_toggle_time = 0
    frames_with_two_hands = 0

    def update():
        nonlocal last_action, toggle_state, toggle_ready, last_toggle_time, frames_with_two_hands

        ret, frame = cap.read()
        if not ret:
            print("❌ Frame non lue depuis la webcam.")
            return

        frame, hands = detector.detect_hands(frame)

        gesture = ""

        if len(hands) >= 2:
            frames_with_two_hands += 1
            if frames_with_two_hands >= STOP_TRIGGER_FRAMES:
                gesture = "STOP"
                toggle_ready = True
                if gesture != last_action:
                    video_window.update_gesture(gesture)
                    last_action = gesture
        else:
            frames_with_two_hands = 0

        if len(hands) == 1:
            gesture_raw = detector.get_gesture(hands[0].landmark)

            if "open" in gesture_raw and toggle_ready:
                now = time.time()
                if now - last_toggle_time > TOGGLE_DELAY:
                    toggle_state = not toggle_state
                    toggle_ready = False
                    last_toggle_time = now
                    gesture = "pause" if toggle_state else "play"
                    video_window.update_gesture(gesture)
                    last_action = "open"

            elif "closed" in gesture_raw:
                toggle_ready = True

            elif any(g in gesture_raw for g in ["thumb_up", "thumb_down", "move_left", "move_right"]):
                if gesture_raw != last_action:
                    video_window.update_gesture(gesture_raw)
                    last_action = gesture_raw

        if webcam_window.isVisible():
            webcam_window.update_frame(frame)

    timer = QTimer()
    timer.timeout.connect(update)
    timer.start(30)

    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
