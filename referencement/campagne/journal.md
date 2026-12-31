# Journal de la campagne

Entrées datées, ajoutées en fin de fichier ; on ne modifie jamais une entrée passée (on la
corrige par une entrée nouvelle).

## 2026-12-05 — Ouverture de la campagne

- Mission de Karl : construire une campagne de référencement durable, multi-agents,
  transmissible. Première phase en lecture seule.
- Quatre audits menés par des agents Claude : technique (Sonnet), mesures et anomalies (Opus),
  sémantique, concurrence et ancrage local (Opus), éditorial (Opus). Constats repris dans
  `reference.md` et `missions.md`.
- Constat : ni GPT-6.2, ni Codex, ni Vikunja, Beads, QMD ou LangMem ne sont joignables depuis
  la session ; le référentiel « Documentation SEO IA 2026 v1.1 » est introuvable dans les
  dépôts. Rôles tenus par des agents Claude ; mémoire de la campagne en Git.
- Erreur corrigée le même jour : la chute du site photo avait été rapprochée de la mise à jour
  générale de Google du 10 novembre ; Search Console la date du 7 novembre, trois jours avant.

## 2026-12-05 — Rubrique « Mes photos utilisées dans le monde »

- 73 parutions sur 35 photos (paquet du registre S36 de Karl), 60 médias, 15 pays ; en ligne
  après accord de Karl (pull request 163). Sites « en ligne » semés au large au lieu d'un cercle
  (« effet auréole » écarté par Karl ; pull request 164).

## 2026-12-05 — Diagnostic Search Console

- Relevé fait par ChatGPT sur l'ordinateur de Karl (PDF de 42 pages, hors dépôt). Établi :
  aucune action manuelle, aucun problème de sécurité, aucune demande de suppression, aucun
  problème d'hôte ; pages « peuvent être indexées » au test en ligne. Index des deux sites : de
  1 456 pages indexées le 6 novembre à 946 le 7 ; 674 pages « Explorée, actuellement non
  indexée » au 30 novembre, dont l'accueil du site photo. Aucun plan du site envoyé. 9 liens
  externes, tous vers l'accueil de karlforterre.fr.
- Décision de Karl : resserrer (lot 12), envoyer les plans du site, enrichir galeries et séries.

## 2026-12-05 — Lot 12 et plans du site

- Lot 12 en ligne (pull request 165) : 149 photos proposées aux moteurs, 447 pages de photo,
  plan du site de 681 adresses ; ligne « Reprise par… » sur les pages de photo du registre.
- Codex, sur l'ordinateur de Karl, a envoyé les deux plans du site dans Search Console :
  « Opération effectuée », 681 et 26 pages découvertes. La photo 39423921 reste « Explorée,
  actuellement non indexée » (dernière exploration le 25 octobre) ; test en ligne : la page peut
  être indexée. Bing non lu (connexion requise).

## 2026-12-05 — Décisions de Karl sur les lots 0, 2 et 3

- Lot 0 : mémoire de la campagne dans ce dossier.
- Lot 2 : garder les recherches, alerte de chute (ticket GitHub, donc courriel), Bing séparé par
  site, compteur GoatCounter sur karlforterre.fr.
- Lot 3 : à montrer avant mise en ligne (captures avant et après des couleurs).

## 2026-12-31 — Demandes d'indexation et premier relevé des assistants IA

- Mission de Karl (30 décembre) : évaluer le référencement du site photo dans Google et chez les
  assistants IA. Chiffres et limites dans `reference.md`, « Relevé du 31 décembre 2026 ».
- GPT, sur l'ordinateur de Karl, a demandé l'indexation de huit pages du site photo dans Search
  Console : accueil, galeries, Niort, Chausey, photos utilisées, éclipse, Villandry, Niort sous le
  givre. Huit demandes acceptées ; ce n'est pas encore une indexation.
- Premier relevé des assistants : sept réponses obtenues sur douze (Copilot et une partie de
  Perplexity exigent une connexion). Aucune ne cite le site photo ; karlforterre.fr est cité trois
  fois, pour la question sur le nom, et les photos de Karl sur Pexels une fois.
- Rectification : le compte rendu de GPT disait d'abord la propriété inaccessible ; c'était une erreur.
- Les quatre pages demandées qui n'étaient pas suivies rejoignent l'inspection de chaque nuit
  (ligne `inspecter` de `vitrine/site.ini`) : douze pages au lieu de huit.
- La page « Utilisées dans des projets » a changé le même jour, après la demande (huit usages au
  lieu de cinq, pull request 191) : comparer la date de lecture par Google à la mise en ligne, le
  31 décembre vers 18 h 45 UTC, pour savoir quelle version il a vue.
