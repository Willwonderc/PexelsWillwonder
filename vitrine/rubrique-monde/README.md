# Rubrique « Mes photos utilisées dans le monde » (version 4A)

Bouton de la page française des galeries (`/galeries/`), entre la bande « Utilisées dans des
projets » et les « Thèmes ». Au clic, un globe de nuit relie chaque photo à ses parutions,
puis chaque photo a son affiche. Paquet d'intégration reçu de Karl le 28 novembre 2026 :
mode d'emploi détaillé dans `LISEZ-MOI-INTEGRATION.md`, points à vérifier dans
`A-VERIFIER.md`.

## Ce qui est en place dans le site

- `fragment-galeries.html` : le bouton. `build.py` (fonction `rubrique_monde`) l'insère sur
  la page française des galeries seulement : la rubrique est écrite en français.
- `../statique/style.css` : les styles du bouton, à la fin du fichier.
- `../statique/rubrique-monde/` : l'amorce (chargée avec la page) ; les styles, les données
  et le script (three.js et Motion inclus), chargés au premier clic seulement.
- `../statique/newsreader.woff2` : la police Newsreader (SIL Open Font License), servie par
  le site ; aucun appel à Google Fonts.

La tâche de nuit ne lance ni Node ni npm : elle publie les fichiers déjà construits.

## Mettre à jour les données

Après une modification de `donnees/rubrique-monde.json` (une parution, une photo) :

    cd vitrine/rubrique-monde/sources
    npm ci
    node construire.mjs --base /statique/rubrique-monde/
    cp dist/rubrique-monde*.js dist/rubrique-monde.css ../../statique/rubrique-monde/
    cp dist/fragment-galeries.html ..

`dist/` et `node_modules/` ne vont pas dans le dépôt. Ensuite, le contrôle :
`python3 controle/scenario.py http://127.0.0.1:8000/galeries/` contre le site construit
(`python3 vitrine/build.py --max-appels 0`, puis `python3 -m http.server 8000` dans `_site`).

## Écart corrigé à l'intégration

La démonstration du paquet cachait tout élément `[hidden]` ; le site, non. Le dialogue
fermé restait donc posé sur la page et captait les clics. `sources/styles/rubrique.css` cache
désormais lui-même `#voile`, `#monde` et leurs éléments `[hidden]`. La police Newsreader y
est aussi déclarée, servie par le site.

## Retouches demandées par Karl (28 novembre 2026)

- Téléphone : le globe ne montre que le lieu de prise de vue et les pays ; flèches entre les photos en tête de fiche.
- Sur chaque fiche, le globe s'approche du lieu de prise de vue.
- Corps de texte en Newsreader, à empattement.
- Bouton « Son » retiré : le son synthétisé reste coupé.
- Téléphone, index : le globe ne se fait plus glisser ; une démonstration continue va d’un lieu à l’autre (3,6 s chacun), s’en approche, n’allume que ses arcs et ne nomme que lui.

- Fiche (29 novembre) : le globe fait le voyage de la photo en boucle : lieu de prise de vue, recul pour voir le trajet, puis lieu de parution vu d'aussi près, pour chaque parution. Sur ordinateur, un glisser l'arrête.
- Tête de fiche redessinée : bouton « Toutes les photos » plein, flèches rondes aux couleurs de la photo, compteur « 01 / 14 » et fil des 14 photos.

## Paquet d'inspiration « Retour à la galerie » (29 novembre 2026)

Idées reprises du paquet envoyé par Karl :

- Trois grands chiffres (photos, reprises, médias) à la place de la légende des symboles ; chapô raccourci pour ne pas répéter les nombres.
- Flèche « L'arc » sur les liens des parutions.
- Bouton « Retour à l'ensemble des photos » à la place de « Fermer » (il ferme la rubrique et revient à la page Galeries). Deux dessins : « planche » (par défaut) et « manchette », au choix par `data-retour="manchette"` sur `#entree` dans `fragment-galeries.html`. Sur les fiches du téléphone, le dessin « planche » se réduit à « Galeries », la fiche ayant déjà « Toutes les photos ».
- `../statique/style.css` : la règle qui donne la police du site aux boutons de la rubrique est passée en `:where(#monde)`, pour ne plus écraser leurs propres styles.

## Mise à jour du 5 décembre 2026

Source : le paquet remis par Karl le 5 décembre 2026 (registre confirmé de la session S36 : `export-site-par-photo.json`, `usages-confirmes.json`, un dossier de preuves par parution) et son classeur de suivi S36. Le paquet et ses preuves restent chez Karl ; le dépôt n'en garde que l'extrait publiable.

