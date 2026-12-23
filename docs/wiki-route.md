# Wiki route : verser une photo dans Wikipédia

Protocole suivi depuis le 28 octobre 2026 pour que les photos de Karl, partagées sous
licence libre (CC BY-SA 4.0) sur Wikimedia Commons, illustrent des articles de Wikipédia,
puis entrent dans le panneau « Mes photos dans Wikipédia » du site photo. Karl fait
lui-même chaque modification, connecté à son compte « Karl Forterre », valable sur toutes
les Wikipédias et sur Commons. Une session Claude prépare tout et vérifie ensuite ; elle
ne modifie jamais Wikipédia ni Commons elle-même.

## Le principe

- **Une photo, un article, une partie.** On choisit la partie dont le texte parle déjà
  de ce que montre la photo, de préférence une partie sans image. On ne remplace jamais
  une image existante et on évite les galeries déjà pleines.
- **Toutes les Wikipédias comptent** : français, basque, asturien, espagnol, galicien…
  La légende est écrite dans la langue de l'article ; elle est courte et factuelle, et ne
  nomme pas le photographe : le crédit figure sur Commons.
- **Aucun lien vers les sites de Karl** dans les articles : seulement la photo.
- **La ligne éditoriale du dépôt** s'applique aux légendes (`CLAUDE.md`, « Ligne
  éditoriale ») : un monument se présente par ce qu'il célèbre de républicain, de
  populaire ou d'ouvrier.

## Pas de texte écrit par une IA dans Wikipédia

Constat du 21 décembre 2026, d'après les règles elles-mêmes :

