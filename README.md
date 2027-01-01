# Smart Gym Assistant

Projet semestriel n°4, sujet 5 (Landmark Tracking), application 2.2.

Réalisé par **Louay Ben Mansour**, 5ᵉ année Génie Informatique (DS), 2026/2027.


Coach sportif virtuel : à partir d'une vidéo ou de la webcam, l'application reconnaît
l'exercice, compte les répétitions et signale les erreurs d'exécution.

**[Voir la vidéo de démonstration](https://drive.google.com/file/d/1osLhODHdwDzfCHFRBS0ZTQ6RlgJiVaI8/view?usp=sharing)**

| Exercice | Mesure suivie | Erreurs signalées |
|---|---|---|
| Squat | angle du genou | profondeur, buste penché, genoux rentrants (vue de face) |
| Pompe | angle du coude | profondeur, corps non aligné |
| Curl biceps | angle du coude | flexion incomplète, coude qui avance, balancement |
| Développé épaules | angle du coude | extension incomplète, dos cambré |

Une répétition dont la phase active dure moins de 0,6 s est aussi signalée comme trop rapide.

## Installation (Python 3.12)

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Le modèle de pose est téléchargé automatiquement au premier lancement.

## Utilisation

```
streamlit run app.py                                             # interface
python analyser.py ma_video.mp4 --sortie results/annotee.mp4     # sans interface
python evaluer.py                                                # évaluation
python robustesse.py                                             # test de robustesse
python -m pytest                                                 # tests
```

## Résultats

Sur 8 vidéos réelles : exercice reconnu 8/8, 32 répétitions comptées sur 33. Détails et limites
dans la [documentation technique](docs/documentation.md).

![Interface pendant l'analyse d'un squat](docs/figures/interface.png)

_Vidéo analysée : Your Move, Wikimedia Commons, CC BY-SA 4.0._

## Conseils pour filmer

- Corps entier visible, une seule personne, caméra fixe.
- De profil ou de trois quarts. Les pompes doivent être filmées de profil.

## Organisation du code

- `app.py` : interface Streamlit
- `analyser.py`, `evaluer.py` : analyse d'une vidéo, évaluation sur les vidéos annotées
- `gym/pose.py` : points du corps (MediaPipe)
- `gym/lissage.py` : filtre One Euro
- `gym/mesures.py` : angles et choix du côté visible
- `gym/exercices.py` : seuils, postures et règles de correction
- `gym/compteur.py` : machine à états du comptage
- `gym/coach.py` : assemblage de la chaîne
- `docs/documentation.md` : documentation technique
- `data/SOURCES.md` : origine et licence des vidéos

## Reproduire l'évaluation

1. Placer les vidéos dans `data/videos/`.
2. Ajouter une ligne par vidéo dans `data/annotations.csv`, par exemple
   `squat_01.mp4,squat,10,8,profil salle claire`.
   Exercices possibles : `squat`, `pompe`, `curl`, `developpe`.
3. Lancer `python evaluer.py`, puis avec `--sans-lissage` et `--modele lite` pour comparer.

Les résultats sont enregistrés dans `results/`.
