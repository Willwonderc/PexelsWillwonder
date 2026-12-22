# À vérifier avant la mise en ligne

Marquage : [C] constaté ; [S] supposé.

## Ce qui reste supposé dans les données

1. **Le lieu de certains médias** [S]. Le registre n'a pas de champ « pays ». Le lieu vient de son texte (« média espagnol », « au Texas », « à La Rochelle »), de la langue ou du domaine. Le pays seul est donné quand la ville n'est pas établie. Le détail est dans `donnees/travail-par-parution.csv`, colonne « suppose ».
   - **Torre Eiffel est placé au Brésil sur son seul domaine `.com.br`.**
   - Idealista/news est compté en France (édition `idealista.fr` d'un groupe espagnol).
   - Les médias français sans ville sont posés au centre de la France.
   - Six parutions n'ont aucun lieu établi et sont dites « en ligne, lieu non établi » : DailyAstroAI, Plutonic Planes, iMean AI, Vesper, Off We Gooo, Nipuni Dissanayake.
2. **Le lieu de prise de vue** [C pour 9 photos ; S pour 5]. Il vient du titre de la photo ou de sa galerie « Lieux » du site. Cinq photos n'ont pas de lieu : la lune, la voie lactée, les fleurs des champs et les deux portraits. Elles partent du centre de la France, avec la mention « lieu non indiqué ».
3. **Les cinq titres courts inventés** [S] : « La lune » (13102252), « La voie lactée » (27116682), « Fleurs des champs » (35086239), « Au café » (38536476), « Un portrait » (38536479). Ils font « La lune, une photographie qui voyage ». Les neuf autres reprennent le lieu de prise. À relire par Karl, champ `titre`.
4. **Le nom de la photo 23414381** [C, écart à trancher par Karl]. Le site la nomme « église Saint-André » ; Pexels la titre « Eglise Notre-Dame de Niort ». La rubrique suit le site.
5. **Les palettes** sont calculées : les teintes viennent de chaque photo, rendues plus franches. Les photos en noir et blanc ou de nuit ont une gamme de gris : c'est voulu. Elles sont à juger à l'œil par Karl.
6. **Les notices** reprennent le texte du registre. Trois viennent du brief (USE-021, USE-022, USE-023), ainsi que les noms affichés d'Edvenn et de Nipuni Dissanayake. À relire par Karl.
7. **La licence** : le registre ne conclut pas sur le canal d'obtention des photos par les médias (« base de licence non déterminée »). La rubrique dit où les photos ont paru ; elle ne qualifie pas ces usages.

## Ce qui n'a pas été essayé

- **Safari (macOS) et un iPhone réel** : jamais essayés. Le contrôle s'est fait dans Chromium sans tête, sur ordinateur (1 280 × 800), téléphone simulé (390 × 844, tactile) et mouvement réduit.
- Un téléphone modeste : performance du globe WebGL non mesurée.
- Un lecteur d'écran (VoiceOver).
- Les liens vers les articles des médias : non suivis, seules leurs adresses sont comparées au registre.
- Le son facultatif (coupé par défaut) : non écouté.
- L'intégration réelle dans le code du site : le gabarit, `style.css` et `site.js` n'ont pas été ouverts. La page hôte de la démonstration est simulée d'après la page en ligne.
- La police Archivo du site : la couverture de l'axe de largeur n'est pas vérifiée. Newsreader est à ajouter au site.

## Mise à jour du 5 décembre 2026 (73 parutions, 35 photos)

Marquage : [C] constaté dans le registre ; [S] supposé par la session.

1. **Le lieu des médias nouveaux.** Le registre n'a toujours pas de champ « pays » : le lieu vient de sa présentation du média.
   - [C] Dit par le registre : Belgique (OpenNieuws), Alpes-Maritimes (TBM06), Málaga (El Diario de Málaga), Lansingerland (Pays-Bas), Pologne (Wiadomości PRO) et Varsovie (Warszawa z bliska), Italie (ViVi Green Art, EXOTICA), Indonésie (MocoDigital) et Nganjuk (PT. GKU), Chypre (Mavronero), Surrey (VantagePoint Magazine), Portugal (Técnico Esquentador), Canada (See Sight Tours), Allemagne (Finanz-Echo), Angoulême (les deux annonces Airbnb), France (MyBlox, « site français »).
   - [S] France pour Échos Tricolores (site francophone sur les régions, domaine .fr) et Ton Soutien Psy (annuaire des villes françaises). Le Canada est posé sur sa capitale, faute de ville.
   - **Non placés, par prudence** : SkyLand (seul indice, le domaine .si), Biograpex (domaine .fr), NR Magazine (article en français sur Météo-France). Ils sont dits « en ligne, lieu non établi », comme 24 autres parutions dont le registre ne dit pas le pays.
2. **Le type de média** (« Guide touristique », « Média local », « Site marchand »…) [S] : écrit par la session pour les 50 parutions nouvelles, d'après la présentation du registre. À relire par Karl, champ `support`.
3. **Trois titres courts inventés** [S] : « Le border collie » (39296054), « Le sapin de Noël » (35039650), « Le moineau » (34793920). Les 18 autres photos nouvelles reprennent leur lieu de prise.
4. **Le lieu de prise des photos nouvelles** vient du titre que le site donne à la photo, jamais du sujet d'un article. Exceptions : 38279684 (texte de la photo sur le site : « la Sèvre niortaise, à Niort »), 39296054 (« photographié dans les Pyrénées » : point approximatif), 35039650 et 34793920 (lieu non indiqué).
5. **Neuf notices retouchées** par rapport au registre :
   - USE-029 et USE-030 (Airbnb) : les prénoms des hôtes sont retirés, le dépôt étant public ;
   - USE-027, USE-036, USE-043, USE-044, USE-045 : les remarques sur le média sont retirées (légende erronée, article assisté par IA, liens d'affiliation, nom de l'éditeur) ;
   - USE-028 : la notice dit que la photo du train a été prise à Poitiers et illustre un article sur un accident à Eindhoven ;
   - USE-053 : « celle de Karl » devient « celle-ci ».
   Les autres notices reprennent la présentation et le contexte du registre, mot pour mot. Les notes de vérification, les mentions de crédit et de licence ne sont pas publiées.
6. **Aucun lieu « raconté »** n'est ajouté pour les parutions nouvelles (les trois d'origine restent).
7. **La lettrine d'« Irun »** est un I sans empattement : dans l'éclat, elle se lit comme une barre blanche. À juger à l'œil par Karl.
8. **Non essayé** : Safari et un iPhone réel ; la tenue du globe à 73 arcs sur un téléphone modeste (il est nettement plus lent à dessiner dans un navigateur sans carte graphique).

