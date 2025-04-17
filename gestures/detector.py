import cv2
import mediapipe as mp

class HandDetector:
    def __init__(self, max_hands=2, detection_confidence=0.7):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=max_hands,
            min_detection_confidence=detection_confidence,
            min_tracking_confidence=0.5
        )
        self.drawer = mp.solutions.drawing_utils
        self.last_x = None  # Pour mouvement latéral
        self.motion_threshold = 0.05  # Sensibilité du mouvement (ajustable)

    def detect_hands(self, frame):
        """Convertit le frame en RGB et retourne la frame annotée + les landmarks détectés."""
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb)
        landmarks_list = []

        if results.multi_hand_landmarks:
            for hand in results.multi_hand_landmarks:
                self.drawer.draw_landmarks(
                    frame, hand, self.mp_hands.HAND_CONNECTIONS)
                landmarks_list.append(hand)

        return frame, landmarks_list

    def get_gesture(self, landmarks):
        """Analyse les landmarks pour identifier les gestes simples définis."""
        gestures = []

        if not landmarks or len(landmarks) < 21:
            return ""

        # Vérifie quels doigts sont levés
        fingers_up = 0
        tips = [4, 8, 12, 16, 20]  # pouce, index, majeur, annulaire, auriculaire

        for tip_id in tips[1:]:  # on ignore le pouce dans cette boucle
            if landmarks[tip_id].y < landmarks[tip_id - 2].y:
                fingers_up += 1

        if fingers_up >= 4:
            gestures.append("open")
        elif fingers_up == 0:
            gestures.append("closed")

        # Détection pouce levé ou baissé
        thumb_tip = landmarks[4]
        thumb_base = landmarks[2]
        if thumb_tip.y < thumb_base.y:
            gestures.append("thumb_up")
        elif thumb_tip.y > thumb_base.y:
            gestures.append("thumb_down")

        # Mouvement gauche/droite
        wrist_x = landmarks[0].x
        if self.last_x is not None:
            delta_x = wrist_x - self.last_x
            if abs(delta_x) > self.motion_threshold:
                if delta_x > 0:
                    gestures.append("move_right")
                else:
                    gestures.append("move_left")
        self.last_x = wrist_x

        return ", ".join(gestures)
