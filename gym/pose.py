"""Detection et suivi des 33 points du corps avec MediaPipe Pose Landmarker."""
import urllib.request
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks.python import BaseOptions, vision

DOSSIER_MODELES = Path(__file__).parent.parent / "models"
URL = ("https://storage.googleapis.com/mediapipe-models/pose_landmarker/"
       "pose_landmarker_{0}/float16/latest/pose_landmarker_{0}.task")

# Indices des points utilises (numerotation MediaPipe)
EPAULE = {"gauche": 11, "droite": 12}
COUDE = {"gauche": 13, "droite": 14}
POIGNET = {"gauche": 15, "droite": 16}
HANCHE = {"gauche": 23, "droite": 24}
GENOU = {"gauche": 25, "droite": 26}
CHEVILLE = {"gauche": 27, "droite": 28}


def chemin_modele(variante):
    """Retourne le chemin du modele, en le telechargeant la premiere fois."""
    chemin = DOSSIER_MODELES / f"pose_landmarker_{variante}.task"
    if not chemin.exists():
        DOSSIER_MODELES.mkdir(exist_ok=True)
        temporaire = chemin.with_suffix(".part")
        urllib.request.urlretrieve(URL.format(variante), temporaire)
        temporaire.rename(chemin)
    return chemin


class DetecteurPose:
    def __init__(self, variante="full"):
        options = vision.PoseLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=str(chemin_modele(variante))),
            # Mode VIDEO : MediaPipe suit la personne d'une image a l'autre au
            # lieu de relancer une detection complete a chaque image.
            running_mode=vision.RunningMode.VIDEO,
            num_poses=1,
        )
        self.modele = vision.PoseLandmarker.create_from_options(options)
        self.dernier_ms = -1

    def detecter(self, image_bgr, t):
        """Retourne (points en pixels 33x2, visibilites 33) ou (None, None)."""
        # MediaPipe exige des temps strictement croissants
        ms = max(int(t * 1000), self.dernier_ms + 1)
        self.dernier_ms = ms
        rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
        image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        resultat = self.modele.detect_for_video(image, ms)
        if not resultat.pose_landmarks:
            return None, None
        h, l = image_bgr.shape[:2]
        points = resultat.pose_landmarks[0]
        # On passe en pixels : les coordonnees normalisees deforment les angles
        # quand la video n'est pas carree.
        xy = np.array([[p.x * l, p.y * h] for p in points])
        visibilite = np.array([p.visibility for p in points])
        return xy, visibilite

    def fermer(self):
        self.modele.close()
