# État de référence

Point de départ de la campagne, relevé le 5 décembre 2026. Chaque relevé suivant s'ajoute en
fin de fichier, daté, avec sa source ; on compare quatre semaines à quatre semaines.

## Impressions et clics par semaine (Google)

Source : `vitrine/donnees/historique.json` (relevé de la nuit du 4 décembre). Impressions /
clics ; semaines complètes du lundi au dimanche. GoatCounter ne compte que le site photo, et ses
chiffres sont douteux (beaucoup d'accès « directs ou inconnus » : robots probables).

| Semaine du | Photo, web | Photo, images | Auteur, web | Auteur, images | GoatCounter (photo) |
| --- | --- | --- | --- | --- | --- |
| 2026-09-21 | 0 / 0 | 0 / 0 | 3 / 0 | 0 / 0 | — |
| 2026-09-28 | 2 / 0 | 0 / 0 | 9 / 1 | 0 / 0 | 5 |
| 2026-10-05 | 1 / 0 | 0 / 0 | 19 / 1 | 1 / 0 | 7 |
| 2026-10-12 | 4 / 0 | 0 / 0 | 15 / 0 | 7 / 0 | 3 |
| 2026-10-19 | 60 / 1 | 32 / 0 | 11 / 2 | 4 / 0 | 84 |
| 2026-10-26 | 183 / 0 | 213 / 0 | 17 / 2 | 13 / 1 | 293 |
| 2026-11-02 | 174 / 0 | 170 / 1 | 9 / 0 | 3 / 0 | 282 |
| 2026-11-09 | 9 / 0 | 0 / 0 | 38 / 0 | 3 / 0 | 526 |
| 2026-11-16 | 0 / 0 | 0 / 0 | 12 / 0 | 5 / 0 | 20 |
| 2026-11-23 | 0 / 0 | 0 / 0 | 13 / 1 | 4 / 0 | 456 |

Bing : ses chiffres « karlforterre.fr » couvrent tout le domaine, site photo compris, jusqu'au
lot 2. Seul, le site d'auteur n'y a eu qu'une impression le 9 et une le 23 novembre.

## Search Console, relevé du 5 décembre (27 septembre au 3 décembre 2026)

Relevé fait par ChatGPT sur l'ordinateur de Karl ; PDF hors dépôt.

| Vue | Clics | Impressions | CTR | Position | Dernier jour avec impressions |
| --- | --- | --- | --- | --- | --- |
| Site photo, web | 1 | 433 | 0,2 % | 16,3 | 9 novembre |
| Site photo, images | 1 | 415 | 0,2 % | 42,6 | 8 novembre |
| Site d'auteur, web | 7 | 156 | 4,5 % | 7,6 | 2 décembre |
| Site d'auteur, images | 1 | 41 | 2,4 % | 35,7 | 1er décembre |
| Fonctions d'IA générative (domaine) | 0 | 39 | 0 % | — | — |

Recherches : site photo, web, 36 recherches, en tête « basque country images » (38), « basque
country photos » (32), « basque country pictures » (29) ; site d'auteur, web, 4 recherches :
« authorial mediation » (17 impressions, position 1,94), « auctoriale » (3), « forterre » (1),
« fonterre » (1).

Indexation (les deux sites ensemble, mise à jour du 30 novembre) : 879 pages indexées, 687 non
indexées. Le 6 novembre : 1 456 indexées et 34 non indexées ; le 7 : 946 et 591.

| Motif de non-indexation | Source | Pages |
| --- | --- | --- |
| Explorée, actuellement non indexée | Systèmes Google | 674 |
| Exclue par la balise « noindex » | Site | 8 |
| Page avec redirection | Site | 4 |
| Autre page avec balise canonique correcte | Site | 1 |
| Page en double, autre canonique choisie par Google | Systèmes Google | 0 |

Inspection d'URL : https://photos.karlforterre.fr/, /galeries/niort/ et /photo/38694050/
« Explorée, actuellement non indexée », canonique du site retenue par Google, test en ligne
« peut être indexée » ; https://karlforterre.fr/ indexée.

Exploration (90 jours) : site photo 2 902 demandes, 100 % de réponses 200, aucun problème d'hôte ;
site d'auteur 513 demandes, aucun problème d'hôte.

Liens : 9 liens externes venus de 8 sites (linkedin.com, bikersgo.social, eter9.com,
mastodon.social, matechan.com, myportfolio.com, sanyora.social, scamadviser.com), tous vers
https://karlforterre.fr/ ; aucun vers le site photo.

Plans du site : aucun envoyé avant le 5 décembre ; envoyés ce jour-là par Codex, « Opération
effectuée », 681 pages (photo) et 26 (auteur).

## Vitesse et accessibilité (laboratoire)

Lighthouse 12.8, une exécution par page, téléphone simulé sauf mention ; aucune donnée de terrain.

| Page | Performance | Accessibilité | Bonnes pratiques | SEO |
| --- | --- | --- | --- | --- |
| karlforterre.fr, accueil | 94 | 94 | 100 | 100 |
| karlforterre.fr, accueil sur ordinateur | 76 | 94 | 100 | 100 |
| karlforterre.fr/en/ | 98 | 94 | 100 | 100 |
| karlforterre.fr/memoire/ | 100 | 92 | 100 | 100 |
| Chapitre « Définitions » | 99 | 85 | 100 | 100 |
| Site photo, accueil | 100 | 100 | 79 | 100 |
| Site photo, une photo | 97 | 100 | 79 | 100 |
| Galerie Jardins des châteaux de la Loire | 81 | 100 | 79 | 100 |

Le 79 du site photo vient d'un cookie posé par le serveur d'images de Pexels.

## Ce qui n'est pas encore mesuré

Recherches et pages semaine par semaine, part hors marque, état d'indexation suivi chaque nuit,
visites du site d'auteur, Bing par site : objet du lot 2. Volumes de recherche : aucun outil.
Données de vitesse réelles : trafic trop faible.
