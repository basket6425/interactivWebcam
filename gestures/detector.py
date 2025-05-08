import cv2
import mediapipe as mp

class HandDetector:
    def __init__(self, max_hands=2, detection_confidence=0.7):
        # Initialisation des modules Mediapipe pour la détection des mains
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,  # Mode vidéo (non statique)
            max_num_hands=max_hands,  # Nombre maximum de mains à détecter
            min_detection_confidence=detection_confidence,  # Confiance minimale pour la détection
            min_tracking_confidence=0.5  # Confiance minimale pour le suivi
        )
        self.drawer = mp.solutions.drawing_utils  # Utilitaire pour dessiner les landmarks

        # Variables pour stabiliser la reconnaissance des gestes
        self.last_gesture = ""  # Dernier geste détecté
        self.gesture_counter = 0  # Compteur pour valider un geste
        self.gesture_hold_frames = 5  # Nombre de frames nécessaires pour valider un geste

    def detect_hands(self, frame):
        """Détecte les mains dans une image et retourne l'image annotée avec les landmarks."""
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)  # Conversion en RGB pour Mediapipe
        results = self.hands.process(rgb)  # Détection des mains
        landmarks_list = []

        if results.multi_hand_landmarks:  # Si des mains sont détectées
            for hand in results.multi_hand_landmarks:
                # Dessiner les landmarks et connexions sur l'image
                self.drawer.draw_landmarks(
                    frame, hand, self.mp_hands.HAND_CONNECTIONS)
                landmarks_list.append(hand)  # Ajouter les landmarks détectés

        return frame, landmarks_list  # Retourne l'image annotée et les landmarks

    def is_finger_up(self, landmarks, tip_id, pip_id, threshold=0.02):
        """Vérifie si un doigt est levé en comparant les positions des articulations."""
        return landmarks[tip_id].y < landmarks[pip_id].y - threshold

    def get_gesture(self, landmarks):
        """Analyse les landmarks pour identifier les gestes prédéfinis."""
        if not landmarks or len(landmarks) < 21:  # Vérifie si les landmarks sont valides
            self._reset_stabilization()  # Réinitialise la stabilisation si invalide
            return ""

        # Statut des doigts (levé ou non)
        thumb_up = self.is_finger_up(landmarks, 4, 2, threshold=0.04)  # Pouce
        index_up = self.is_finger_up(landmarks, 8, 6)  # Index
        middle_up = self.is_finger_up(landmarks, 12, 10)  # Majeur
        ring_up = self.is_finger_up(landmarks, 16, 14)  # Annulaire
        pinky_up = self.is_finger_up(landmarks, 20, 18)  # Auriculaire

        gesture = ""  # Geste détecté

        # === GESTES COMPOSÉS ===
        if thumb_up and index_up and middle_up and not ring_up and not pinky_up:
            gesture = "move_right"  # Geste pour déplacer à droite
        elif thumb_up and index_up and not ring_up and pinky_up:
            gesture = "move_left"  # Geste pour déplacer à gauche

        # === GESTE "OUVERT" : tous les doigts levés + pouce visible
        fingers_extended = sum([
            self.is_finger_up(landmarks, 8, 6, 0.035),   # Index
            self.is_finger_up(landmarks, 12, 10, 0.035), # Majeur
            self.is_finger_up(landmarks, 16, 14, 0.035), # Annulaire
            self.is_finger_up(landmarks, 20, 18, 0.035)  # Auriculaire
        ])
        thumb_extended = self.is_finger_up(landmarks, 4, 2, 0.025)  # Pouce

        if fingers_extended >= 4 and thumb_extended:
            gesture = "open"  # Geste "ouvert"

        # === GESTE "FERMÉ" : doigts repliés vers la paume
        closed_score = 0
        for tip_id, pip_id in [(8, 6), (12, 10), (16, 14), (20, 18)]:  # Index à auriculaire
            tip_y = landmarks[tip_id].y
            base_y = landmarks[pip_id].y
            if tip_y - base_y > -0.02:  # Doigt replié ou neutre
                closed_score += 1

        thumb_folded = landmarks[4].y > landmarks[3].y  # Pouce replié ou neutre

        if closed_score >= 3 and thumb_folded:
            gesture = "closed"  # Geste "fermé"

        # === GESTE "POUCE LEVÉ" : pouce levé, autres doigts fermés
        elif thumb_up and sum([index_up, middle_up, ring_up, pinky_up]) == 0:
            gesture = "thumb_up"

        # === GESTE "POUCE BAISSÉ" : pouce sous le poignet, autres doigts repliés
        thumb_tip_y = landmarks[4].y
        wrist_y = landmarks[0].y
        thumb_down_condition = thumb_tip_y - wrist_y > 0.1  # Distance verticale suffisante

        other_fingers_up = sum([index_up, middle_up, ring_up, pinky_up])

        if thumb_down_condition and other_fingers_up <= 1:
            gesture = "thumb_down"

        # Stabilisation : valider un geste uniquement s'il est répété plusieurs frames
        if gesture == self.last_gesture and gesture != "":
            self.gesture_counter += 1
            if self.gesture_counter >= self.gesture_hold_frames:
                return gesture  # Retourne le geste validé
        else:
            self.last_gesture = gesture  # Met à jour le dernier geste détecté
            self.gesture_counter = 1  # Réinitialise le compteur

        return ""  # Aucun geste validé pour le moment

    def _reset_stabilization(self):
        """Réinitialise les variables de stabilisation des gestes."""
        self.last_gesture = ""
        self.gesture_counter = 0
