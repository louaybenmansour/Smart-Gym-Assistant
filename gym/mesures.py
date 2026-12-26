"""Transforme les points du corps en mesures utiles (angles en degres)."""
import numpy as np

from gym.pose import CHEVILLE, COUDE, EPAULE, GENOU, HANCHE, POIGNET

VISIBILITE_MIN = 0.5


def angle(a, b, c):
    """Angle au point b, entre les segments [ba] et [bc], de 0 a 180."""
    u, v = np.asarray(a) - b, np.asarray(c) - b
    norme = np.linalg.norm(u) * np.linalg.norm(v)
    if norme == 0:
        return 180.0
    return float(np.degrees(np.arccos(np.clip(np.dot(u, v) / norme, -1, 1))))


def choisir_cote(visibilite, cote_actuel=None):
    """Choisit le cote du corps le mieux vu.

    On garde le cote actuel sauf si l'autre est nettement meilleur, sinon la
    mesure saute d'un bras a l'autre pendant le mouvement.
    """
    score = {}
    for cote in ("gauche", "droite"):
        indices = [p[cote] for p in (EPAULE, COUDE, POIGNET, HANCHE, GENOU, CHEVILLE)]
        score[cote] = visibilite[indices].mean()
    meilleur = max(score, key=score.get)
    if cote_actuel and score[meilleur] - score[cote_actuel] < 0.15:
        return cote_actuel
    return meilleur


def calculer(xy, visibilite, cote):
    """Calcule les mesures ; une mesure vaut None si ses points sont mal vus."""
    ep, co, po = EPAULE[cote], COUDE[cote], POIGNET[cote]
    ha, ge, ch = HANCHE[cote], GENOU[cote], CHEVILLE[cote]

    def visible(*indices):
        return min(visibilite[i] for i in indices) >= VISIBILITE_MIN

    m = dict.fromkeys(("coude", "genou", "bras_tronc", "tronc", "alignement",
                       "poignet_haut", "ecart_genoux"))
    if visible(ep, co, po):
        m["coude"] = angle(xy[ep], xy[co], xy[po])
    if visible(ha, ge, ch):
        m["genou"] = angle(xy[ha], xy[ge], xy[ch])
    if visible(ha, ep, co):
        m["bras_tronc"] = angle(xy[ha], xy[ep], xy[co])
    if visible(ep, ha):
        # Inclinaison du tronc : 0 = debout, 90 = allonge
        dx, dy = xy[ep] - xy[ha]
        m["tronc"] = float(np.degrees(np.arctan2(abs(dx), -dy)))
        longueur = np.hypot(dx, dy)
        if visible(po) and longueur > 0:
            # Hauteur du poignet au-dessus de l'epaule, en longueurs de tronc
            m["poignet_haut"] = float((xy[ep][1] - xy[po][1]) / longueur)
        if visible(ge):
            m["alignement"] = angle(xy[ep], xy[ha], xy[ge])

    # Ecart des genoux / ecart des chevilles : n'a de sens que vu de face
    eg, ed = EPAULE["gauche"], EPAULE["droite"]
    gg, gd = GENOU["gauche"], GENOU["droite"]
    cg, cd = CHEVILLE["gauche"], CHEVILLE["droite"]
    if visible(eg, ed, gg, gd, cg, cd, ha):
        epaules = abs(xy[eg][0] - xy[ed][0])
        tronc = np.linalg.norm(xy[ep] - xy[ha])
        chevilles = abs(xy[cg][0] - xy[cd][0])
        if epaules > 0.5 * tronc and chevilles > 0.3 * epaules:
            m["ecart_genoux"] = float(abs(xy[gg][0] - xy[gd][0]) / chevilles)
    return m
