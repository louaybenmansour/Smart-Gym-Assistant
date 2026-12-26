"""Annotations dessinees sur l'image."""
import cv2

from gym.exercices import EXERCICES
from gym.mesures import VISIBILITE_MIN
from gym.pose import COUDE, GENOU

SEGMENTS = [(11, 12), (11, 13), (13, 15), (12, 14), (14, 16), (11, 23), (12, 24),
            (23, 24), (23, 25), (25, 27), (24, 26), (26, 28)]
VERT, ORANGE, BLANC, NOIR = (80, 200, 80), (0, 140, 255), (255, 255, 255), (30, 30, 30)


def texte(image, contenu, position, taille, couleur=BLANC):
    cv2.putText(image, contenu, position, cv2.FONT_HERSHEY_SIMPLEX, taille,
                NOIR, 5, cv2.LINE_AA)
    cv2.putText(image, contenu, position, cv2.FONT_HERSHEY_SIMPLEX, taille,
                couleur, 2, cv2.LINE_AA)


def annoter(image, etat):
    image = image.copy()
    h, l = image.shape[:2]
    couleur = ORANGE if etat["erreurs"] else VERT
    xy, vis = etat["xy"], etat["visibilite"]

    if xy is None:
        texte(image, "Personne non detectee", (20, h - 25), 0.8, ORANGE)
    else:
        points = xy.astype(int)
        for a, b in SEGMENTS:
            if min(vis[a], vis[b]) >= VISIBILITE_MIN:
                cv2.line(image, tuple(map(int, points[a])), tuple(map(int, points[b])),
                         couleur, 3, cv2.LINE_AA)
                for i in (a, b):
                    cv2.circle(image, tuple(map(int, points[i])), 5, BLANC, -1, cv2.LINE_AA)

    if etat["exercice"]:
        ex = EXERCICES[etat["exercice"]]
        texte(image, ex.nom, (20, 40), 1.0)
        texte(image, f"Reps : {etat['reps']}  ({etat['correctes']} correctes)", (20, 80), 0.8)
        for i, erreur in enumerate(etat["erreurs"]):
            texte(image, erreur, (20, 120 + 35 * i), 0.8, ORANGE)
        # Angle affiche a cote de l'articulation suivie
        if xy is not None and etat["mesures"][ex.signal] is not None:
            articulation = GENOU if ex.signal == "genou" else COUDE
            x, y = xy[articulation[etat["cote"]]].astype(int)
            texte(image, f"{etat['mesures'][ex.signal]:.0f} deg", (int(x) + 12, int(y)), 0.7)
        # Jauge d'amplitude a droite
        haut, bas = int(h * 0.25), int(h * 0.75)
        niveau = int(bas - etat["progression"] * (bas - haut))
        cv2.rectangle(image, (l - 40, haut), (l - 20, bas), BLANC, 2)
        cv2.rectangle(image, (l - 38, niveau), (l - 22, bas), couleur, -1)
    return image
