// Dernier geste détecté
let lastGesture = "";
// Compteur pour suivre les répétitions du même geste
let repeatCounter = 0;
// Intervalle de répétition pour les gestes répétables (toutes les 5 itérations, soit environ 1 seconde)
let repeatInterval = 5;

// Exécuter une fonction toutes les 200ms (5 fois par seconde)
setInterval(() => {
  // Récupérer le geste depuis le serveur local
  fetch("http://localhost:5000/gesture")
    .then((res) => res.text()) // Lire la réponse en tant que texte
    .then((gesture) => {
      // Sélectionner l'élément vidéo sur la page
      const video = document.querySelector("video");
      // Si aucune vidéo, aucun geste ou geste "closed", ne rien faire
      if (!video || !gesture || gesture === "closed") return;

      // Si le geste est le même que le précédent, incrémenter le compteur
      if (gesture === lastGesture) {
        repeatCounter++;
      } else {
        // Sinon, réinitialiser le compteur
        repeatCounter = 0;
      }

      // Liste des gestes à exécuter immédiatement
      const immediate = ["play", "pause", "STOP", "thumb_up", "thumb_down"];
      // Liste des gestes répétables
      const repeatable = ["move_right", "move_left"];

      // Si le geste est immédiat, l'exécuter directement
      if (immediate.includes(gesture)) {
        applyGesture(gesture, video);
      } 
      // Si le geste est répétable et que l'intervalle est atteint, l'exécuter
      else if (repeatable.includes(gesture) && repeatCounter % repeatInterval === 0) {
        applyGesture(gesture, video);
      }

      // Mettre à jour le dernier geste détecté
      lastGesture = gesture;
    });
}, 200); // Intervalle de 200ms

// Fonction pour appliquer un geste à la vidéo
function applyGesture(gesture, video) {
  switch (gesture) {
    case "play":
      // Lancer la lecture de la vidéo
      video.play();
      break;
    case "pause":
      // Mettre la vidéo en pause
      video.pause();
      break;
    case "STOP":
      // Arrêter la vidéo et revenir au début
      video.pause();
      video.currentTime = 0;
      break;
    case "move_right":
      // Avancer de 5 secondes
      video.currentTime += 5;
      console.log("⏩ +5s");
      break;
    case "move_left":
      // Reculer de 5 secondes
      video.currentTime -= 5;
      console.log("⏪ -5s");
      break;
    case "thumb_up":
      // Augmenter le volume (désactiver le mute si nécessaire)
      video.muted = false;
      try {
        const newVol = Math.min(1, video.volume + 0.1); // Limiter le volume à 100%
        video.volume = newVol;
        console.log("🔊 Volume:", Math.round(newVol * 100) + "%");
      } catch (e) {
        console.warn("⚠️ Impossible de modifier le volume", e);
      }
      break;
    case "thumb_down":
      // Diminuer le volume (désactiver le mute si nécessaire)
      video.muted = false;
      try {
        const newVol = Math.max(0, video.volume - 0.1); // Limiter le volume à 0%
        video.volume = newVol;
        console.log("🔉 Volume:", Math.round(newVol * 100) + "%");
      } catch (e) {
        console.warn("⚠️ Impossible de modifier le volume", e);
      }
      break;
  }
}
