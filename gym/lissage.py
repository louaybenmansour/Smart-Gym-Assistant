"""Filtre One Euro (Casiez et al., CHI 2012).

Il lisse beaucoup quand le corps bouge peu (supprime le tremblement) et peu
quand il bouge vite (evite le retard).
"""
import numpy as np


class FiltreOneEuro:
    def __init__(self, coupure_min=1.5, beta=3.0, coupure_vitesse=1.0):
        self.coupure_min = coupure_min
        self.beta = beta
        self.coupure_vitesse = coupure_vitesse
        self.reset()

    def reset(self):
        self.x = None
        self.vitesse = 0.0
        self.t = None

    @staticmethod
    def _alpha(coupure, dt):
        tau = 1 / (2 * np.pi * coupure)
        return 1 / (1 + tau / dt)

    def filtrer(self, x, t, echelle=1.0):
        """echelle : taille du corps en pixels, pour que le reglage ne depende
        ni de la resolution ni de la distance a la camera."""
        if self.x is None or t <= self.t:
            self.x, self.t = x, t
            return x
        dt = t - self.t
        vitesse = (x - self.x) / dt / echelle
        a = self._alpha(self.coupure_vitesse, dt)
        self.vitesse = a * vitesse + (1 - a) * self.vitesse
        coupure = self.coupure_min + self.beta * np.abs(self.vitesse)
        a = self._alpha(coupure, dt)
        self.x = a * x + (1 - a) * self.x
        self.t = t
        return self.x
