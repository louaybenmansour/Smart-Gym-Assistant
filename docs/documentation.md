# Documentation technique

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

Huit vidéos réelles, 33 répétitions, listées dans [data/annotations.csv](../data/annotations.csv).
Sources et licences : [data/SOURCES.md](../data/SOURCES.md).

Les seuils étaient fixés avant l'analyse de ces vidéos, sauf `curl_01`, vue pendant le
développement. Ils n'ont pas été modifiés ensuite.

## 5. Évaluation

| Configuration | Exercice reconnu | Répétitions | MAE comptage | Comptage exact |
|---|---|---|---|---|
| full, sans lissage (baseline) | 8/8 | 32/33 | 0,12 | 7/8 |
| full, avec lissage (retenue) | 8/8 | 32/33 | 0,12 | 7/8 |
| lite, avec lissage | 8/8 | 30/33 | 0,38 | 5/8 |

MAE : erreur absolue moyenne, en répétitions par vidéo.

![Angle du genou pendant quatre squats](figures/courbe_squat.png)

### Robustesse

Les huit vidéos sont dégradées artificiellement puis réanalysées (`robustesse.py`).

| Variante | Exercice reconnu | Répétitions | MAE comptage |
|---|---|---|---|
| Originale | 8/8 | 32/33 | 0,12 |
| Miroir | 8/8 | 32/33 | 0,12 |
| Sombre | 8/8 | 30/33 | 0,38 |
| Basse résolution | 8/8 | 33/33 | 0,25 |
| Bruit | 8/8 | 32/33 | 0,38 |

Un total de 33/33 peut cacher des écarts qui se compensent : la MAE est plus fiable.

### Analyse des erreurs

- **Changement de plan (`developpe_w2`)** : une répétition est manquée pendant un gros plan.
- **Extension jugée incomplète (`developpe_w2`)** : la perspective réduit l'angle 2D du coude.
- **Exercice hors liste (`gym1`)** : six élévations frontales de face sont comptées comme des curls.
- **Fin de série (`curl_01`)** : se pencher pour reposer la barre est pris pour un balancement.

## 6. Limites connues

- Les angles 2D dépendent du point de vue : un squat vu de face paraît moins profond.
- L'évaluation repose sur huit vidéos seulement, dont une pour le curl et une pour la pompe.
- Une seule personne est suivie.
- Un exercice hors de la liste peut être confondu avec un exercice proche.
- Les seuils sont les mêmes pour toutes les morphologies.
- Les conseils ne remplacent pas l'avis d'un professionnel.

