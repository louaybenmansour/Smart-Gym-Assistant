"""Description des exercices : posture attendue, seuils et controle technique.

Pour ajouter un exercice, il suffit d'ajouter une entree dans EXERCICES.
"""
from dataclasses import dataclass
from typing import Callable

TRONC_ALLONGE = 55  # au-dela, on considere que la personne est au sol
# Duree minimale (s) de la phase active, entre la sortie et le retour a la
# position de repos. Une repetition complete dure un peu plus longtemps.
DUREE_MIN = 0.6


@dataclass
class Exercice:
    nom: str
    signal: str          # mesure qui varie pendant le mouvement
    repos: float         # valeur du signal en position de depart
    effort: float        # valeur a atteindre pour que la repetition compte
    posture: Callable    # mesures d'une image -> True si posture compatible
    controle: Callable   # mesures d'une repetition -> liste d'erreurs


def valeurs(rep, nom):
    return [m[nom] for m in rep if m[nom] is not None]


# --- Postures : c'est ce qui permet de distinguer les exercices ---

def debout(m):
    return m["tronc"] is not None and m["tronc"] < TRONC_ALLONGE


def posture_pompe(m):
    return m["tronc"] is not None and m["tronc"] >= TRONC_ALLONGE


def posture_curl(m):
    # Le bras reste le long du corps
    return debout(m) and m["bras_tronc"] is not None and m["bras_tronc"] < 50


def posture_developpe(m):
    # Les mains restent a hauteur d'epaule ou au-dessus
    return debout(m) and m["poignet_haut"] is not None and m["poignet_haut"] > -0.2


# --- Controle technique d'une repetition terminee ---

def controle_squat(rep):
    erreurs = []
    if min(valeurs(rep, "genou")) > 100:
        erreurs.append("Descends plus bas")
    if max(valeurs(rep, "tronc")) > 45:
        erreurs.append("Redresse le buste")
    # Les genoux rentrent surtout en bas du mouvement
    bas = [m for m in rep if m["genou"] is not None and m["genou"] < 130]
    ecarts = valeurs(bas, "ecart_genoux")
    if ecarts and sorted(ecarts)[len(ecarts) // 2] < 0.75:
        erreurs.append("Pousse les genoux vers l'exterieur")
    return erreurs


def controle_pompe(rep):
    erreurs = []
    if min(valeurs(rep, "coude")) > 100:
        erreurs.append("Descends plus bas")
    alignement = valeurs(rep, "alignement")
    if alignement and sorted(alignement)[len(alignement) // 2] < 155:
        erreurs.append("Garde le corps aligne")
    return erreurs


def controle_curl(rep):
    erreurs = []
    if min(valeurs(rep, "coude")) > 60:
        erreurs.append("Monte la charge plus haut")
    if max(valeurs(rep, "bras_tronc")) > 35:
        erreurs.append("Garde le coude pres du corps")
    tronc = valeurs(rep, "tronc")
    if max(tronc) - min(tronc) > 15:
        erreurs.append("Ne balance pas le buste")
    return erreurs


def controle_developpe(rep):
    erreurs = []
    if max(valeurs(rep, "coude")) < 160:
        erreurs.append("Tends completement les bras")
    if max(valeurs(rep, "tronc")) > 20:
        erreurs.append("Ne cambre pas le dos")
    return erreurs


# Les seuils de comptage sont volontairement plus larges que ceux du controle :
# une repetition incomplete est comptee, mais signalee comme incorrecte.
EXERCICES = {
    "squat": Exercice("Squat", "genou", 155, 125, debout, controle_squat),
    "pompe": Exercice("Pompe", "coude", 145, 120, posture_pompe, controle_pompe),
    "curl": Exercice("Curl biceps", "coude", 140, 85, posture_curl, controle_curl),
    # Ici le depart est bras flechis : le signal augmente pendant l'effort
    "developpe": Exercice("Developpe epaules", "coude", 105, 145,
                          posture_developpe, controle_developpe),
}
