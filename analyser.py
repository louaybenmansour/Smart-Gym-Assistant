"""Analyse une video sans interface et enregistre la version annotee.

Exemple : python analyser.py data/videos/squat_01.mp4 --sortie results/squat_01.mp4
"""
import argparse

import cv2

from gym.coach import Coach
from gym.dessin import annoter
from gym.exercices import EXERCICES
from gym.pose import DetecteurPose
from gym.video import lire


def main():
    p = argparse.ArgumentParser()
    p.add_argument("video")
    p.add_argument("--exercice", choices=EXERCICES, help="par defaut : automatique")
    p.add_argument("--modele", choices=["full", "lite"], default="full")
    p.add_argument("--sortie", help="chemin de la video annotee (.mp4)")
    args = p.parse_args()

    capture = cv2.VideoCapture(args.video)
    fps = capture.get(cv2.CAP_PROP_FPS) or 30
    capture.release()

    detecteur = DetecteurPose(args.modele)
    coach = Coach(detecteur, args.exercice)
    ecriture = None
    for image, t in lire(args.video):
        etat = coach.traiter(image, t)
        if etat["nouvelle"]:
            r = etat["nouvelle"]
            print(f"{t:6.1f} s  {EXERCICES[r.exercice].nom:18} {', '.join(r.erreurs) or 'correcte'}")
        if args.sortie:
            if ecriture is None:
                h, l = image.shape[:2]
                ecriture = cv2.VideoWriter(args.sortie, cv2.VideoWriter_fourcc(*"mp4v"), fps, (l, h))
            ecriture.write(annoter(image, etat))
    if ecriture:
        ecriture.release()
    detecteur.fermer()
    for ligne in coach.bilan():
        print(ligne)


if __name__ == "__main__":
    main()
