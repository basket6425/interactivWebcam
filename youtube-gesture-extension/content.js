// Fonction pour contrôler le volume via le vrai player YouTube
function setYouTubeVolume(newVolume) {
  const player = document.querySelector('#movie_player');
  if (player && typeof player.setVolume === 'function') {
    player.setVolume(newVolume);
    window.lastVolume = newVolume; // mémorise localement
  }
}

// Initialise le volume mémorisé une fois (si pas déjà fait)
if (window.lastVolume === undefined) {
  const player = document.querySelector('#movie_player');
  if (player && typeof player.getVolume === 'function') {
    window.lastVolume = player.getVolume();
  } else {
    window.lastVolume = 50; // valeur par défaut
  }
}

setInterval(() => {
  fetch("http://localhost:5000/gesture")
    .then(res => res.text())
    .then(gesture => {
      gesture = gesture.trim();
      if (gesture === "idle") return;

      console.log("[GESTURE] Reçu depuis Flask :", gesture);

      const video = document.querySelector("video");
      if (!video) return;

      switch (gesture) {
        case "play":
          video.play();
          break;
        case "pause":
          video.pause();
          break;
        case "thumb_up":
          const volUp = Math.min(100, (window.lastVolume || 50) + 50);
          setYouTubeVolume(volUp);
          break;
        case "thumb_down":
          const volDown = Math.max(0, (window.lastVolume || 50) - 50);
          setYouTubeVolume(volDown);
          break;
        case "move_right":
          video.currentTime += 5;
          break;
        case "move_left":
          video.currentTime -= 5;
          break;
      }
    })
    .catch(err => console.error("Erreur de fetch :", err));
}, 1000);
