import cv2
import mediapipe as mp

class HandDetector:
    def __init__(self, max_hands=2, detection_confidence=0.7):
        self.hands_module = mp.solutions.hands
        self.hands = self.hands_module.Hands(
            max_num_hands=max_hands,
            min_detection_confidence=detection_confidence)
        self.draw_utils = mp.solutions.drawing_utils

        # 🛠️ Ajoute ces deux lignes :
        self.last_x = None
        self.motion_threshold = 0.05


    def detect_hands(self, frame):
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb_frame)
        hands_landmarks = []

        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                self.draw_utils.draw_landmarks(
                    frame, hand_landmarks, self.hands_module.HAND_CONNECTIONS)
                hands_landmarks.append(hand_landmarks)

        return frame, hands_landmarks

    def get_gesture(self, landmarks):
        gestures = []

        # Détection main ouverte / fermée
        fingers_up = 0
        tips_ids = [4, 8, 12, 16, 20]

        for tip_id in tips_ids[1:]:
            if landmarks[tip_id].y < landmarks[tip_id - 2].y:
                fingers_up += 1

        if fingers_up >= 4:
            gestures.append("open")
        elif fingers_up == 0:
            gestures.append("closed")

        # Détection pouce levé/baissé
        thumb_tip = landmarks[4]
        thumb_base = landmarks[2]

        if thumb_tip.y < thumb_base.y:
            gestures.append("thumb_up")
        elif thumb_tip.y > thumb_base.y:
            gestures.append("thumb_down")

        # Détection mouvement gauche / droite
        center_x = landmarks[0].x  # Poignet

        if self.last_x is not None:
            dx = center_x - self.last_x

            if abs(dx) > self.motion_threshold:
                if dx > 0:
                    gestures.append("move_right")
                else:
                    gestures.append("move_left")

        self.last_x = center_x  # Mémorise pour le prochain tour

        return ", ".join(gestures)

