import os
import sys
import time
import ctypes

# === Configuration du dossier VLC portable ===
# Définir le chemin absolu vers le dossier contenant VLC portable
vlc_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "vlc"))
dll_path = os.path.join(vlc_dir, "libvlc.dll")  # Chemin vers la DLL libvlc
plugin_path = os.path.join(vlc_dir, "plugins")  # Chemin vers le dossier des plugins VLC

# Ajouter le dossier VLC au PATH pour que python-vlc puisse trouver les DLL nécessaires
os.environ["PATH"] = vlc_dir + os.pathsep + os.environ.get("PATH", "")

# Spécifier à VLC où se trouvent les plugins pour éviter des erreurs silencieuses
os.environ["VLC_PLUGIN_PATH"] = plugin_path

# Charger la DLL libvlc
if os.path.exists(dll_path):
    try:
        ctypes.CDLL(dll_path)  # Charger la DLL avec ctypes
        print(f"[INIT] libvlc.dll chargé depuis : {dll_path}")
    except Exception as e:
        raise RuntimeError(f"[ERREUR] Impossible de charger libvlc.dll : {e}")
else:
    raise FileNotFoundError(f"[ERREUR] libvlc.dll introuvable à : {dll_path}")

# Importer le module python-vlc après avoir configuré l'environnement
import vlc


class VideoPlayer:
    def __init__(self, path: str):
        # Vérifier si le fichier vidéo existe
        if not os.path.exists(path):
            raise FileNotFoundError(f"❌ Fichier vidéo introuvable : {path}")

        try:
            # Créer une instance VLC
            self.instance = vlc.Instance()
            print("[INIT] VLC Instance créée avec succès.")
        except Exception as e:
            raise RuntimeError(f"[CRITIQUE] Impossible d'initialiser VLC : {e}")

        # Initialiser le lecteur multimédia
        self.player = self.instance.media_player_new()
        self.video_path = path
        self.media = self.instance.media_new(self.video_path)
        self.player.set_media(self.media)

        # Définir le volume initial
        self.volume = 50
        self.player.audio_set_volume(self.volume)
        self.hwnd = None  # Identifiant de la fenêtre pour l'affichage vidéo

    def get_state(self):
        # Retourner l'état actuel du lecteur
        return self.player.get_state()

    def play(self):
        # Démarrer ou reprendre la lecture
        state = self.player.get_state()
        print(f"▶️ play() - État actuel : {str(state)}")

        if state in [vlc.State.Ended, vlc.State.NothingSpecial, vlc.State.Stopped]:
            # Recharger le média si la lecture est terminée ou non commencée
            self.media = self.instance.media_new(self.video_path)
            self.player.set_media(self.media)
            if self.hwnd:
                self.player.set_hwnd(self.hwnd)  # Associer la fenêtre si nécessaire
            self.player.play()
            time.sleep(0.2)  # Pause pour permettre au lecteur de démarrer
        elif state == vlc.State.Paused:
            # Reprendre la lecture si elle est en pause
            self.player.pause()
        elif state != vlc.State.Playing:
            # Démarrer la lecture si elle n'est pas déjà en cours
            self.player.play()

    def pause(self):
        # Mettre en pause la lecture
        state = self.player.get_state()
        print(f"⏸️ pause() - État actuel : {str(state)}")
        if state == vlc.State.Playing:
            self.player.pause()

    def stop(self):
        # Arrêter la lecture
        print("⏹️ stop()")
        self.player.stop()
        time.sleep(0.1)

    def is_playing(self):
        # Vérifier si une vidéo est en cours de lecture
        return self.player.is_playing()

    def toggle_play_pause(self):
        # Basculer entre lecture et pause
        if self.is_playing():
            self.pause()
        else:
            self.play()

    def volume_up(self):
        # Augmenter le volume
        self.volume = self.player.audio_get_volume()
        self.volume = min(100, self.volume + 10)  # Limiter à 100
        self.player.audio_set_volume(self.volume)
        print(f"🔊 Volume augmenté → {self.volume}")

    def volume_down(self):
        # Diminuer le volume
        self.volume = self.player.audio_get_volume()
        self.volume = max(0, self.volume - 10)  # Limiter à 0
        self.player.audio_set_volume(self.volume)
        print(f"🔉 Volume diminué → {self.volume}")

    def skip_forward(self, ms=5000):
        # Avancer dans la vidéo de `ms` millisecondes
        current_time = self.player.get_time()
        if current_time != -1:
            self.player.set_time(current_time + ms)
            print(f"⏩ Avance de {ms} ms")

    def skip_backward(self, ms=5000):
        # Reculer dans la vidéo de `ms` millisecondes
        current_time = self.player.get_time()
        if current_time != -1:
            self.player.set_time(current_time - ms)
            print(f"⏪ Retour de {ms} ms")

    def set_output(self, win_id: int):
        # Associer une fenêtre pour l'affichage vidéo
        self.hwnd = win_id
        self.player.set_hwnd(win_id)

    def load(self, path: str):
        # Charger un nouveau fichier vidéo
        if not os.path.exists(path):
            raise FileNotFoundError(f"❌ Fichier vidéo introuvable : {path}")
        self.video_path = path
        self.media = self.instance.media_new(self.video_path)
        self.player.set_media(self.media)

    def get_position(self):
        # Obtenir la position actuelle de la lecture (en pourcentage)
        return self.player.get_position()

    def get_time(self):
        # Obtenir le temps actuel de lecture (en millisecondes)
        return self.player.get_time()

    def get_length(self):
        # Obtenir la durée totale de la vidéo (en millisecondes)
        return self.player.get_length()

    def get_volume(self):
        # Obtenir le volume actuel
        return self.player.audio_get_volume()
