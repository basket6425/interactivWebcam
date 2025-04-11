import vlc
import time

class VideoPlayer:
    def __init__(self, path):
        self.video_path = path
        self.instance = vlc.Instance()
        self.player = self.instance.media_player_new()
        self.media = self.instance.media_new(self.video_path)
        self.player.set_media(self.media)
        self.volume = 50
        self.player.audio_set_volume(self.volume)
        self.hwnd = None

    def play(self):
        state = self.player.get_state()
        print(f"▶️ [VLC] play() - État : {state}")

        if state in [vlc.State.Ended, vlc.State.NothingSpecial, vlc.State.Stopped]:
            self.media = self.instance.media_new(self.video_path)
            self.player.set_media(self.media)
            if self.hwnd:
                self.player.set_hwnd(self.hwnd)
            self.player.play()
            time.sleep(0.1)
        elif state == vlc.State.Paused:
            self.player.pause()  # Reprend
        elif state != vlc.State.Playing:
            self.player.play()

    def pause(self):
        state = self.player.get_state()
        print(f"⏸️ [VLC] pause() - État : {state}")
        if state == vlc.State.Playing:
            self.player.pause()

    def stop(self):
        self.player.stop()

    def is_playing(self):
        return self.player.is_playing()

    def toggle_play_pause(self):
        if self.is_playing():
            self.pause()
        else:
            self.play()

    def volume_up(self):
        self.volume = min(100, self.volume + 10)
        print(f"🔊 Volume ↑ : {self.volume}")
        self.player.audio_set_volume(self.volume)

    def volume_down(self):
        self.volume = max(0, self.volume - 10)
        print(f"🔉 Volume ↓ : {self.volume}")
        self.player.audio_set_volume(self.volume)

    def skip_forward(self, ms=5000):
        current_time = self.player.get_time()
        if current_time != -1:
            self.player.set_time(current_time + ms)

    def skip_backward(self, ms=5000):
        current_time = self.player.get_time()
        if current_time != -1:
            self.player.set_time(current_time - ms)

    def set_output(self, win_id):
        self.hwnd = win_id
        self.player.set_hwnd(win_id)
