import sys
import cv2
import time
import threading
from PyQt5.QtWidgets import (
    QApplication, QMessageBox, QPushButton
)
from PyQt5.QtCore import QTimer
from PyQt5.QtGui import QIcon

from gui.interface import VideoWindow
from gui.webcam_view import WebcamWindow
from gestures.detector import HandDetector

from gesture_api import app as flask_app, set_gesture

# === Constantes ===
CAMERA_INDEX = 0  # Index de la caméra utilisée
GESTURE_HOLD_TIME = 1.2  # Temps nécessaire pour valider un geste (en secondes)
REPEATABLE_GESTURES = ["move_right", "move_left", "thumb_up", "thumb_down"]  # Gestes répétables
REPEAT_INTERVAL = 1.0  # Intervalle entre répétitions (en secondes)
MAX_REPEAT_COUNT = 8  # Nombre maximum de répétitions (limité à 40 secondes)
STOP_HOLD_TIME = 3.5  # Temps nécessaire pour valider le geste STOP (en secondes)

def main():
    # Initialisation de l'application PyQt
    app = QApplication(sys.argv)

    # Création d'une boîte de dialogue pour choisir le mode d'utilisation
    msg = QMessageBox()
    msg.setWindowTitle("Choix du mode")
    msg.setWindowIcon(QIcon("assets/icon.png"))
    msg.setText("Comment souhaitez-vous utiliser l'application ?")
    msg.setIcon(QMessageBox.Question)

    # Boutons pour les différents modes
    vlc_button = QPushButton("🎞️ Interface VLC")
    ext_button = QPushButton("🌐 Extension YouTube")

    msg.addButton(vlc_button, QMessageBox.YesRole)
    msg.addButton(ext_button, QMessageBox.NoRole)

    # Récupération du choix de l'utilisateur
    msg.setStandardButtons(QMessageBox.Cancel)
    choice = msg.exec_()

    if choice == QMessageBox.Cancel:
        print("[INFO] L'utilisateur a annulé le lancement.")
        sys.exit(0)

    use_interface = (choice == 0)


    if use_interface:
        # Mode interface VLC
        video_window = VideoWindow(video_path=None)
        video_window.resize(1024, 900)
        video_window.show()

        webcam_window = WebcamWindow()
        webcam_window.show()

        # Fonction pour afficher/masquer la fenêtre de la webcam
        def toggle_webcam(value):
            if value == "toggle":
                if webcam_window.isVisible():
                    webcam_window.hide()
                    return False
                else:
                    webcam_window.show()
                    return True
            elif isinstance(value, bool):
                if value:
                    webcam_window.show()
                else:
                    webcam_window.close()
                    app.quit()

        video_window.toggle_webcam_callback = toggle_webcam

        cap = None

        # Fonction pour configurer la caméra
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

        # Variables pour la gestion des gestes
        last_action = ""
        ready_to_gesture = False
        gesture_start_time = 0
        current_candidate_gesture = ""
        last_repeat_time = time.time()
        repeat_count = 0
        stop_timer = 0

        # Fonction de mise à jour appelée périodiquement
        def update():
            nonlocal last_action, ready_to_gesture, gesture_start_time
            nonlocal current_candidate_gesture, cap, last_repeat_time, repeat_count, stop_timer

            if cap is not None:
                ret, frame = cap.read()
                if not ret:
                    print("❌ Frame non lue depuis la webcam.")
                    return

                frame, hands = detector.detect_hands(frame)

                current_gesture_raw = ""

                # Gestion du geste STOP (deux mains ouvertes)
                if len(hands) == 2:
                    gestures = []
                    for h in hands:
                        gestures.append(detector.get_gesture(h.landmark))
                    if gestures.count("open") == 2:
                        if stop_timer == 0:
                            stop_timer = time.time()
                        elif time.time() - stop_timer >= STOP_HOLD_TIME:
                            print("[GESTURE] STOP confirmé avec deux mains ouvertes")
                            video_window.update_gesture("STOP")
                            set_gesture("STOP")
                            last_action = "STOP"
                            stop_timer = 0
                            return
                    else:
                        stop_timer = 0
                else:
                    stop_timer = 0

                # Gestion des gestes avec une seule main
                if len(hands) == 1:
                    gesture_raw = detector.get_gesture(hands[0].landmark)
                    current_gesture_raw = gesture_raw

                    if "closed" in gesture_raw:
                        ready_to_gesture = True
                        current_candidate_gesture = ""
                        gesture_start_time = 0
                        print("[INFO] Main fermée détectée : prêt à capter un geste")
                        video_window.update_gesture("closed")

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

                                    # Validation du geste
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
                                    repeat_count = 0

                # Répétition des gestes maintenus
                if last_action in REPEATABLE_GESTURES and current_gesture_raw == last_action:
                    now = time.time()
                    if now - last_repeat_time >= REPEAT_INTERVAL:
                        if last_action in ["move_right", "move_left"]:
                            repeat_count = min(repeat_count + 1, MAX_REPEAT_COUNT)
                            step = 5000 * repeat_count
                            print(f"[RÉPÉTITION] {last_action} x{repeat_count} → {step // 1000} sec")
                            if last_action == "move_right":
                                if video_window.player: video_window.player.skip_forward(step)
                            elif last_action == "move_left":
                                if video_window.player: video_window.player.skip_backward(step)
                        elif last_action == "thumb_up":
                            if video_window.player: video_window.player.volume_up()
                        elif last_action == "thumb_down":
                            if video_window.player: video_window.player.volume_down()
                        last_repeat_time = now
                else:
                    repeat_count = 0

                if webcam_window.isVisible():
                    webcam_window.update_frame(frame)

            # Gestion de la lecture automatique des vidéos
            if video_window.player and not video_window.player.is_playing():
                pos = video_window.player.get_position()
                if pos > 0.98:
                    if (video_window.current_video_index + 1) < len(video_window.video_playlist):
                        video_window.current_video_index += 1
                        next_video = video_window.video_playlist[video_window.current_video_index]
                        print(f"[INFO] Lecture suivante : {next_video}")
                        video_window.play_video(next_video)

            # Mise à jour de l'interface utilisateur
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

        # Configuration du timer pour appeler la fonction de mise à jour
        timer = QTimer()
        timer.timeout.connect(update)
        timer.start(30)

        sys.exit(app.exec_())

    else:
        # Mode extension YouTube
        print("[MODE] Extension YouTube sélectionnée.")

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

        ready_to_gesture = False
        gesture_start_time = 0
        current_candidate_gesture = HandDetector()
        is_playing = True

        # Fonction de mise à jour pour le mode extension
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

        # Configuration du timer pour appeler la fonction de mise à jour
        timer = QTimer()
        timer.timeout.connect(update_extension)
        timer.start(30)

        sys.exit(app.exec_())

if __name__ == "__main__":
    main()
