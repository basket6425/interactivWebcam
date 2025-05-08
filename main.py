import sys
import cv2
import time
import threading
from PyQt5.QtWidgets import (
    QApplication, QMessageBox, QPushButton
)
from PyQt5.QtCore import QTimer

from gui.interface import VideoWindow
from gui.webcam_view import WebcamWindow
from gestures.detector import HandDetector

from gesture_api import app as flask_app, set_gesture

# === Constantes ===
CAMERA_INDEX = 0
STOP_TRIGGER_FRAMES = 5
GESTURE_HOLD_TIME = 2.0


def main():
    app = QApplication(sys.argv)

    # --- CHOIX DU MODE ---
    msg = QMessageBox()
    msg.setWindowTitle("Choix du mode")
    msg.setText("Comment souhaitez-vous utiliser l'application ?")
    msg.setIcon(QMessageBox.Question)

    vlc_button = QPushButton("🎞️ Interface VLC")
    ext_button = QPushButton("🌐 Extension YouTube")

    msg.addButton(vlc_button, QMessageBox.YesRole)
    msg.addButton(ext_button, QMessageBox.NoRole)

    choice = msg.exec_()
    use_interface = (choice == 0)

    # === MODE INTERFACE VLC ===
    if use_interface:
        video_window = VideoWindow(video_path=None)
        webcam_window = WebcamWindow()
        video_window.showMaximized()
        webcam_window.show()

        def toggle_webcam(active):
            webcam_window.setVisible(active)
        video_window.toggle_webcam_callback = toggle_webcam

        cap = None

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

        set_camera(CAMERA_INDEX)
        video_window.change_webcam_callback = set_camera

        detector = HandDetector()

        # États internes
        last_action = ""
        frames_with_two_hands = 0
        ready_to_gesture = False
        gesture_start_time = 0
        current_candidate_gesture = ""

        def update():
            nonlocal last_action, frames_with_two_hands
            nonlocal ready_to_gesture, gesture_start_time, current_candidate_gesture, cap

            if cap is not None:
                ret, frame = cap.read()
                if not ret:
                    print("❌ Frame non lue depuis la webcam.")
                    return

                frame, hands = detector.detect_hands(frame)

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
                                    set_gesture(validated_gesture)
                                    last_action = validated_gesture
                                    ready_to_gesture = False
                                    current_candidate_gesture = ""
                                    gesture_start_time = 0

                if webcam_window.isVisible():
                    webcam_window.update_frame(frame)

            if video_window.player:
                try:
                    pos = video_window.player.get_position()
                    video_window.progress_bar.setValue(int(pos * 1000))

                    current_time_ms = video_window.player.get_time()
                    total_time_ms = video_window.player.get_length()

                    if current_time_ms != -1 and total_time_ms > 0:
                        cm = int(current_time_ms / 60000)
                        cs = int((current_time_ms % 60000) / 1000)
                        tm = int(total_time_ms / 60000)
                        ts = int((total_time_ms % 60000) / 1000)

                        video_window.time_label.setText(
                            f"{cm:02}:{cs:02} / {tm:02}:{ts:02}"
                        )

                    vol = video_window.player.get_volume()
                    video_window.volume_slider.setValue(vol)
                    video_window.volume_percent.setText(f"{vol}%")

                except Exception as e:
                    print(f"[ERROR] Impossible de mettre à jour : {e}")

        timer = QTimer()
        timer.timeout.connect(update)
        timer.start(30)

        sys.exit(app.exec_())
    else:
        # === MODE EXTENSION CHROME ===
        print("[MODE] Extension YouTube sélectionnée.")

        # Lancer le serveur Flask dans un thread
        flask_thread = threading.Thread(target=flask_app.run, kwargs={"port": 5000})
        flask_thread.daemon = True
        flask_thread.start()
        print("[FLASK] Serveur lancé sur http://localhost:5000")

        cap = cv2.VideoCapture(CAMERA_INDEX)
        webcam_window = WebcamWindow()
        webcam_window.show()
        if not cap.isOpened():
            print("❌ Webcam non accessible.")
            return

        detector = HandDetector()

        print("[INFO] Détection de gestes active. Utilisez votre main devant la webcam.")

        # États internes (extension)
        ready_to_gesture = False
        gesture_start_time = 0
        current_candidate_gesture = HandDetector()
        is_playing = True 

        def update_extension():
            nonlocal ready_to_gesture, gesture_start_time, current_candidate_gesture, is_playing

            ret, frame = cap.read()
            if not ret:
                return

            _, hands = detector.detect_hands(frame)
            webcam_window.update_frame(frame)

            if len(hands) == 1:
                gesture_raw = detector.get_gesture(hands[0].landmark)

                if "closed" in gesture_raw:
                    if not ready_to_gesture:
                        print("[INFO] Main fermée détectée : prêt à capter un geste")
                    ready_to_gesture = True
                    current_candidate_gesture = ""
                    gesture_start_time = 0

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
                                # Si geste validé est "open", alterner entre play/pause
                                if validated_gesture == "open":
                                    if is_playing:
                                        validated_gesture = "pause"
                                    else:
                                        validated_gesture = "play"
                                    is_playing = not is_playing

                                print(f"[GESTURE] {validated_gesture}")
                                set_gesture(validated_gesture)
                                ready_to_gesture = False
                                current_candidate_gesture = ""
                                gesture_start_time = 0

        # Démarrer la boucle Qt pour afficher la webcam
        timer = QTimer()
        timer.timeout.connect(update_extension)
        timer.start(30)

        sys.exit(app.exec_())

if __name__ == "__main__":
    main()
