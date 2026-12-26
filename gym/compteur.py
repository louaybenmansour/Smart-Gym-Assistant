"""Comptage des repetitions par machine a etats : repos -> effort -> repos."""
from dataclasses import dataclass

from gym.exercices import DUREE_MIN

TOLERANCE = 0.4      # duree (s) pendant laquelle une posture fausse est toleree
DUREE_BRUIT = 0.4    # un cycle plus court est du bruit, pas une repetition


@dataclass
class Repetition:
    exercice: str
    debut: float
    fin: float
    erreurs: list

    @property
    def correcte(self):
        return not self.erreurs


class Compteur:
    def __init__(self, cle, exercice):
        self.cle = cle
        self.ex = exercice
        # +1 si le signal augmente pendant l'effort, -1 s'il diminue
        self.sens = 1 if exercice.effort > exercice.repos else -1
        self.reset()

    def reset(self):
        self.etat = "attente"   # attente -> repos -> effort -> repos ...
        self.mesures = []
        self.debut = None
        self.dernier_ok = None

    def progression(self, m):
        """0 en position de depart, 1 quand l'amplitude demandee est atteinte."""
        v = m[self.ex.signal]
        if v is None:
            return 0.0
        p = (v - self.ex.repos) / (self.ex.effort - self.ex.repos)
        return float(min(max(p, 0), 1))

    def mettre_a_jour(self, m, t):
        """Traite une image ; retourne une Repetition si elle vient de finir."""
        v = m[self.ex.signal]
        if v is None or not self.ex.posture(m):
            if self.dernier_ok is not None and t - self.dernier_ok > TOLERANCE:
                self.reset()
            return None
        self.dernier_ok = t

        au_repos = (v - self.ex.repos) * self.sens <= 0
        en_effort = (v - self.ex.effort) * self.sens >= 0

        if au_repos:
            terminee = None
            if self.etat == "effort" and t - self.debut >= DUREE_BRUIT:
                self.mesures.append(m)
                erreurs = self.ex.controle(self.mesures)
                if t - self.debut < DUREE_MIN:
                    erreurs.append("Ralentis le mouvement")
                terminee = Repetition(self.cle, self.debut, t, erreurs)
            self.etat = "repos"
            self.debut = t
            self.mesures = [m]
            return terminee

        if self.etat != "attente":
            self.mesures.append(m)
            if en_effort:
                self.etat = "effort"
        return None
