import time
import ctypes
import os

# === Charger libvlc.dll manuellement depuis le dossier du projet ===
dll_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "libvlc.dll"))

if os.path.exists(dll_path):
    try:
        ctypes.CDLL(dll_path)
        print(f"[INIT] libvlc.dll chargé depuis : {dll_path}")
    except Exception as e:
        print(f"[ERREUR] Impossible de charger libvlc.dll : {e}")
else:
    print(f"[ERREUR] libvlc.dll introuvable à : {dll_path}")

import vlc

class VideoPlayer:
    def __init__(self, path: str):
        if not os.path.exists(path):
            raise FileNotFoundError(f"❌ Fichier vidéo introuvable : {path}")

        dll_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "libvlc.dll"))
        try:
            ctypes.CDLL(dll_path)
            print(f"[INIT] libvlc.dll chargé depuis : {dll_path}")
        except Exception as e:
            raise RuntimeError(f"[ERREUR] Impossible de charger libvlc.dll : {e}")

        try:
            self.instance = vlc.Instance()
            print("[INIT] VLC Instance créée avec succès.")
        except Exception as e:
            raise RuntimeError(f"[CRITIQUE] Impossible d'initialiser VLC Instance : {e}")

        if self.instance is None:
            raise RuntimeError("[CRITIQUE] self.instance est None après vlc.Instance() — VLC est mal initialisé.")

        self.player = self.instance.media_player_new()
        if self.player is None:
            raise RuntimeError("[CRITIQUE] Impossible de créer le lecteur VLC — vérifiez les DLL et leur architecture.")

        self.video_path = path
        self.media = self.instance.media_new(self.video_path)
        self.player.set_media(self.media)

        self.volume = 50
        self.player.audio_set_volume(self.volume)
        self.hwnd = None  # ID de la fenêtre de sortie (pour PyQt)
        self.video_path = path
        self.instance = vlc.Instance()
        self.player = self.instance.media_player_new()
        self.media = self.instance.media_new(self.video_path)
        self.player.set_media(self.media)

        self.volume = 50
        self.player.audio_set_volume(self.volume)
        self.hwnd = None  # ID de la fenêtre de sortie (pour PyQt)

    def play(self):
        state = self.player.get_state()
        print(f"▶️ play() - État actuel : {str(state)}")

        if state in [vlc.State.Ended, vlc.State.NothingSpecial, vlc.State.Stopped]:
            self.media = self.instance.media_new(self.video_path)
            self.player.set_media(self.media)
            if self.hwnd:
                self.player.set_hwnd(self.hwnd)
            self.player.play()
            time.sleep(0.2)
        elif state == vlc.State.Paused:
            self.player.pause()
        elif state != vlc.State.Playing:
            self.player.play()

    def pause(self):
        state = self.player.get_state()
        print(f"⏸️ pause() - État actuel : {str(state)}")
        if state == vlc.State.Playing:
            self.player.pause()

    def stop(self):
        print("⏹️ stop()")
        self.player.stop()
        time.sleep(0.1)

    def is_playing(self):
        return self.player.is_playing()

    def toggle_play_pause(self):
        if self.is_playing():
            self.pause()
        else:
            self.play()

    def volume_up(self):
        self.volume = self.player.audio_get_volume()
        self.volume = min(100, self.volume + 10)
        self.player.audio_set_volume(self.volume)
        print(f"🔊 Volume augmenté → {self.volume}")

    def volume_down(self):
        self.volume = self.player.audio_get_volume()
        self.volume = max(0, self.volume - 10)
        self.player.audio_set_volume(self.volume)
        print(f"🔉 Volume diminué → {self.volume}")

    def skip_forward(self, ms=5000):
        current_time = self.player.get_time()
        if current_time != -1:
            self.player.set_time(current_time + ms)
            print(f"⏩ Avance de {ms} ms")

    def skip_backward(self, ms=5000):
        current_time = self.player.get_time()
        if current_time != -1:
            self.player.set_time(current_time - ms)
            print(f"⏪ Retour de {ms} ms")

    def set_output(self, win_id: int):
        self.hwnd = win_id
        self.player.set_hwnd(win_id)

    def load(self, path: str):
        """Recharge une nouvelle vidéo"""
        self.video_path = path
        self.media = self.instance.media_new(self.video_path)
        self.player.set_media(self.media)

    def get_position(self):
        """Renvoie la position actuelle de la vidéo (entre 0.0 et 1.0)"""
        return self.player.get_position()

    def get_time(self):
        """Retourne la position actuelle de la lecture en ms"""
        return self.player.get_time()

    def get_length(self):
        """Retourne la durée totale de la vidéo en ms"""
        return self.player.get_length()

    def get_volume(self):
        """Retourne le volume actuel"""
        return self.player.audio_get_volume()