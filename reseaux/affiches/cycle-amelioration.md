# Cycle d'amélioration des affiches

Règle de Karl, 31 décembre 2026 : avant d'être diffusée, chaque affiche passe entre les mains
d'ALFRED en poste (le Claude de l'ordinateur de Karl) pour un cycle d'amélioration, que Karl
valide. Rien ne part avant, ni sur les réseaux, ni sur la future page « Affiches » du site.
ALFRED peut avoir besoin de Codex : le cycle attend alors que ses ressources reviennent. Aucune
date n'est fixée.

## Où en sont les affiches

`reseaux/affiches-validees.csv` tient la liste de celles que Karl a validées. Une affiche
absente de ce tableau attend : `photo_du_jour.py` publie la photo du jour ordinaire à sa place.
`python3 reseaux/photo_du_jour.py --calendrier` liste les publications en attente.

| Affiche | Fichier | Photos (Pexels) | Fabrication |
| --- | --- | --- | --- |
| Chut. | `chut.jpg` | 36946795 | `composer.py` |
| Niort (brouillard) | `niort-brume.jpg` | 40970964 | `composer.py` |
| Niort (Travaux d'église) | `niort-fleche.jpg` | 32419525 | `composer.py` |
| Les chiens aboient, la caravane passe | `les-chiens-aboient.jpg` | 12453008 | `composer.py` |
| Niort, l'hiver | `niort-hiver.jpg` | 41023511 et sept autres | `composer.py` |
| Estran | `estran.jpg` | 34762321 | `composer.py` |
| Il fait sa ronde | `il-fait-sa-ronde.jpg` | 10368253 | `composer.py` |
| Chausey | `chausey.jpg` | 34894953 | `composer.py` |
| Nocturnes républicains | `nocturnes.jpg` | 12956180 | `composer.py` |
| 12 août 2026 | `eclipse.jpg` | 38995522 et trois phases | `composer.py` |
| Douze chats | `douze-chats.jpg` | 30957681 et onze autres | `riso.py` |
| Bancs publics | `bancs-publics.jpg` | 23414383 et une autre | `riso.py` |

Les images actuelles sont dans `vitrine/statique/affiches/`. Les numéros de toutes les photos
sont dans les programmes `composer.py` et `riso.py`, qui téléchargent les originaux.

## Ce que fait ALFRED en poste

1. Regarder chaque affiche en grand, puis à la taille d'une vignette de téléphone, et dire
   honnêtement ce qui ne va pas : idée, cadrage, titre, contraste, équilibre, couleurs.
2. Proposer une version améliorée, ou deux si le choix est réel. Garder l'affiche telle quelle
   est une réponse possible, si elle est dite et expliquée.
3. Recommencer au moins une fois sur sa propre version avant de la montrer.
4. Présenter à Karl l'affiche actuelle et la nouvelle côte à côte, avec une phrase sur ce qui
   change et pourquoi. Karl valide affiche par affiche.

## Règles à respecter

- Une seule idée par affiche, peu de photos ; le titre fait partie de l'image.
- Les photos sont celles de Karl : aucun élément inventé, ni ajouté par une image générée. On
  recadre, on règle la lumière et les couleurs, on découpe ses propres photos.
- Titres et textes : ligne éditoriale de `CLAUDE.md` (politique comprise), aucune citation ni
  souvenir inventé, typographie française.
- Polices libres (SIL OFL) seulement ; Bodoni Moda et Archivo sont celles des affiches actuelles.
- Une affiche ne va jamais sur Pexels.

## Ce que l'on rend pour chaque affiche validée

- L'image des réseaux : JPEG, 1440 × 1800 (4:5), sRGB, 950 000 octets au plus, sous le même nom
  de fichier.
- La version A3 à 300 points par pouce, en PDF, gardée par Karl hors du dépôt.
- Les calques séparés (fond, photo, encres, titre), en PNG ou WebP transparents de 1440 × 1800 :
  la page « Affiches » les montre un par un.
- Le programme ou le fichier de travail modifié, pour pouvoir refaire l'affiche.

## Après la validation de Karl

Une session met la nouvelle image dans `vitrine/statique/affiches/`, ajoute la ligne de
l'affiche à `reseaux/affiches-validees.csv`, choisit une nouvelle date dans
`reseaux/affiches.csv` si la sienne est passée (en relisant le texte, souvent lié au jour),
vérifie avec `--calendrier` et `--essai --jour`, puis ouvre une pull request que Karl valide.
