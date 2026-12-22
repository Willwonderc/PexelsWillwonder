---
name: point-de-veille
description: >-
  Fait le point de veille : contrôle, en lecture seule, la bonne santé de tout ce qui
  tourne seul ou attend Karl (photos dans Wikipédia et autorisations de Commons, photo du
  jour sur chaque réseau, tâches GitHub et pull requests des deux dépôts, sites en ligne),
  puis analyse les tendances des statistiques (Pexels, visites du site, moteurs de
  recherche, réseaux, Wikipédia). À employer dès que Karl demande un point, un contrôle,
  une veille, « est-ce que tout va bien », l'état de ses photos dans Wikipédia ou de ses
  autorisations Commons, même si le mot « skill » n'est pas prononcé.
argument-hint: "[rien pour tout, ou un domaine : wiki, réseaux, github, sites, statistiques]"
---

# Point de veille

Demande de Karl, 16 décembre 2026 : formaliser le point de contrôle qui vérifie la bonne
présence et la santé des publications Wikipédia et du reste, avec une analyse des
tendances statistiques. Le premier point (16 décembre) a trouvé deux choses qu'aucune
alerte ne signalait : quatre fichiers Commons sans dossier d'autorisation, à une semaine de
leur suppression possible, et Mastodon muet six jours de suite alors que ses tâches
étaient « réussies ». C'est ce que ce point doit attraper.

## Règles

- **Lecture seule.** Ne rien modifier sur Commons ni sur Wikipédia, n'envoyer aucun
  courriel, ne rien publier, ne relancer aucune tâche. Ce qui demande une action se
  prépare (texte, correctif proposé) et se soumet à Karl.
- Jamais : collecter quoi que ce soit sur pexels.com ; lancer `--envoyer-indexnow`,
  `--renouveler-jeton` ou un `--enregistrer-*` de `build.py` ; lancer
  `reseaux/photo_du_jour.py` sans `--essai` ; retirer une ligne de `vitrine/wikipedia.csv`
  (une photo retirée d'un article se signale seulement à Karl).
- Wikimédia : une page toutes les 8 à 15 secondes, par `index.php` (pages et
  `action=raw`) ; l'API répond souvent « too many requests » depuis les machines partagées
  des sessions. Voir `docs/wiki-route.md`, « Bonnes manières ».
- Des faits vérifiés ; une hypothèse se dit « à vérifier ». Aucun nom de personne privée
  dans ce qui est poussé sur le dépôt public.

## 1. Wikipédia et Commons

1. `python3 docs/wiki-suivi/veille_commons.py` (sept minutes environ pour 36 fichiers) :
   fichiers menacés, en attente d'autorisation, avec leur dossier, et chaque placement de
   `vitrine/wikipedia.csv` comparé aux articles qui affichent vraiment la photo.
2. Pages de discussion de Karl : Commons (`User_talk:Karl_Forterre`), Wikipédia en
   français (`Discussion_utilisateur:Karl_Forterre`) et en anglais (`User_talk:…`), par
   `action=raw` ; une réponse 404 veut dire qu'aucune page n'existe, donc aucun message.
3. Messagerie de Karl, si l'outil Gmail est là : réponses de permissions-fr@wikimedia.org,
   courriels envoyés (liens directs, aucun `google.com/url`).
4. Délais à rappeler : « Permission pending » trente jours après la date de sa catégorie ;
   « No permission since » sept jours ; une demande de suppression dure au moins une
   semaine. Comparer avec `docs/wiki-suivi/a-faire.md`, section 5.
5. Un courriel à l'équipe VRT est nécessaire : le préparer selon la méthode de
   `docs/wiki-route.md` (« Autorisations de Commons ») et le placer dans le
   tableau de suivi (artefact « Vos photos dans Wikipédia », carte de la zone « faire », champ
   `copie` ; `docs/wiki-route.md`, « Le tableau de suivi »). Jamais de brouillon
   avec l'outil Gmail : il change les liens en redirections Google.

## 2. Photo du jour

1. `python3 releves/point_de_veille.py`, partie « Photo du jour » : publications de la
   semaine par réseau et jours manquants sur quatorze jours.
2. Un jour manque : lire le journal des passages de la tâche « Photo du jour » de ce
   jour-là (`gh api repos/Willwonderc/PexelsWillwonder/actions/runs`, puis `…/jobs/<id>/logs`).
   Chaque passage publie ce qui manque ce jour-là (Bluesky et Instagram dès 6 h 47 UTC,
   Mastodon dès 15 h 47) ; « trop tôt pour attendre » veut dire qu'il est arrivé trop tôt
   et qu'un passage suivant devait publier. Un jour où aucun passage n'est arrivé à temps :
   GitHub les a lancés trop tard (retards mesurés de 9 à 16 heures en décembre 2026).
   Une erreur d'un réseau : jeton expiré (Instagram : tâche « Jeton Instagram » du lundi),
   mot de passe d'application, API.

## 3. GitHub, dans les deux dépôts

- Dernier passage de chaque tâche et échecs récents ; tâches toujours actives (GitHub
  coupe les tâches programmées d'un dépôt public après soixante jours sans activité).
- Pull requests ouvertes (en attente de l'accord de Karl) et tickets ouverts (alertes de
  référencement de la tâche Site).

## 4. Sites

Code 200 et fraîcheur : https://photos.karlforterre.fr/, https://karlforterre.fr/ et `/en/`,
`https://photos.karlforterre.fr/apercu.json` (`mis_a_jour` du jour ou de la veille, lu par
la section Photographie de karlforterre.fr) et `/tableau-de-bord/compteur.json`.

## 5. Tendances

`python3 releves/point_de_veille.py` donne les chiffres, tirés des fichiers du dépôt (lire
ceux de `main`, à jour chaque nuit : `git fetch origin main`, puis `--racine` sur une copie
extraite par `git archive`). Les commenter en quelques phrases : ce qui monte, ce qui baisse
(vues et téléchargements Pexels par jour, la dernière semaine contre les quatre d'avant ;
photos retenues ; photos qui montent ; visites et clics vers Pexels ; impressions et clics
des moteurs, état « visible » ou non ; publications par réseau ; placements dans
Wikipédia), avec les causes que les faits appuient (nouvelles photos, saison, panne
trouvée plus haut) et ce qu'il faut surveiller. Le tableau de bord du site
(`/tableau-de-bord/`) garde les courbes : y renvoyer plutôt que les recopier.

## Compte rendu à Karl

En français, en le tutoyant, court, dans cet ordre :

1. **Ce qui va bien**, en une ou deux lignes.
2. **Ce qui demande ton action**, avec l'échéance et le texte prêt (courriel, consigne).
3. **Ce qui est en panne**, la cause trouvée et le correctif proposé (jamais appliqué sans
   son accord).
4. **Tendances**, l'analyse du point 5.

Lire d'abord les réponses de Karl dans le tableau de suivi (artefact « Vos photos dans
Wikipédia », collection `reponses`, outil `ArtifactData`). Noter ce qui a changé pour Wikipédia
dans ses cartes et dans `docs/wiki-suivi/a-faire.md` (section 5), sur la branche de la session,
en le disant.
Rien d'autre n'est écrit dans le dépôt sans que Karl le demande.
