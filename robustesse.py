"""Teste la robustesse : les vidéos annotées sont dégradées puis réanalysées.

Ce sont des variantes artificielles de vidéos existantes, pas de nouvelles vidéos.
Exemple : python robustesse.py
"""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np
import pandas as pd

from gym.coach import Coach
from gym.pose import DetecteurPose
from gym.video import lire


def sombre(image):
    return (255 * (image / 255.0) ** 2.5).astype(np.uint8)


def basse_resolution(image):
    h, l = image.shape[:2]
    petite = cv2.resize(image, (int(l * 160 / h), 160), interpolation=cv2.INTER_AREA)
    return cv2.resize(petite, (l, h))


def bruit(image):
    grain = np.random.default_rng(0).normal(0, 25, image.shape)
    return np.clip(image + grain, 0, 255).astype(np.uint8)


VARIANTES = {
    "originale": lambda image: image,
    "miroir": lambda image: cv2.flip(image, 1),
    "sombre": sombre,
    "basse_resolution": basse_resolution,
    "bruit": bruit,
}


def analyser(tache):
    annotation, variante = tache
    detecteur = DetecteurPose("full")
    coach = Coach(detecteur)
    for image, t in lire(str(Path("data/videos") / annotation["video"])):
        coach.traiter(np.ascontiguousarray(VARIANTES[variante](image)), t)
    detecteur.fermer()
    compte = Counter(r.exercice for r in coach.repetitions)
    return {
        "video": annotation["video"], "variante": variante,
        "exercice": annotation["exercice"], "reps": annotation["reps"],
        "exercice_predit": compte.most_common(1)[0][0] if compte else "aucun",
        "reps_predites": len(coach.repetitions),
    }


def main():
    annotations = pd.read_csv("data/annotations.csv").to_dict("records")
    taches = [(a, v) for a in annotations for v in VARIANTES]
    with ProcessPoolExecutor(4) as pool:
        df = pd.DataFrame(pool.map(analyser, taches))
    df.to_csv("results/robustesse.csv", index=False)
    df["reconnu"] = df["exercice"] == df["exercice_predit"]
    df["ecart"] = (df["reps"] - df["reps_predites"]).abs()
    print(df.groupby("variante", sort=False).agg(
        reconnaissance=("reconnu", "mean"), mae=("ecart", "mean")).round(2))


if __name__ == "__main__":
    main()
