"""Lecture d'une video ou de la webcam, image par image, avec le temps."""
import time

import cv2

HAUTEUR_MAX = 720


def lire(source):
    """Genere (image, temps en secondes). source : chemin ou numero de camera."""
    camera = isinstance(source, int)
    capture = cv2.VideoCapture(source)
    if not capture.isOpened():
        raise IOError(f"Impossible d'ouvrir la source video : {source}")
    fps = capture.get(cv2.CAP_PROP_FPS) or 30
    debut, numero = time.time(), 0
    try:
        while True:
            ok, image = capture.read()
            if not ok:
                return
            # Fichier : temps de la video. Camera : temps reel.
            t = time.time() - debut if camera else numero / fps
            numero += 1
            h, l = image.shape[:2]
            if h > HAUTEUR_MAX:
                image = cv2.resize(image, (int(l * HAUTEUR_MAX / h), HAUTEUR_MAX))
            yield image, t
    finally:
        capture.release()
