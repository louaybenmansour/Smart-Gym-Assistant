# Documentation technique

Les passages _À COMPLÉTER_ dépendent de nos vidéos et de nos mesures.

## 1. Problématique

Une personne qui s'entraîne seule n'a pas de retour sur ses mouvements et perd facilement le
compte de ses répétitions. L'application doit fournir ce retour avec une simple caméra.

## 2. Choix du modèle de pose

| Solution | Points | Remarque |
|---|---|---|
| MediaPipe Pose (BlazePose) | 33 | fonctionne sur CPU, suivi vidéo intégré, licence Apache 2.0 |
| MoveNet | 17 | rapide, une seule personne pour Lightning et Thunder |
| YOLO-Pose (Ultralytics) | 17 | plusieurs personnes, plus à l'aise avec un GPU, licence AGPL-3.0 |
| OpenPose | 25 | lourd, installation complexe, usage non commercial |

Nous retenons MediaPipe : une seule personne à suivre, exécution sur CPU et suivi intégré.
Aucun fine-tuning : le modèle détecte déjà les articulations nécessaires.

## 3. Architecture

    image -> MediaPipe -> filtre One Euro -> angles -> compteurs -> affichage et bilan

**Suivi temporel.** MediaPipe est utilisé en mode vidéo : la position précédente guide la
recherche dans l'image suivante. Le filtre One Euro réduit ensuite le tremblement des points
sans trop retarder les mouvements rapides. Après une perte de plus d'une seconde, le suivi est
réinitialisé.

**Mesures.** Les angles sont calculés en 2D, en pixels, sur le côté du corps le mieux visible.

**Comptage.** Une répétition est un cycle repos, effort, repos. Les deux seuils sont éloignés
(hystérésis) : une oscillation autour d'un seul seuil n'ajoute pas de répétition.

**Reconnaissance.** Un compteur tourne par exercice, avec une posture obligatoire :

- pompe : tronc proche de l'horizontale ;
- curl : bras le long du corps ;
- développé : mains à hauteur d'épaule ou au-dessus ;
- squat : tronc redressé et flexion du genou.

Nous avons préféré des règles à un classifieur entraîné : elles ne demandent pas de données
d'entraînement et chaque décision s'explique. En contrepartie, les seuils sont fixés à la main.

**Correction.** Les seuils de comptage sont plus larges que ceux de la technique : un squat trop
haut est compté, mais signalé comme incorrect.

## 4. Données

_À COMPLÉTER : nombre de vidéos, personnes, lieux, angles de vue, éclairage, accord des
personnes filmées._

Les vidéos sont séparées en deux groupes : réglage des seuils et test. Les seuils ne sont plus
modifiés après le passage sur le groupe de test.

## 5. Évaluation

Mesures : taux de reconnaissance, erreur absolue moyenne (MAE) du comptage, comptage exact et à
une répétition près, MAE des répétitions correctes, images par seconde.

| Configuration | Reconnaissance | MAE comptage | Exact | À ±1 | Images/s |
|---|---|---|---|---|---|
| full, sans lissage (baseline) | _À COMPLÉTER_ | | | | |
| full, avec lissage | _À COMPLÉTER_ | | | | |
| lite, avec lissage | _À COMPLÉTER_ | | | | |

_À COMPLÉTER : analyse des erreurs, vidéo par vidéo._

## 6. Limites connues

- Les angles 2D dépendent du point de vue : un squat vu de face paraît moins profond.
- Une seule personne est suivie.
- Un exercice hors de la liste peut être confondu avec un exercice proche.
- Les seuils sont les mêmes pour toutes les morphologies.
- Les conseils ne remplacent pas l'avis d'un professionnel.

## 7. Contributions

_À COMPLÉTER : travail de chaque membre, outils et sources utilisés._