## Mise à jour par lots, depuis le 10 décembre 2026

Marquage : [C] constaté dans le registre ; [S] supposé par la session.

Lot 1 (USE-075 à USE-080) :

1. **Lieu des médias** [S] : FlightConnect et Flight Deal Spot (sites anglophones) et Artia13 (site francophone, domaine .city) sont dits « en ligne, lieu non établi », faute d'indication de pays dans le registre.
2. **Type de média** [S] : « Comparateur de vols » (FlightConnect, Flight Deal Spot), « Site d'information » (Artia13), d'après la présentation du registre.
3. **Titre retouché** : USE-078, le nom de la personne disparue est retiré du titre de l'article (« Trente ans après une disparition, l'enquête relancée à Laval en Mayenne »), le dépôt étant public.
4. **Notice retouchée** : USE-080, « le monument aux Girondins » devient « une fontaine du monument dit « aux Girondins » », selon la ligne éditoriale du site.
5. **Photo nouvelle** : 39386271, titre court « Bordeaux », lieu de prise tiré du titre de la photo.
6. **Dates** [C] : le classeur S55 n'a pas de date de parution ; les six notices n'en ont pas.

Lot 2 (USE-081 à USE-086) :

1. **Lieu des médias** : Artia13 reste « en ligne, lieu non établi » [S] ; Zaplo Studio est posé en France, comme sa parution de novembre (USE-015), le registre le présentant comme un « collectif français » [C].
2. **Notice retouchée** : USE-086, le registre dit que la page d'Angers est illustrée par « la cathédrale Saint-Maurice » (d'après le texte anglais de Pexels) ; la photo 32053231 montre, selon son titre sur le site, l'église Notre-Dame-des-Victoires d'Angers. La notice le dit ainsi.
3. **Photos nouvelles** : 34894953, titre court « Chausey » (phare du Loup, confirmé par Karl le 28 septembre 2026) ; 32053231, titre court « Angers », lieu tiré du titre de la photo.
4. **Sujets des articles** : deux articles d'Artia13 utilisent le phare du Loup pour illustrer l'actualité lointaine (le détroit d'Ormuz, un naufrage au large du Sénégal) ; les notices reprennent le contexte du registre, sans commentaire.

Lot 3 (USE-087 à USE-091) :

1. **Lieu des médias** : Zaplo Studio en France et OpenNieuws en Belgique, comme leurs parutions précédentes (USE-015, USE-028) [C].
2. **Notices retouchées** : USE-088, la remarque du registre sur le site (qui appelle l'église Saint-André « cathédrale ») est retirée, comme pour les notices du 5 décembre ; USE-090 et USE-091, « un train photographié par Karl » devient « la photo d'un train en gare de Poitiers » (lieu confirmé par Karl le 28 septembre 2026).
3. **Photos nouvelles** : 33035661, titre court « Niort », lieu tiré du titre de la photo ; 35168742, titre court « Mayenne », le titre de la photo ne nommant que le département : point posé au centre de la Mayenne [S].

Lot 4 (USE-092 à USE-096) :

1. **Lieu des médias** : Échos Tricolores en France, comme sa parution précédente (USE-027) [C] ; Solar Post Cap Lights, Yeppa et Monuvista « en ligne, lieu non établi » [S] ; Ozan Gökuç posé à Istanbul, le registre le présentant comme un « site professionnel turc » et le titre de la page nommant Nişantaşı, quartier d'Istanbul [S]. La Turquie est un pays nouveau sur le globe.
2. **Nom affiché** : Ozan Gökuç est le site professionnel d'un médecin, à son nom ; Karl a validé le 16 décembre 2026 qu'il paraisse sous ce nom.
3. **Notices retouchées** : USE-092, la remarque du registre sur la légende de l'article (des vitrines dégradées que la photo ne montre pas) devient « illustré par la vue d'une rue de la ville, qui ne montre pas l'événement » ; USE-094, la remarque du registre (« la photo ne démontre pas que ce bateau se trouve dans la forêt ») est retirée : la photo montre, selon son titre, une barque à Villandry ; USE-093, USE-095 et USE-096, notices alignées sur celles des mêmes médias (USE-035, USE-061) ou sur le titre de la photo (la Melpomène d'Enrique Barros).
4. **Support** [S] : Yeppa en « Guide de voyage » (plateforme de voyage), Ozan Gökuç en « Cabinet médical ».
5. **Photos nouvelles** : 38688489, titre court « Villandry » ; 40036567, titre court « Bilbao », lieux tirés du titre des photos.
6. **Crédit** : Monuvista crédite la photo « Karl Forterre, CC BY 4.0, via Wikimedia Commons », comme ses parutions USE-061 et USE-066 ; la notice ne le dit pas, comme les autres reprises depuis Commons.
7. **Titre abrégé** : USE-092, le titre de l'article d'Échos Tricolores (« Poitiers sous tension : quand une manifestation pacifique bascule dans la violence ») est ramené à « Poitiers sous tension », à la demande de Karl (21 décembre 2026).

Lots 5 à 10 (USE-097 à USE-126) :

1. **Lieu des médias** : Sud Radio en France (« station de radio française ») ; London Star à Londres (« centré sur Londres ») ; L'Écho de l'Hermine en Vendée (« consacré à la Vendée ») ; fotoMap, Visitalugares et Últimas Noticias de Hoy en Espagne (« site espagnol », « guide espagnol »), point posé au centre du pays [S] ; TBM06 et Ton Soutien Psy comme leurs parutions précédentes [C] ; tous les autres « en ligne, lieu non établi » [S], y compris Lorrain Expo, dont le nom seul ne situe pas le site.
2. **Notices retouchées** : les remarques du registre sur les sites (recours à l'IA, dates d'ajout incertaines, captures de contrôle) sont retirées, comme pour les lots précédents ; « le monument aux Girondins » devient « une fontaine du monument dit « aux Girondins » » (USE-105) ; la photo du train est « la photo d'un train en gare de Poitiers » (USE-099, USE-118), et la notice dit qu'elle est sans lien avec les incidents évoqués (USE-118), comme celle des anciens chais pour l'entrepôt de Strasbourg (USE-104) ; Ton Soutien Psy présente deux photos « comme vue de Limoges » (USE-123, USE-126) : la notice le dit, avec le vrai lieu ; les notices de Via Nostalgia nomment le monument et la photo d'après les titres des photos.
3. **Supports** [S] : nouveaux types « Radio » (Sud Radio), « Site spécialisé » (Lorrain Expo), « Site cartographique » (Mapcarta) et « Guide du patrimoine » (Via Nostalgia) ; les autres médias nouveaux reprennent un type existant.
4. **Photos nouvelles** : 40970963, 38279506 et 23414383, titre court « Niort » (23414383, banc en automne : classé à Niort, lieu confirmé par Karl le 28 septembre 2026, `atelier/resultats/niort-classement.csv`) ; 38694058 « Villandry » ; 40014631, 39903591, 39903593 et 39903594 « Bilbao » ; 38561990, portrait, « Un regard », lieu de prise non indiqué, comme les autres portraits.
5. **Palettes** : `sources/outils/palette.py` donnait une gamme de gris à toute photo d'une seule teinte, même vive (le banc orange de 23414383) ; corrigé le 19 décembre 2026 : seules les photos sans couleur reçoivent les gris (ici, la cathédrale de Bilbao en noir et blanc). Les palettes déjà enregistrées ne changent pas.
6. **Sud Radio** : station connue pour ses débats ; la notice reprend la présentation neutre du registre (« station de radio française d'information et de débat »). Karl a validé le 21 décembre 2026 que ses deux parutions restent affichées.
7. **Dates** [C] : le classeur S55 n'a pas de date de parution ; ces trente notices n'en ont pas.

## Mise à jour du 23 décembre 2026 (163 parutions, 63 photos)

- **Réglé par Karl** : LineCoaching écarté ; Mapcarta (USE-116, USE-129 à USE-133) garde ses six
  fiches de Cognac, comptées une par une comme au registre.
- **Titres courts proposés** [S] : « Les alliances », « Un sourire », « Un portrait » (déjà pris par
  la photo 38536479) et « À table ».
- **Lieux déduits** [S] : les 46 parutions des médias de `DEDUITS` (`sources/outils/lieux-2026-12-23.py`).
  Les moins sûrs : Plutonic Planes, NexaCurrent et Solar Post Cap Lights (États-Unis), Vesper (Turquie),
  Yeppa (Pays-Bas), France Travel (Bayonne, ville d'origine de son créateur).
- **Zaplo Studio** : « Studio basé à Paris » selon son accueil ; ses deux éditeurs ont leurs sièges à
  Angers et à Menton.
- **USE-161, Christopher Helm** : le site sert une histoire à la place de l'article quand une visite lui
  paraît automatique (il l'explique lui-même) ; à ouvrir dans un navigateur.
- **Adresses** : This Is Vegan, Mapcarta, btobjob et Monumentum refusent les robots, ce qui ne prouve
  rien. Leurs libellés viennent du registre.
- **Chausey, 34939467** : Pexels la situe à Saint-Planchers ; la rubrique suit le site.
