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
STOP_TRIGGER_FRAMES = 5
GESTURE_HOLD_TIME = 2.0  # Temps minimum pour valider un geste

def main():
    app = QApplication(sys.argv)

    video_window = VideoWindow(video_path=None)
    webcam_window = WebcamWindow()
    video_window.showMaximized()
    webcam_window.show()

    def toggle_webcam(active):
        webcam_window.setVisible(active)

    video_window.toggle_webcam_callback = toggle_webcam

    cap = None  # Initialisé plus bas

    def set_camera(index):
        nonlocal cap
        if cap is not None:
            cap.release()
        new_cap = cv2.VideoCapture(index)
        if new_cap.isOpened():
            print(f"[INFO] Webcam connectée sur l'index {index}")
            cap = new_cap
        else:
            print(f"[ERREUR] Impossible d'ouvrir la webcam index {index}")
            cap = None

    # Initialisation caméra
    set_camera(CAMERA_INDEX)

    video_window.change_webcam_callback = set_camera

    detector = HandDetector()

    # === États internes ===
    last_action = ""
    frames_with_two_hands = 0
    ready_to_gesture = False
    gesture_start_time = 0
    current_candidate_gesture = ""

    def update():
        nonlocal last_action, frames_with_two_hands
        nonlocal ready_to_gesture, gesture_start_time, current_candidate_gesture
        nonlocal cap

        if cap is not None:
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
                    ready_to_gesture = False
                    current_candidate_gesture = ""
                    if gesture != last_action:
                        video_window.update_gesture(gesture)
                        last_action = gesture
            else:
                frames_with_two_hands = 0

            if len(hands) == 1:
                gesture_raw = detector.get_gesture(hands[0].landmark)

                if "closed" in gesture_raw:
                    ready_to_gesture = True
                    current_candidate_gesture = ""
                    gesture_start_time = 0
                    print("[INFO] Main fermée détectée : prêt à capter un geste")

                elif ready_to_gesture:
                    if gesture_raw != "closed" and gesture_raw != "":
                        if current_candidate_gesture != gesture_raw:
                            current_candidate_gesture = gesture_raw
                            gesture_start_time = time.time()
                            print(f"[INFO] Nouveau geste candidat : {gesture_raw} - timer lancé")
                        else:
                            elapsed = time.time() - gesture_start_time
                            if elapsed >= GESTURE_HOLD_TIME:
                                print(f"[VALIDÉ] Geste {gesture_raw} confirmé après {elapsed:.2f} secondes")
                                validated_gesture = current_candidate_gesture

                                if "," in validated_gesture:
                                    gestures = [g.strip() for g in validated_gesture.split(",")]
                                    if "open" in gestures:
                                        validated_gesture = "open"
                                    elif "thumb_up" in gestures:
                                        validated_gesture = "thumb_up"
                                    elif "thumb_down" in gestures:
                                        validated_gesture = "thumb_down"
                                    elif "move_right" in gestures:
                                        validated_gesture = "move_right"
                                    elif "move_left" in gestures:
                                        validated_gesture = "move_left"
                                    else:
                                        validated_gesture = gestures[0]

                                if validated_gesture == "open":
                                    if video_window.player and video_window.player.is_playing():
                                        validated_gesture = "pause"
                                    else:
                                        validated_gesture = "play"

                                video_window.update_gesture(validated_gesture)
                                last_action = validated_gesture
                                ready_to_gesture = False
                                current_candidate_gesture = ""
                                gesture_start_time = 0

            if webcam_window.isVisible():
                webcam_window.update_frame(frame)

        if video_window.player:
            try:
                # Mise à jour barre de progression + temps
                pos = video_window.player.get_position()
                video_window.progress_bar.setValue(int(pos * 1000))

                current_time_ms = video_window.player.get_time()
                total_time_ms = video_window.player.get_length()

                if current_time_ms != -1 and total_time_ms > 0:
                    current_minutes = int(current_time_ms / 60000)
                    current_seconds = int((current_time_ms % 60000) / 1000)
                    total_minutes = int(total_time_ms / 60000)
                    total_seconds = int((total_time_ms % 60000) / 1000)

                    video_window.time_label.setText(
                        f"{current_minutes:02}:{current_seconds:02} / {total_minutes:02}:{total_seconds:02}"
                    )

                # 🔥 Mise à jour volume
                vol = video_window.player.get_volume()
                video_window.volume_slider.setValue(vol)
                video_window.volume_percent.setText(f"{vol}%")

            except Exception as e:
                print(f"[ERROR] Impossible de mettre à jour la barre ou le volume : {e}")

    timer = QTimer()
    timer.timeout.connect(update)
    timer.start(30)

    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
