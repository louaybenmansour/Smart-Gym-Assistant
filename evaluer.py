"""Compare les resultats de l'application aux annotations manuelles.

Exemple :
    python evaluer.py                              # configuration retenue
    python evaluer.py --sans-lissage               # baseline
    python evaluer.py --modele lite
"""
import argparse
import time
from collections import Counter
from pathlib import Path

import pandas as pd

from gym.coach import Coach
from gym.pose import DetecteurPose
from gym.video import lire

DONNEES = Path("data")


def evaluer_video(chemin, modele, lissage):
    detecteur = DetecteurPose(modele)
    coach = Coach(detecteur, lissage=lissage)
    images = detectees = 0
    debut = time.time()
    for image, t in lire(str(chemin)):
        images += 1
        detectees += coach.traiter(image, t)["xy"] is not None
    duree = time.time() - debut
    detecteur.fermer()
    # Exercice reconnu = celui qui a le plus de repetitions
    compte = Counter(r.exercice for r in coach.repetitions)
    return {
        "exercice_predit": compte.most_common(1)[0][0] if compte else "aucun",
        "reps_predites": len(coach.repetitions),
        "correctes_predites": sum(r.correcte for r in coach.repetitions),
        "taux_detection": round(detectees / max(images, 1), 3),
        "fps": round(images / duree, 1),
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--annotations", default=DONNEES / "annotations.csv")
    p.add_argument("--modele", choices=["full", "lite"], default="full")
    p.add_argument("--sans-lissage", action="store_true")
    args = p.parse_args()

    annotations = pd.read_csv(args.annotations)
    if annotations.empty:
        raise SystemExit("Aucune video annotee dans " + str(args.annotations))
    lignes = []
    for a in annotations.to_dict("records"):
        r = evaluer_video(DONNEES / "videos" / a["video"], args.modele, not args.sans_lissage)
        print(a["video"], r)
        lignes.append({**a, **r})
    df = pd.DataFrame(lignes)

    ecart = (df["reps_predites"] - df["reps"]).abs()
    ecart_correctes = (df["correctes_predites"] - df["reps_correctes"]).abs()
    print(f"\nVideos evaluees              : {len(df)}")
    print(f"Reconnaissance de l'exercice : {(df['exercice_predit'] == df['exercice']).mean():.0%}")
    print(f"MAE du comptage              : {ecart.mean():.2f} repetition")
    print(f"Comptage exact               : {(ecart == 0).mean():.0%}")
    print(f"Comptage a +/- 1             : {(ecart <= 1).mean():.0%}")
    print(f"MAE des reps correctes       : {ecart_correctes.mean():.2f}")
    print(f"Vitesse moyenne              : {df['fps'].mean():.1f} images/s")
    print("\nMatrice de confusion :")
    print(pd.crosstab(df["exercice"], df["exercice_predit"]))

    nom = f"evaluation_{args.modele}{'_sans_lissage' if args.sans_lissage else ''}.csv"
    Path("results").mkdir(exist_ok=True)
    df.to_csv(Path("results") / nom, index=False)


if __name__ == "__main__":
    main()
