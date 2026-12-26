"""Tests de la logique, sans video : on simule un squelette en mouvement."""
import numpy as np
import pytest

from gym.coach import Coach
from gym.lissage import FiltreOneEuro
from gym.mesures import angle

FPS = 30


def direction(degres):
    """Vecteur unitaire ; 0 = vers le bas, 90 = vers la droite, 180 = vers le haut."""
    a = np.radians(degres)
    return np.array([np.sin(a), np.cos(a)])


def squelette(genou=175, tronc=5, bras=5, coude=170, au_sol=False):
    """Personne vue de profil (angles en degres, segments en pixels)."""
    xy = np.zeros((33, 2))
    hanche = np.array([300.0, 300.0])
    if au_sol:
        dos = 100    # tete vers la droite
        genou_xy = hanche - 90 * direction(dos)
        cheville = hanche - 180 * direction(dos)
    else:
        dos = 180 - tronc
        flexion = (180 - genou) / 2
        genou_xy = hanche + 90 * direction(flexion)
        cheville = genou_xy + 90 * direction(-flexion)
    epaule = hanche + 120 * direction(dos)
    vers_hanche = dos + 180
    coude_xy = epaule + 70 * direction(vers_hanche + bras)
    poignet = coude_xy + 60 * direction(vers_hanche + bras + 180 - coude)
    for i, p in zip((11, 13, 15, 23, 25, 27),
                    (epaule, coude_xy, poignet, hanche, genou_xy, cheville)):
        xy[i] = xy[i + 1] = p
    return xy


class FauxDetecteur:
    """Remplace MediaPipe : renvoie des squelettes prepares a l'avance."""

    def __init__(self, squelettes, bruit=0.0):
        self.squelettes = iter(squelettes)
        self.rng = np.random.default_rng(0)
        self.bruit = bruit

    def detecter(self, image, t):
        xy = next(self.squelettes)
        if xy is None:
            return None, None
        return xy + self.rng.normal(0, self.bruit, xy.shape), np.ones(33)


def cycle(depart, effort, n, duree=2.0):
    """n allers-retours entre deux valeurs, comme une repetition reelle."""
    t = np.arange(int(n * duree * FPS) + FPS // 2) / FPS
    phase = np.where(t < n * duree, (1 - np.cos(2 * np.pi * t / duree)) / 2, 0)
    return depart + (effort - depart) * phase


def jouer(squelettes, bruit=1.0, **options):
    coach = Coach(FauxDetecteur(squelettes, bruit), **options)
    for i in range(len(squelettes)):
        coach.traiter(None, i / FPS)
    return coach


MOUVEMENTS = {
    "squat": lambda n, d=2.0: [squelette(genou=g) for g in cycle(175, 80, n, d)],
    "pompe": lambda n, d=2.0: [squelette(coude=c, bras=60, au_sol=True) for c in cycle(170, 75, n, d)],
    "curl": lambda n, d=2.0: [squelette(coude=c) for c in cycle(170, 40, n, d)],
    "developpe": lambda n, d=2.0: [squelette(coude=c, bras=b) for c, b in
                                   zip(cycle(60, 172, n, d), cycle(60, 170, n, d))],
}


def test_angle():
    assert angle((1, 0), (0, 0), (0, 1)) == pytest.approx(90)
    assert angle((-1, 0), (0, 0), (1, 0)) == pytest.approx(180)


@pytest.mark.parametrize("nom", MOUVEMENTS)
def test_reconnaissance_et_comptage(nom):
    coach = jouer(MOUVEMENTS[nom](5))
    assert [r.exercice for r in coach.repetitions] == [nom] * 5
    assert all(r.correcte for r in coach.repetitions), coach.repetitions


def test_enchainement():
    coach = jouer(MOUVEMENTS["squat"](3) + MOUVEMENTS["curl"](4))
    assert [r.exercice for r in coach.repetitions] == ["squat"] * 3 + ["curl"] * 4


def test_immobile():
    assert jouer([squelette()] * 150, bruit=3).repetitions == []


def test_squat_trop_haut():
    coach = jouer([squelette(genou=g) for g in cycle(175, 112, 3)])
    assert len(coach.repetitions) == 3
    assert all("Descends plus bas" in r.erreurs for r in coach.repetitions)


def test_curl_coude_en_avant():
    coach = jouer([squelette(coude=c, bras=b) for c, b in
                   zip(cycle(170, 40, 3), cycle(5, 43, 3))])
    assert len(coach.repetitions) == 3
    assert all("Garde le coude pres du corps" in r.erreurs for r in coach.repetitions)


def test_trop_rapide():
    coach = jouer(MOUVEMENTS["squat"](4, 0.7))
    assert len(coach.repetitions) == 4
    assert all("Ralentis le mouvement" in r.erreurs for r in coach.repetitions[1:])


def test_perte_courte_puis_longue():
    squats = MOUVEMENTS["squat"](3)
    courte = list(squats)
    courte[40:46] = [None] * 6          # 0,2 s : le comptage continue
    assert len(jouer(courte).repetitions) == 3
    longue = squats[:30] + [None] * 60 + [squelette()] * 30
    assert jouer(longue).repetitions == []  # disparu en bas : pas de repetition


def test_lissage_reduit_le_tremblement():
    rng = np.random.default_rng(1)
    brut = 100 + rng.normal(0, 2, 300)
    filtre = FiltreOneEuro()
    lisse = [filtre.filtrer(x, i / FPS, echelle=120) for i, x in enumerate(brut)]
    assert np.std(lisse[30:]) < 0.6 * np.std(brut)
