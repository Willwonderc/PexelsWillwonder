# Registre des missions

Une fiche par mission. Champs : objectif ; réalisée par ; vérifiée par ; entrées ; périmètre et
permissions ; livrables ; critères d'acceptation ; état ; reprise. Une mission qui modifie un
site passe par une pull request montrée à Karl. Deux missions ouvertes ne partagent jamais un
fichier.

## Terminées

- **SEO-A01 — Audit technique** (Sonnet ; vérifié par la direction). Lecture seule des deux sites
  en ligne. Livré : 50 constats avec preuve, scores Lighthouse (voir `reference.md`). Terminée le
  5 décembre.
- **SEO-A02 — État de référence et anomalies** (Opus). Livré : séries hebdomadaires, anomalie Bing
  (établie : pas de séparation des sites), chute du site photo (probable, puis établie par SEO-K01).
  Terminée le 5 décembre.
- **SEO-B01 — Carte sémantique, concurrence, ancrage local** (Opus). 48 recherches observées le
  5 décembre (moteur non nommé, localisé aux États-Unis ; aucun volume). Huit grappes de sujets ;
  pistes d'autorité ; ancrage local sans fiche d'établissement. Terminée le 5 décembre.
- **SEO-C01 — État des lieux éditorial** (Opus). Dix manques avec preuve, 46 titres et descriptions
  proposés, calendrier éditorial, neuf questions à Karl. Terminée le 5 décembre.
- **SEO-K01 — Relevé Search Console** (ChatGPT sur l'ordinateur de Karl ; vérifié par la direction).
  Sept vérifications, en lecture seule. Terminée le 5 décembre.
- **SEO-F01 — Rubrique des usages** (direction). 73 parutions, 35 photos ; en ligne le 5 décembre
  (pull requests 163 et 164).
- **SEO-D03 — Retour du site photo dans Google, étape 1** (direction ; décision de Karl). Lot 12 en
  ligne le 5 décembre (pull request 165) ; plans du site envoyés par Codex (SEO-K02).
- **SEO-K03 — Demander l'indexation de huit pages du site photo** (GPT sur l'ordinateur de Karl).
  Huit demandes acceptées le 31 décembre. Suite : lire l'état de ces pages, inspectées chaque nuit.

## En cours

- **SEO-G01 — Premier relevé des assistants IA** (GPT sur l'ordinateur de Karl ; noté par la
  direction). Trois des sept questions de `../README.md`, partie 5, posées le 31 décembre à ChatGPT
  et Gemini, une à Perplexity. Reprise : Copilot (trois questions) et Perplexity (Villandry, Niort),
  qui exigent une connexion de Karl ; les quatre autres questions ; si possible, ChatGPT sans la
  mémoire du compte.

- **SEO-C05a — Textes des douze galeries de lieu** (Opus ; vérifiés par la direction, puis Karl).
  Entrées : photos de chaque galerie, leurs titres, textes, séries, parutions, Wikipédia. Périmètre :
  `vitrine/galeries.ini`, champs `texte_fr`, `texte_en`, `texte_zh` de pays-basque, bilbao,
  asturies, galice, chemin-saint-jacques, pyrenees, bordeaux, val-de-loire, charente, paris,
  normandie-bretagne, vosges-lorraine-alsace ; avec le titre de page « <lieu> : photos libres de
  droits ». Critères : première phrase de 160 caractères au plus qui nomme le lieu, pas de moule
  commun, aucun fait inventé, ligne éditoriale respectée. Reprise : textes de travail hors dépôt ;
  les reprendre depuis les règles de cette fiche si perdus.
- **SEO-A03 — Lot 2, mesure et alerte** (Opus ; vérifié par la direction). Périmètre :
  `vitrine/build.py`, `vitrine/site.ini`, `.github/workflows/site.yml`, `releves/README.md`,
  `docs/gestion-des-erreurs.md`, `vitrine/statique/tableau.*`. Livrables : recherches et pages
  gardées par semaine, part hors marque, Bing par site, inspection quotidienne de huit adresses,
  tickets GitHub sur transition, visites de karlforterre.fr séparées. Critères : construction sans
  secret ; aucune alerte la première nuit ni deux nuits de suite pour le même état.
- **SEO-A04 — Compteur sur karlforterre.fr et lot 3** (Sonnet ; vérifié par Opus puis Karl). Dépôt
  karlforterre.fr. Compteur GoatCounter aux chemins préfixés par l'hôte (validé) ; lot 3 :
  contrastes, nom du lien du logo du mémoire, repère principal et lien d'évitement, titres,
  données de l'auteur, titres des chapitres ; captures avant et après pour Karl.

## Proposées ou en attente

- **SEO-C05b — Textes des galeries de thème** (27 textes au même moule). Après validation de C05a.
- **SEO-C06 — Récits des six séries sans récit.** Attend les souvenirs de Karl.
- **SEO-C02 — L'accueil de karlforterre.fr avec les mots de Karl** (lot 4). Attend ses réponses :
  citation de l'accueil, À propos, livres, couvertures.
- **SEO-C03 — Titres et textes du site photo** (lot 5, reste) et ligne éditoriale (« ma fiancée »,
  « photographe français »). Attend ses réponses.
- **SEO-A06 — PDF du mémoire pour Google Scholar** (lot 7). Attend son choix avec ou sans les
  entretiens ; puis dépôt sur DUMAS par Karl.
- **SEO-C04 — Une page par livre** (lot 8). Attend le scénario et ses textes.
- **SEO-A05 — Section Photographie lisible sans script** (lot 6). Après le lot 3.
- **SEO-A07 — Vitesse** (lot 9). Trois mesures d'abord.
- **SEO-D02 — Rythme** (lot 10) : bilan mensuel le 5 par une tâche programmée. Après le lot 2.
- **SEO-B02 — Liens venus de sites connus** : messages à la Ville de Niort, à l'office de tourisme
  et au parc du Marais poitevin, préparés en session et envoyés par Karl. Attend son accord.
- **SEO-D04 — Resserrer le plan du site** (864 adresses au 30 décembre). Seulement après avoir mesuré
  l'effet des demandes d'indexation. Attend l'accord de Karl.

## Abandonnées

- **SEO-X01 — Textes des 634 photos restantes pour l'indexation.** Abandonnée le 5 décembre : Google
  a écarté des pages nombreuses et semblables ; un texte ne se justifie que pour une photo qui a
  une histoire.
