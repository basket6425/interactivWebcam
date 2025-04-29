import vlc
import time
import os

class VideoPlayer:
    def __init__(self, path: str):
        if not os.path.exists(path):
            raise FileNotFoundError(f"❌ Fichier vidéo introuvable : {path}")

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