- **En français** ([WP:IA](https://fr.wikipedia.org/wiki/Wikip%C3%A9dia:Intelligence_artificielle_g%C3%A9n%C3%A9rative),
  depuis septembre 2026) : rédiger un article avec une IA est interdit, traductions
  comprises ; un message écrit par une IA en page de discussion enfreint les règles de
  savoir-vivre. Restent admis la correction de l'orthographe et une aide limitée, vérifiée en
  entier et **signalée** (avec le nom de l'outil) dans le résumé de modification.
- **En anglais** ([WP:LLM](https://en.wikipedia.org/wiki/Wikipedia:Writing_articles_with_large_language_models),
  depuis mars 2026) : interdit aussi ; seule une traduction est admise, relue par une personne
  à l'aise dans les deux langues, chaque source vérifiée. L'usage répété mène au blocage.
- Les autres Wikipédias ont leurs propres règles : les lire avant d'y toucher.

**Une session n'écrit donc plus** d'article, de partie, de traduction, de légende, de résumé de
modification ni de message de discussion destinés à Wikipédia. Elle peut trouver la bonne
partie, donner le lien, la syntaxe et le nom du fichier, réunir des sources à lire, vérifier un
fait ou l'orthographe d'un texte de Karl, puis contrôler le résultat en ligne. Karl écrit avec
ses mots. Les textes de `docs/wiki-suivi/articles/` ne sont plus à publier.

## Les étapes

### 1. Choisir les photos (session)

Lister les fichiers que Karl a versés sur Commons, puis garder ceux qu'aucun article
n'utilise encore :

- fichiers : `https://commons.wikimedia.org/w/api.php?action=query&list=allimages&aiuser=Karl_Forterre&aisort=timestamp&aidir=descending&ailimit=200&format=json` ;
- usages : `https://commons.wikimedia.org/w/api.php?action=query&prop=globalusage&titles=File:…|File:…&gulimit=500&guprop=namespace&format=json`
  (espace de noms `0` : un article).

La description de chaque fichier sur Commons (`…/w/index.php?title=File:…&action=raw`)
dit ce que montre la photo, avec ses coordonnées.

### 2. Trouver l'article et la partie (session)

- Chercher les articles du sujet dans chaque langue (recherche de chaque Wikipédia, ou
  liens interlangues).
- Lire leur texte brut (`https://<langue>.wikipedia.org/w/index.php?title=<Article>&action=raw`)
  et y repérer la partie qui parle de ce que montre la photo.
- Vérifier les images déjà présentes, dans la partie et dans tout l'article : pas de
  doublon du même sujet, pas de galerie déjà pleine.
- Lire l'historique de l'article (`…/w/index.php?title=<Article>&action=history`) et les
  contributions de Karl sur cette Wikipédia (`Special:Contributions/Karl_Forterre`). Une
  photo déjà retirée d'un article n'y est jamais reproposée : la remettre serait une
  guerre d'édition. C'est arrivé le 29 octobre, faute de cette lecture : la statue de la
  Loi, retirée le 6 octobre de l'article espagnol sur l'hôtel de ville de Bilbao, y a été
  reproposée et retirée de nouveau trois minutes plus tard.

### 3. Préparer ce que Karl copie (session)

Pour chaque photo, la session donne à Karl, dans cet ordre :

1. **Le lien de modification de la partie**, qui ouvre l'éditeur de cette seule partie :
   `https://<langue>.wikipedia.org/w/index.php?title=<Article>&action=edit&section=<N>`.
   `N` est le rang du titre de la partie dans le texte de l'article, tous niveaux de
   titres confondus, en comptant à partir de 1.
2. **La case entière à copier** : tout le texte actuel de la partie, avec la ligne de la
   photo ajoutée à la bonne place (juste sous le titre, ou dans la galerie). La légende y
   reste à écrire par Karl (voir « Pas de texte écrit par une IA dans Wikipédia »).
3. **Ce que le résumé de modification doit dire** ; Karl l'écrit.
4. **Le lien vers la photo sur Commons**, pour la reconnaître.

Le texte de la partie se lit juste avant, pour être à jour :
`…/w/index.php?title=<Article>&action=raw&section=<N>`. La ligne de la photo prend le nom
local des fichiers (`Fichier:` en français, `Fitxategi:` en basque, `Archivo:` en
espagnol, `Ficheiro:` en galicien, `Imaxe:` en asturien ; `File:` marche partout) :

    [[Fichier:Nom exact sur Commons.jpg|vignette|Légende.]]

Une photo en hauteur prend aussi `upright`, qui la garde à une taille raisonnable. Dans une
galerie (`<gallery>`), on ajoute une ligne `Fichier:Nom.jpg|Légende.` à côté des autres.

### 4. Modifier (Karl)

1. Ouvrir le lien de modification, connecté à son compte.
2. Cliquer dans la grande case, tout sélectionner (Cmd + A sur le Mac), coller la case
   entière donnée par la session : elle remplace tout le texte de la partie.
3. Coller le résumé dans la case « Résumé », vérifier si besoin avec « Prévisualiser »,
   puis cliquer sur le bouton bleu de publication (« Publier les modifications », ou sa
   traduction dans la langue de l'article).
4. Dire « c'est fait » à la session.

Deux précautions :

- **Une case de partie ne se colle que dans le lien de cette partie.** Collée dans
  l'éditeur de la page entière, elle efface tout le reste de l'article : c'est arrivé le
  28 octobre sur « Moyemont », rétabli le jour même d'une seule modification.
- **Si Wikipédia refuse d'enregistrer** (par exemple un lien vers un site bloqué, comme
  geneanet.org), ne pas insister : envoyer une capture d'écran à la session, qui donne
  une case corrigée.

Karl ne donne jamais son mot de passe à une session.

### 5. Vérifier, puis mettre la photo sur le site (session)

- Relire l'article en ligne : la photo est là, le reste n'a pas changé (même taille à
  quelques dizaines d'octets près, rien d'effacé), et l'historique ne montre aucune
  annulation.
- Ajouter la ligne de la photo à `vitrine/wikipedia.csv` (mode d'emploi :
  `vitrine/README.md`, « Photos dans Wikipédia ») : la Wikipédia, l'article, la partie,
  la légende telle que publiée, le fichier, la date de la modification, les coordonnées
  données par Commons, le lieu et sa région dans les trois langues, et la licence du
  fichier telle que sa page Commons l'indique (CC BY-SA 4.0, CC BY 4.0, CC0, ou les deux
  premières : jamais supposée). La pull request vers
  `main` met la photo dans le panneau à la construction suivante, et la page de la photo
  cite l'article.
- Les photos de Karl sont presque toutes sur Pexels. Leur numéro Pexels se lit dans leur
  description sur Commons (« Aussi publiée par l'auteur sur Pexels : … »), se retrouve
  par leur titre dans `vitrine/donnees/textes-fr.csv`, ou en comparant les vignettes.
  Attention : dans la fiche de suivi, « refusée » veut dire seulement que Pexels ne l'a pas
  mise en avant ; la photo est bien publiée. Si elle n'est pas encore sur le site (absente
  de `vitrine/photos.txt`, souvent parce qu'elle n'a pas de titre), l'ajouter à
  `photos.txt` avec ses titres (anglais dans `atelier/resultats/`, français et chinois dans
  `vitrine/donnees/`), comme le 30 octobre pour la Justice et la cathédrale de Bilbao.
- Une photo versée seulement sur Commons entre aussi dans le panneau : sa colonne `photo`
  reste vide, et ses titres et sa taille sont dans `wikipedia.csv` ; son image vient de
  Commons, et « Voir la photo » mène à sa page Commons (vue de face de l'hôtel de ville de
  Niort).

### 6. Suivre (session)

- Un contrôle chaque semaine : chaque photo est toujours dans son article, rien de neuf
  sur la page de discussion de Karl, aucun blocage dans le journal. La liste de toutes
  les Wikipédias où Karl a contribué, avec le nombre de ses modifications, est à
  `https://meta.wikimedia.org/wiki/Special:CentralAuth/Karl_Forterre` : les contributions
  de chacune y montrent les modifications annulées.
- Une photo retirée par un autre contributeur ne se remet pas : pas de guerre
  d'édition. On lit la raison, on en tient compte pour les suivantes, et on le signale à
  Karl ; sa ligne reste dans `wikipedia.csv` (règle de Karl du 1er décembre 2026 : on n'en
  retire jamais une ligne).
- Le journal des versements de Karl sur Commons
  (`https://commons.wikimedia.org/w/index.php?title=Special:Log&type=upload&user=Karl_Forterre`)
  garde chaque fichier, même supprimé : il dit si un fichier a disparu.

### Quand une photo de Karl a été remplacée

L'exemple de l'hôtel de ville de Niort (29 octobre 2026) :

- L'infobox vide (`{{Infobox Monument}}`) prend sa photo dans Wikidata. Remettre la photo
  écartée, dans l'article ou dans Wikidata, serait une guerre d'édition.
- Ce qui a marché : comprendre le choix (une vue de face avec le beffroi), puis
  prendre une nouvelle photo qui y répond (de face, entière, sans passants, en très haute
  définition, perspective redressée). Elle a été versée sur Commons avant Pexels, et sa
  page Commons a reçu « dépeint » (l'élément Wikidata).
- Elle a ensuite remplacé l'image de l'élément Wikidata, en changeant aussi la date et
  la légende jointes. Wikidata n'a pas de case de résumé : l'explication est allée dans un
  message à celui qui avait fait le choix, sur la page de discussion de l'article, avec
  `{{Notif|Nom}}` et la signature `~~~~`, en lui laissant le dernier mot.
- La première photo, de biais, a trouvé une autre place : la partie dont le texte parle
  de ce qu'elle montre (l'escalier d'accès), sans toucher à l'infobox.
- La notoriété d'une photo ailleurs (Pexels) n'est jamais un argument sur Wikipédia.

## Autorisations de Commons : la méthode à retenir (équipe VRT)

Leçons du 23 novembre, du 11 et du 14 décembre 2026. Une photo publiée sur Pexels avant
Commons passe pour une photo déjà publiée ailleurs : sans autorisation enregistrée, un
contributeur la marque « No permission since » (cinq fichiers le 11 décembre, par
ForeverFlying) et Commons peut la supprimer au bout de sept jours. La remarque de l'équipe
du 23 novembre (« pas nécessairement besoin d'une autorisation » pour ses propres photos,
sauf si quelqu'un doute de la paternité) ne protège donc pas une photo déjà sur Pexels.
L'équipe ne peut pas non plus enregistrer d'autorisation pour l'avenir : chaque versement
demande son courriel.

1. **Verser** la photo avec `{{subst:PP}}` dans le champ « permission » (le modèle prend la
   date seul) et, dans la description, le lien de la photo sur Pexels.
2. **Préparer le courriel (session)**, dans les jours qui suivent et avant trente jours :
   la déclaration du modèle COM:CONSENT, pour chaque fichier son nom exact, son lien
   Commons et son lien Pexels, la licence affichée sur sa page, puis « Photographe, auteur
   des photographies » et la date. Avant de la donner à Karl, vérifier sur Commons chaque
   nom, chaque lien (il ouvre la bonne page) et chaque licence.
3. **Des liens directs, toujours.** Karl colle lui-même le texte préparé en session dans un
   nouveau courriel (bouton Copier de l'artefact). **Aucune session ne prépare de brouillon
   avec l'outil Gmail** : il remplace chaque lien par une redirection
   `https://www.google.com/url?q=…` (constaté le 16 décembre 2026 ; c'est ce qui avait abîmé
   le courriel du 11 décembre). Jamais non plus de lien copié depuis un courriel reçu dans
   Gmail, pour la même raison. L'équipe a refusé ces liens le 14 décembre (« sans tout ce
   bazar de Google autour »). Avant d'envoyer, survoler un lien : il commence par
   `https://commons.wikimedia.org`.
4. **Un seul numéro de dossier par courriel.** Pour compléter un dossier, répondre avec
   `[Ticket#…]` dans l'objet ; pour un nouveau lot, écrire un nouveau courriel, qui ouvre
   un nouveau dossier. Ne demander ni autorisation pour l'avenir ni rattachement au compte.
5. **Remonter le courriel en tête du suivi.** La session met le texte prêt à coller dans le
   tableau de suivi que Karl lit (artefact « Vos photos dans Wikipédia » : une carte de la
   zone « faire », le texte dans le champ `copie`, qui affiche un bouton Copier) et en tête du
   PDF (`docs/wiki-suivi/courriel-a-envoyer.txt`, lu par `fabriquer.py`). Karl l'envoie ; la session n'envoie jamais rien elle-même.
6. **Suivre.** Noter la date d'envoi et le numéro de dossier dans
   `docs/wiki-suivi/a-faire.md` (section 5) ; quelques jours plus tard, vérifier sur chaque
   fichier que le modèle est devenu `{{PermissionTicket|id=…}}`, puis retirer l'encart.
   `docs/wiki-suivi/veille_commons.py` relit d'un coup l'état de tous les fichiers et leur
   présence dans les articles (point de veille, `.claude/skills/point-de-veille/`). Un
   fichier marqué « No permission since » : remplacer le marquage par `{{subst:PP}}` et
   répondre au dossier sans attendre.

## Bonnes manières avec les serveurs de Wikimédia

- Une demande toutes les 8 à 15 secondes, avec un User-Agent qui donne un contact
  (contact@karlforterre.fr) ; sur une erreur 429, attendre 20, puis 40, puis 80 secondes.
- Lectures seulement, par `action=raw` et l'API publique.

## Le tableau de suivi

`docs/wiki-suivi/` tient le suivi de toutes les photos, une ligne par photo et par
article : `suivi-wikipedia.xlsx` (onglets Suivi, Bilan, À rassembler, À créer), tiré par
`fabriquer.py` de `vitrine/wikipedia.csv` (les photos en ligne), de `pistes.csv` (les
photos à ajouter, prêtes, à vérifier, à identifier, en attente, refusées ou écartées, avec
la raison ; « à ajouter » : déjà sur Commons, il ne reste qu'à modifier l'article ;
« refusée » : retirée d'un article par un autre contributeur, à ne jamais y remettre) et de
`creations.csv` (articles à écrire ou à compléter, monuments à photographier ; voir
« Créer ou compléter un article »).
Le même programme écrit `vos-photos-dans-wikipedia.pdf`, le suivi à lire, avec la vignette
de chaque photo, en trois parties demandées par Karl le 2 novembre 2026 : les photos
déposées (dans un article), refusées (retirées, ou écartées d'avance) et à demander
(à ajouter, prêtes, à vérifier, à identifier, en attente) ; une quatrième partie, « À
créer », depuis le 13 novembre. À chaque ajout, la session met à jour
`wikipedia.csv` et `pistes.csv`, relance `python3 docs/wiki-suivi/fabriquer.py` (il demande
openpyxl, curl et Chromium, outils de session ; `--verifie-le AAAA-MM-JJ` après le
contrôle de l'étape 6, que le PDF mentionne alors), recalcule le classeur avec LibreOffice
pour que les totaux s'affichent partout, et envoie le PDF et le tableau à Karl.
`consigne-rassemblement.txt` est la consigne que Karl colle dans Claude sur son Mac pour
rassembler d'un coup les originaux des photos prêtes, avant de les verser sur Commons.

## Créer ou compléter un article

Depuis le 13 novembre 2026, à la demande de Karl, la route cherche aussi les articles qui
manquent : `docs/wiki-suivi/creations.csv`, partie « À créer » du PDF.

- **Ce qu'on choisit** : un sujet que Karl a photographié et que Wikipédia admet d'office
  (monument historique en France, bien d'intérêt culturel en Espagne), sans article dans
  une langue, ou réduit à une ébauche que Wikipédia elle-même demande de compléter
  (`{{Expand French}}`, `{{Expand Spanish}}`). Jamais d'article sur Karl, ses sites ou ses
  photos, ni de lien vers ses sites.
- **Les sources** : la base Mérimée (pop.culture.gouv.fr), les articles des autres langues
  et leurs propres sources. Un article ne dit que ce que ses sources publiées disent ; la
  ligne éditoriale du dépôt vaut aussi (l'Universidad Laboral de Gijón présentée par sa
  destination ouvrière, en rappelant qu'elle fut bâtie par le régime franquiste).
- **Suspendu le 21 décembre 2026** : la méthode ci-dessous, suivie en novembre, est contraire
  aux règles de Wikipédia sur l'IA (voir plus haut). Une session ne l'applique plus.
- **Qui faisait quoi** : la session écrivait l'article entier en wikicode, avec ses références,
  sa boîte d'information et les photos de Karl déjà sur Commons, le range dans
  `docs/wiki-suivi/articles/` et le fait rendre à l'essai par l'API de Wikipédia
  (`action=parse`, sans rien enregistrer) pour vérifier modèles, liens et catégories ; Karl
  le relit, crée la page, colle le texte et publie. La page se relie ensuite à son élément
  Wikidata (menu « Langues », « Ajouter des liens interlangues »), qui remplit la boîte
  d'information « Infobox Monument » (photo, coordonnées, protection). Avant d'écrire,
  vérifier qu'aucun article n'existe dans aucune langue sous un autre nom : les liens de
  l'élément Wikidata, et une recherche dans la Wikipédia visée (les halles de Niort
  n'avaient d'article qu'en anglais ; l'hôtel de ville de Bilbao en a un en français,
  « Mairie de Bilbao »). Une source se lit avant d'être reprise : l'article anglais sur les
  halles prenait les 12 mètres des pilotis pour la hauteur du toit. Une traduction le dit dans le résumé de modification (« Traduction de l'article
  « … » de Wikipédia en espagnol » ; en anglais : « Content in this edit is translated
  from the existing French Wikipedia article at [[:fr:…]]; see its history for
  attribution. »), et, en français, par `{{Traduction/Référence|es|Titre|numéro de
  version}}` en page de discussion.
- **Wikipédia en anglais** ne laisse créer un article qu'aux comptes « autoconfirmés » :
  4 jours et 10 modifications. Karl en avait 6 le 13 novembre. Sinon, un brouillon
  relu par des bénévoles (*Articles for Creation*), qui prend des semaines.
- **Monuments à photographier** : les monuments historiques de Niort dont l'élément
  Wikidata n'a pas d'image (requête SPARQL sur les éléments à identifiant Mérimée de la
  commune 79191, `query.wikidata.org`). Une photo de Karl, versée sur Commons, devient
  l'image de l'élément (propriété P18), puis celle d'un futur article.

## Où en est la route (30 octobre 2026)

Sur les 24 fichiers que Karl a versés sur Commons, 22 illustrent un article (dont un par
l'image de Wikidata) et 2 attendent leur tour (Cognac, sans place libre ; la Loi, refusée).
Les vingt-deux sont dans `vitrine/wikipedia.csv` et dans le panneau du site ; seule la vue de
face de l'hôtel de ville de Niort n'est que sur Commons.

Pour Villandry, Karl a ajouté le 29 octobre à l'article anglais une partie « Gardens »
qui manquait, écrite d'après les pages officielles du château (restauration de Joachim
Carvallo, jardin du soleil de 2008, entretien biologique depuis 2009), avec deux photos
versées pour l'occasion ; le parterre de l'Amour passionné a rejoint la galerie de l'article. La photo des parterres vus d'en haut, prévue pour « History »,
reste en attente. Les nouvelles photos de Villandry sont déjà sur Pexels : leur page
Commons porte `{{Permission pending}}`, et Karl ajoute leurs noms à son autorisation
envoyée par courriel.

### Les 336 propositions du 30 octobre

Karl a fourni le 30 octobre deux listes écrites par un autre modèle d'après les titres et
les mots-clés, sans voir les photos : `propositions-wiki-336.md` (336 photos, priorités 1 à
3) et `propositions-wiki-priorites.md` (les 97 des priorités 1 et 2). Relues le 30 octobre
en regardant chaque photo retenue et les articles visés. Leçons :

- **Les identifications sont souvent fausses** : 23414381 et 23414382 montrent Saint-André
  et non Notre-Dame de Niort ; 40189681 est la tour de l'Universidad Laboral de Gijón ;
  Statue de la Liberté, aqueducs, églises « sans nom » restent à identifier par Karl.
- **Écartées** : œuvres et bâtiments récents en France (Commons les supprime faute de
  liberté de panorama : pont Chaban-Delmas, tour Montparnasse, monuments aux morts au
  sculpteur inconnu, vitraux modernes) ; manifestations et personnes reconnaissables ;
  sujets génériques (fleurs, cafés, chats, flous), soit l'essentiel de la priorité 3 ;
  articles déjà bien illustrés (Girondins, Quinconces, Zubizuri, tour Iberdrola, Isozaki
  Atea, Poitiers, Mont-Saint-Michel, Évron, Villandry, déjà riche de cinq photos).
- **Retenues** : pic du Midi d'Ossau (en, fait), phare du Loup (fr « Îles Chausey », fait).
- **Pistes vérifiées, à confirmer par Karl** : 23414382, Saint-André au-dessus de la
  Sèvre, pour l'article italien « Niort », sans photo dans son texte ; 13263155, viaduc de
  Laval en noir et blanc, pour « Viaduc de Laval » (partie Description : neuf arches de
  granite). 39228273, d'abord prise pour l'église de Buzy, ne l'est pas (comparée le
  21 novembre 2026 à la seule vue de Saint-Saturnin sur Commons) : c'est l'église Saint-Lizier de
  Bescat, la commune voisine (identifiée le 21 novembre).
- **À identifier par Karl** : 32053231 (église néogothique d'Angers), 39517000 (façade
  plateresque en Espagne), 35104307 et 35104310 (remparts médiévaux, peut-être Fougères),
  35168742 (campanile en Mayenne), 19047674 (réplique de la statue de la Liberté),
  34939467 (tourelle « à Saint-Planchers »), 34894969 (pyramide à Chausey), 12076681
  (Angoulême), 34849705 (chœur gothique du Mont-Saint-Michel).
- Plusieurs photos récentes, sans titre sur Pexels, ne sont pas encore sur le site (Évron
  402743xx, Bilbao 4001463x, 400607xx) : les ajouter comme la Justice et la cathédrale de
  Bilbao si elles entrent dans un article.

### En attente

| Photo sur Commons | Piste |
|---|---|
| Bilbao - hôtel de ville, statue de la Loi - 2026.jpg | aucune pour l'instant : l'article espagnol « Casa consistorial de Bilbao » l'a refusée deux fois (Xabier, 6 octobre : « Imagen repetida, ya supra » ; 29 octobre : « Imagen duplicada, no repetir imágenes »), ne plus l'y proposer |
| Cognac - hôtel de ville - 2025.jpg | l'hôtel de ville est déjà montré dans les articles français, anglais, allemand et espagnol sur Cognac et dans « Cognac Public Garden » : chercher ailleurs |

### Déjà dans des articles

| Photo | Wikipédia | Article | Partie | Ajoutée |
|---|---|---|---|---|
| Îles Chausey, phare du Loup dans la brume | français | Îles Chausey | galerie de « Pour mémoire » | 30 octobre 2026 |
| Pic du Midi d'Ossau, vu du nord | anglais | Pic du Midi d'Ossau | Appearance | 30 octobre 2026 |
| Villandry, parterres vus d'en haut | anglais | Parterre | Gallery | 30 octobre 2026 |
| Niort, flèches de Saint-André dans la verdure | espagnol | Niort | Geografía | 30 octobre 2026 |
| Bilbao, cathédrale, façade et flèche | français | Cathédrale Saint-Jacques de Bilbao | Description | 30 octobre 2026 |
| Villandry, parterre de l'Amour passionné | anglais | Château de Villandry | Gallery | 29 octobre 2026 |
| Villandry, potager décoratif | anglais | Château de Villandry | Gardens | 29 octobre 2026 |
| Villandry, miroir d'eau du jardin d'eau | anglais | Château de Villandry | Gardens | 29 octobre 2026 |
| Xonrupt-Longemer, chapelle Saint-Florent | français | Lac de Longemer | Histoire religieuse | 29 octobre 2026 |
| Îles Chausey, le phare vu de la mer | espagnol | Islas Chausey | Geografía | 29 octobre 2026 |
| Niort, hôtel de ville, vue de face (seulement sur Commons) | français | Hôtel de ville de Niort | image de l'infobox, par Wikidata (Q56863003) ; Baidax prévenu | 29 octobre 2026 |
| Niort, hôtel de ville, escalier d'accès | français | Hôtel de ville de Niort | Statut patrimonial | 29 octobre 2026 |
| Galice, éclipse totale (couronne solaire) | français | Éclipse solaire du 12 août 2026 | Galerie | 29 octobre 2026 |
| Bilbao, statue de la Justice | basque | Bilboko udaletxea | Eraikina | 29 octobre 2026 |
| Irun, hôtel de ville | basque | Irungo Udala | Udaletxea | 28 octobre 2026 |
| Gijón, Universidad Laboral | asturien | Universidá Llaboral de Xixón | La torre | 28 octobre 2026 |
| Bordeaux, Génie de la Liberté | français | Monument aux Girondins | Description | 28 octobre 2026 |
| Moyemont, chemin bordé d'arbres | français | Moyemont | Géologie et relief | 28 octobre 2026 |
| Buzy, dolmen | français | Dolmen de Buzy | Description | 8 octobre 2026 |
| Niort, hôtel de préfecture | français | Hôtel de préfecture des Deux-Sèvres | image de l'infobox | 8 octobre 2026 |
| Niort, église Saint-André | français | Église Saint-André de Niort | Extérieur | 6 octobre 2026 |
| Îles Chausey, tour du phare | français | Phare de Chausey | Historique | 6 octobre 2026 |

## Le tableau de suivi (artefact)

https://claude.ai/artifact/4rdncRs48iDd3YGQD1GRG6, refait le 22 décembre 2026 : l'ancien suivi
faisait 232 écrans de téléphone, sans rien pouvoir cocher, et chaque republication effaçait les
modifications des autres. La page ne contient plus que la mise en page ; le contenu est dans la
base de l'artefact, que lisent et écrivent les sessions et ALFRED par l'outil `ArtifactData`.

- **Collection `cartes`**, une carte par document : `zone` (`faire`, `attente`, `idee`,
  `garde` pour une idée gardée pour plus tard, ou `fait`), `rang` (ordre), `titre`, `resume`, et au besoin `sujet` (rubrique des idées),
  `date`, `points` (liste), `copie` (texte avec bouton Copier), `lien` et `lien_nom`,
  `conseil` (`true` pour la seule idée à faire en premier), `paires` (images avant et après :
  `nom`, `avant`, `apres`, `forme` : `large` ou `haut` ; ou `vues`, une liste de `nom` et
  `image`, quand il y a plusieurs versions ; `entiere` : `true` pour une page entière, montrée
  par son début et agrandie au toucher), `options` (boutons propres à la carte, à la place
  d'Oui, Plus tard et Non : `id` et `nom`).
- **Collection `reponses`**, écrite par Karl seul, sous le même identifiant : `choix` (`oui`,
  `tard`, `non`, `fait`, ou l'`id` d'une option), `mot` (sa réponse écrite) et `le` (la date). La lire à chaque
  séance ; ne jamais y écrire.
- Après une réponse : une idée acceptée devient un travail, puis une carte de la zone `fait` ;
  une chose faite est vérifiée, puis passe à `fait`. Trois cartes au plus dans « À faire ».
- **Images avant et après** : elles sont publiées avec la page, dans `images/`
  (`nom-avant.webp`, `nom-apres.webp`), téléphone et ordinateur. C'est le seul cas, avec un changement de mise en page,
  où l'on republie l'artefact ; lire d'abord la version en ligne.
- **Archives** : l'ancien suivi complet est la page `archives.html` du même artefact (photos
  déposées, refusées, à demander, textes à copier, fiches Pexels).