- **35 photos** (21 nouvelles), **73 parutions** (50 nouvelles), **60 médias**, **15 pays** ; 27 parutions « en ligne, lieu non établi » (25 médias).
- Les 23 parutions du 28 novembre ne sont pas touchées.
- Date d'une notice : celle que la page affiche, quand le registre la donne (41 notices) ; rien sinon (32).
- Les images restent servies par Pexels, comme sur tout le site ; les images du paquet n'ont servi qu'au contrôle.
- Script (`sources/src/rubrique-monde.js`) :
  - la table « lieu → pays » et la place de l'étiquette de chaque pays se lisent dans les données (clés `villes` et `positions_pays`), les valeurs d'origine restant en repli ;
  - sur l'index, le nom d'un pays ne s'affiche que s'il tient à côté de son point ; au survol d'une photo de la liste, seuls ses pays sont nommés ;
  - un média en ligne n'a qu'un point, que ses parutions partagent. Ces points ne forment plus un cercle autour de la France (« effet auréole », écarté par Karl le 5 décembre) : ils sont semés irrégulièrement sur l'Atlantique, au large de la France, entre 12° et 31° d'elle, jamais à moins de 2,2° d'une terre ; la place de chaque média est tirée de son nom, donc la même à chaque visite, et le cercle pointillé est retiré ; un média repris plusieurs fois au même endroit (TBM06, huit articles) n'a qu'une étiquette, qui dit le nombre de ses parutions.
- Contrôle : `controle/scenario.py`, 87 contrôles réussis sur 87 contre le site construit. Deux retouches du scénario, imposées par un globe plus chargé dans un navigateur sans carte graphique : un navigateur neuf par contexte, et le clic « Passer l'ouverture » envoyé directement à la page.
- Liens : 68 des 73 adresses répondent à une demande automatique ; Idealista/news (2), NR Magazine et Warszawa z bliska (2) la refusent (code 403) et s'ouvrent dans un navigateur, d'après les preuves du registre.

Refaire une mise à jour complète (pour les lots du classeur S55, voir plus bas) : partir du registre le plus récent de Karl ; compléter les tables de `sources/outils/mise-a-jour-2026-12-05.py` (pour chaque parution nouvelle : type de média, lieu ou « en ligne », langue, libellé du lien ; pour chaque photo nouvelle : titre court et lieu de prise, palette par `palette.py`) ; le lancer ; construire comme plus haut ; lancer le scénario ; montrer l'aperçu à Karl avant toute mise en ligne.

## Mise à jour par lots, depuis le 10 décembre 2026

Source : le classeur de suivi S55 de Karl (7 décembre 2026, feuille « Usages »), qui compte 125 usages confirmés. Les 52 parutions absentes de la rubrique (USE-075 à USE-126, sessions S37 à S55) entrent en 10 lots, à la demande de Karl, un lot à la fois, dans l'ordre du registre : lots 1 et 2 de 6 parutions, lots 3 à 10 de 5. Le découpage est dans `sources/outils/mise-a-jour-par-lots.py`.

