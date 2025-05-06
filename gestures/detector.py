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

        # Stabilisation du geste
        self.last_gesture = ""
        self.gesture_counter = 0
        self.gesture_hold_frames = 5  # nombre de frames avant validation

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

    def is_finger_up(self, landmarks, tip_id, pip_id, threshold=0.02):
        return landmarks[tip_id].y < landmarks[pip_id].y - threshold

    def get_gesture(self, landmarks):
        """Analyse les landmarks pour identifier les gestes définis."""
        if not landmarks or len(landmarks) < 21:
            self._reset_stabilization()
            return ""

        # Statut des doigts
        thumb_up = self.is_finger_up(landmarks, 4, 2, threshold=0.04)
        index_up   = self.is_finger_up(landmarks, 8, 6)
        middle_up  = self.is_finger_up(landmarks, 12, 10)
        ring_up    = self.is_finger_up(landmarks, 16, 14)
        pinky_up   = self.is_finger_up(landmarks, 20, 18)

        gesture = ""

        # === GESTES COMPOSÉS ===
        if thumb_up and index_up and middle_up and not ring_up and not pinky_up:
            gesture = "move_right"
        elif thumb_up and index_up and not ring_up and pinky_up:
            gesture = "move_left"

        # === OPEN : tous les doigts bien levés + pouce visible
        fingers_extended = sum([
            self.is_finger_up(landmarks, 8, 6, 0.035),   # index
            self.is_finger_up(landmarks, 12, 10, 0.035), # middle
            self.is_finger_up(landmarks, 16, 14, 0.035), # ring
            self.is_finger_up(landmarks, 20, 18, 0.035)  # pinky
        ])
        thumb_extended = self.is_finger_up(landmarks, 4, 2, 0.025)

        if fingers_extended >= 4 and thumb_extended:
            gesture = "open"

        # === CLOSED : tous doigts repliés (y très proches de base) + pouce pas levé
        fingers_down = sum([
            not self.is_finger_up(landmarks, 8, 6, 0.03),
            not self.is_finger_up(landmarks, 12, 10, 0.03),
            not self.is_finger_up(landmarks, 16, 14, 0.03),
            not self.is_finger_up(landmarks, 20, 18, 0.03)
        ])
        thumb_folded = not self.is_finger_up(landmarks, 4, 2, 0.02)

        if fingers_down >= 4 and thumb_folded:
            gesture = "closed"

        # ✅ volume up : pouce levé, autres doigts fermés ou presque
        elif thumb_up and sum([index_up, middle_up, ring_up, pinky_up]) == 0:
            gesture = "thumb_up"

        # Thumb down : pouce clairement sous le poignet et les autres doigts repliés ou neutres
        thumb_tip_y = landmarks[4].y
        wrist_y = landmarks[0].y
        thumb_down_condition = thumb_tip_y - wrist_y > 0.1  # distance verticale suffisante

        other_fingers_up = sum([index_up, middle_up, ring_up, pinky_up])

        if thumb_down_condition and other_fingers_up <= 1:
            gesture = "thumb_down"

        # Stabilisation : garder un geste que si répété plusieurs frames
        if gesture == self.last_gesture and gesture != "":
            self.gesture_counter += 1
            if self.gesture_counter >= self.gesture_hold_frames:
                return gesture
        else:
            self.last_gesture = gesture
            self.gesture_counter = 1

        return ""  # Rien à valider pour le moment

    def _reset_stabilization(self):
        self.last_gesture = ""
        self.gesture_counter = 0
