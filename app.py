"""Interface Streamlit. Lancement : streamlit run app.py"""
import tempfile
from pathlib import Path

import cv2
import pandas as pd
import streamlit as st

from gym.coach import Coach
from gym.dessin import annoter
from gym.exercices import EXERCICES
from gym.pose import DetecteurPose
from gym.video import lire

st.set_page_config(page_title="Smart Gym Assistant", layout="wide")
st.title("Smart Gym Assistant")

with st.sidebar:
    source = st.radio("Source", ["Video", "Webcam"])
    fichier = None
    if source == "Video":
        fichier = st.file_uploader("Fichier video", type=["mp4", "mov", "avi", "mkv", "webm"])
    choix = st.selectbox("Exercice", [None, *EXERCICES],
                         format_func=lambda c: EXERCICES[c].nom if c else "Reconnaissance automatique")
    variante = st.selectbox("Modele de pose", ["full", "lite"],
                            help="lite est plus rapide, full est plus precis")
    lancer = st.button("Demarrer", type="primary", disabled=source == "Video" and fichier is None)
    # Tout clic relance le script Streamlit, ce qui interrompt la boucle
    st.button("Arreter")

colonne_video, colonne_infos = st.columns([3, 1])
zone_image = colonne_video.empty()
zone_exercice = colonne_infos.empty()
zone_reps = colonne_infos.empty()
zone_correctes = colonne_infos.empty()
zone_conseil = colonne_infos.empty()


def afficher(image, etat):
    zone_image.image(cv2.cvtColor(annoter(image, etat), cv2.COLOR_BGR2RGB))
    nom = EXERCICES[etat["exercice"]].nom if etat["exercice"] else "En attente"
    zone_exercice.metric("Exercice", nom)
    zone_reps.metric("Repetitions", etat["reps"])
    zone_correctes.metric("Correctes", etat["correctes"])
    if etat["erreurs"]:
        zone_conseil.warning("  \n".join(etat["erreurs"]))
    elif etat["reps"]:
        zone_conseil.success("Bonne execution")


if lancer:
    chemin = None
    if source == "Webcam":
        entree = 0
    else:
        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(fichier.name).suffix) as f:
            f.write(fichier.getbuffer())
        entree = chemin = f.name

    detecteur = DetecteurPose(variante)
    coach = Coach(detecteur, choix)
    # Garde en session : le bilan survit a l'arret de la boucle
    st.session_state["coach"] = coach
    try:
        for i, (image, t) in enumerate(lire(entree)):
            etat = coach.traiter(image, t)
            # Pour un fichier, une image sur deux suffit a l'affichage
            if source == "Webcam" or i % 2 == 0 or etat["nouvelle"]:
                afficher(image, etat)
    except IOError as erreur:
        st.error(str(erreur))
    finally:
        detecteur.fermer()
        if chemin:
            Path(chemin).unlink(missing_ok=True)

if "coach" in st.session_state:
    coach = st.session_state["coach"]
    st.subheader("Bilan de la seance")
    if coach.repetitions:
        st.dataframe(pd.DataFrame(coach.bilan()), hide_index=True)
        details = pd.DataFrame([{
            "Exercice": EXERCICES[r.exercice].nom, "Debut (s)": round(r.debut, 1),
            "Duree (s)": round(r.fin - r.debut, 1),
            "Remarques": ", ".join(r.erreurs) or "Correcte",
        } for r in coach.repetitions])
        with st.expander("Detail des repetitions"):
            st.dataframe(details, hide_index=True)
        st.download_button("Telecharger (CSV)", details.to_csv(index=False), "seance.csv")
    else:
        st.info("Aucune repetition detectee. Verifiez que le corps entier est visible.")
elif not lancer:
    st.info("Choisissez une source puis cliquez sur Demarrer.")