- Lot 1 (10 décembre 2026) : USE-075 à USE-080 ; FlightConnect et Flight Deal Spot (comparateurs de vols, photo de Poitiers), Artia13 (site d'information, quatre articles, photos d'Évron et de Bordeaux). La rubrique passe à 36 photos, 79 parutions et 63 médias. Contrôle : 87 sur 87.
- Lot 2 (11 décembre 2026) : USE-081 à USE-086 ; Artia13 (cinq articles, photos du phare du Loup, des halles de Niort et d'Évron), Zaplo Studio (page d'Angers). Deux photos nouvelles : le phare du Loup (Chausey) et l'église Notre-Dame-des-Victoires d'Angers. La rubrique passe à 38 photos, 85 parutions, 63 médias.
- Lot 3 (12 décembre 2026) : USE-087 à USE-091 ; Zaplo Studio (pages de Cognac, des Deux-Sèvres et de la Mayenne), OpenNieuws (deux articles avec la photo du train en gare de Poitiers). Deux photos nouvelles : les flèches de Saint-André de Niort et la tour-horloge de Mayenne. La rubrique passe à 40 photos et 90 parutions.
- Lot 4 (16 décembre 2026) : USE-092 à USE-096 ; Échos Tricolores (manifestation à Poitiers), Solar Post Cap Lights (guide sur les lampes solaires), Yeppa (forêt de Villandry), Ozan Gökuç (site d'un médecin turc, nom affiché avec l'accord de Karl du 16 décembre), Monuvista (château de Villandry). Deux photos nouvelles : la barque de Villandry et la Melpomène d'Enrique Barros, à Bilbao. La rubrique passe à 42 photos, 95 parutions, 65 médias et 16 pays (la Turquie).
- Lots 5 à 10 (19 décembre 2026, préparés d'un coup à la demande de Karl) : USE-097 à USE-126 ; Sud Radio (deux bulletins météo), London Star, Biograpex, Solar Post Cap Lights, Achat-gros.com, Lorrain Expo, TBM06, Sariano Coiffure, Le Carnet Immo, L'Écho de l'Hermine, NexaCurrent, Yard Utopia, Atlas of Seasons, fotoMap, Yeppa, Visitalugares, Mapcarta, Maison Motorisée, Últimas Noticias de Hoy, Via Nostalgia (quatre fiches de Bilbao et de Gijón), Ton Soutien Psy (quatre pages). Neuf photos nouvelles. Les 52 parutions du classeur S55 sont toutes dans la rubrique : 51 photos, 125 parutions, 81 médias, 16 pays.
- Le classeur ne donne pas de date de parution : les notices de ces lots n'en ont pas.

Ajouter le lot suivant : compléter dans `sources/outils/mise-a-jour-par-lots.py` les tables `NOUVELLES` (chaque parution du lot) et `PHOTOS` (chaque photo nouvelle, palette par `palette.py`), puis, depuis la racine du dépôt :

    python3 -I vitrine/rubrique-monde/sources/outils/mise-a-jour-par-lots.py <classeur S55 .xlsx> <palettes.json> <numéro du lot>

construire comme plus haut, lancer le scénario, puis montrer l'aperçu à Karl.

## Mise à jour du 23 décembre 2026 (sessions S56 à S61, et lieux précisés)

Source : le registre de Karl, transmis par ALFRED le 22 décembre au format de la rubrique
(artefact privé « Rubrique Monde : 41 parutions à ajouter ») : USE-128 à USE-168. USE-040 et USE-127
n'existent pas. Programme : `sources/outils/mise-a-jour-2026-12-22.py`, qui croise ces données
avec celles du dépôt et n'écrit rien en cas d'écart.

- **63 photos** (12 nouvelles), **163 parutions** (38 nouvelles), **105 médias**. Karl a écarté les
  trois de LineCoaching (USE-144 à USE-146) : un portrait à côté de témoignages de perte de poids
  qui ne sont pas ceux de la personne photographiée. Ne pas les remettre.
- Titres : 14 libellés du registre remplacés par le titre de la page (table `TITRES`).
- **Lieu raconté** : gardé pour Florence seulement (USE-159). Les autres répétaient la ville de la
  photo ou celle d'une fiche d'annuaire, et leurs étiquettes débordaient du globe. Règle pour la
  suite : un lieu raconté doit ajouter un lieu au voyage de la photo.
- La ligne « Reprise … fois » de la page de chaque photo, les pages proposées à Google et les
  nombres de karlforterre.fr (`apercu.json`) suivent ce registre sans autre changement.

**Lieux des parutions** (demande de Karl, 23 décembre), `sources/outils/lieux-2026-12-23.py` :
- d'abord ce que le site dit de lui-même (mentions légales, contact, « À propos ») : la ville
  seulement, jamais une adresse ni le nom d'un particulier ;
- sinon la langue, le domaine ou le sujet du site : le lieu porte `"suppose": true`. **Rien ne le dit
  au visiteur** (choix de Karl, 23 décembre 2026) : c'est un repère caché, dans les données et dans
  le code de la page (`data-lieu="suppose"`), pour compléter un jour ;
- 99 parutions placées ou précisées, dont 46 lieux supposés ; 21 pays sur le globe, dont 18
  certains (le « dans 18 pays » de karlforterre.fr ne compte que ceux-là) ; 15 parutions restent en
  ligne, faute d'indice (Mapcarta, Via Nostalgia et cinq autres médias).

Pour une parution nouvelle : ajouter son média à `ETABLIS` ou à `DEDUITS`, avec la preuve, et
relancer ce programme après l'ajout. Pour compléter un lieu supposé : trouver la preuve, passer le média
de `DEDUITS` à `ETABLIS`, relancer. La liste de ce qui reste supposé :

    grep "(déduit" vitrine/rubrique-monde/donnees/travail-par-parution.csv

## Parutions ajoutées une par une, depuis le 27 décembre 2026

Quand Karl envoie le lien d'un usage : lire la page (crédit, photo, date, sujet), chercher le lieu du
média (mentions légales, contact, « À propos »), écrire un `ajout.json` au format décrit en tête de
`sources/outils/ajouter-parution.py`, puis, depuis la racine du dépôt :

    python3 -I vitrine/rubrique-monde/sources/outils/ajouter-parution.py ajout.json

Ajouter le média à `ETABLIS` ou à `DEDUITS` (`lieux-2026-12-23.py`), construire comme plus haut,
lancer le scénario et montrer l'aperçu à Karl. Le programme donne le numéro USE suivant : le dire à
Karl, dont le registre tient aussi ces numéros.

- USE-169 (27 décembre 2026) : HTT News, site d'information en anglais ; le banc enneigé de Niort
  (41205971, photo nouvelle) illustre une neige de Noël dans les Snowy Mountains, en Australie (lieu
  raconté). La rubrique passe à 64 photos, 164 parutions et 106 médias.
