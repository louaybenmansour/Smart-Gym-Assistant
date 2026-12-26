"""Assemble la chaine : pose -> lissage -> mesures -> compteurs."""
from collections import Counter

import numpy as np

from gym.compteur import Compteur
from gym.exercices import EXERCICES
from gym.lissage import FiltreOneEuro
from gym.mesures import calculer, choisir_cote
from gym.pose import EPAULE, HANCHE

PERTE_MAX = 1.0  # apres 1 s sans personne visible, on repart de zero


class Coach:
    """exercice=None : reconnaissance automatique parmi tous les exercices.

    En automatique, un compteur tourne pour chaque exercice. Comme les postures
    demandees s'excluent, seul le bon compteur peut finir un cycle : c'est lui
    qui donne le nom de l'exercice.
    """

    def __init__(self, detecteur, exercice=None, lissage=True):
        self.detecteur = detecteur
        self.filtre = FiltreOneEuro() if lissage else None
        cles = [exercice] if exercice else list(EXERCICES)
        self.compteurs = [Compteur(c, EXERCICES[c]) for c in cles]
        self.repetitions = []
        self.cote = None
        self.derniere_vue = None

    def traiter(self, image, t):
        """Analyse une image et retourne l'etat a afficher."""
        xy, visibilite = self.detecteur.detecter(image, t)
        if xy is None:
            if self.derniere_vue is not None and t - self.derniere_vue > PERTE_MAX:
                self._reset_suivi()
            return self._etat(None, None, None, None)

        self.derniere_vue = t
        if self.filtre:
            tronc = np.linalg.norm(xy[EPAULE["gauche"]] - xy[HANCHE["gauche"]])
            xy = self.filtre.filtrer(xy, t, echelle=max(tronc, 1))
        self.cote = choisir_cote(visibilite, self.cote)
        m = calculer(xy, visibilite, self.cote)

        nouvelle = None
        for compteur in self.compteurs:
            rep = compteur.mettre_a_jour(m, t)
            if rep:
                nouvelle = rep
                self.repetitions.append(rep)
        return self._etat(xy, visibilite, m, nouvelle)

    def _reset_suivi(self):
        self.derniere_vue = None
        self.cote = None
        if self.filtre:
            self.filtre.reset()
        for c in self.compteurs:
            c.reset()

    def _etat(self, xy, visibilite, mesures, nouvelle):
        exercice = self.repetitions[-1].exercice if self.repetitions else None
        if len(self.compteurs) == 1:
            exercice = self.compteurs[0].cle
        # Un effort en cours est plus recent que la derniere repetition
        for c in self.compteurs:
            if c.etat == "effort":
                exercice = c.cle
        actif = next((c for c in self.compteurs if c.cle == exercice), None)
        faites = [r for r in self.repetitions if r.exercice == exercice]
        return {
            "xy": xy, "visibilite": visibilite, "mesures": mesures,
            "cote": self.cote, "nouvelle": nouvelle, "exercice": exercice,
            "reps": len(faites),
            "correctes": sum(r.correcte for r in faites),
            "erreurs": faites[-1].erreurs if faites else [],
            "progression": actif.progression(mesures) if actif and mesures else 0.0,
        }

    def bilan(self):
        """Une ligne par exercice : total, correctes, erreur la plus frequente."""
        lignes = []
        for cle, ex in EXERCICES.items():
            reps = [r for r in self.repetitions if r.exercice == cle]
            if not reps:
                continue
            erreurs = Counter(e for r in reps for e in r.erreurs)
            lignes.append({
                "Exercice": ex.nom,
                "Repetitions": len(reps),
                "Correctes": sum(r.correcte for r in reps),
                "Duree moyenne (s)": round(sum(r.fin - r.debut for r in reps) / len(reps), 1),
                "A corriger": erreurs.most_common(1)[0][0] if erreurs else "-",
            })
        return lignes
