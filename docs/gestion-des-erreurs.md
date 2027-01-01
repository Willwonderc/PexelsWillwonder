# Que faire quand une alerte arrive

Le site photo, le site d'auteur et leurs tâches tournent seuls, et envoient parfois une
alerte par courriel. La plupart ne demandent rien. Pour chacune, ce document dit ce
qu'elle veut dire et ce qu'il faut faire. Les sessions Claude le tiennent à jour.

## Trois règles

1. **Ne jamais coller un mot de passe, une clé ou un jeton dans une conversation**, même
   avec Claude. Un jeton se colle seulement dans GitHub (Settings → Secrets) ou dans
   Telepex.
2. **Une alerte isolée se règle souvent seule** : chaque tâche repasse le lendemain, ou
   le jour même. Si elle revient deux jours de suite, l'envoyer à une session Claude, avec
   une capture d'écran ou le lien du courriel.
3. **Dans Search Console, ne cliquer sur « Valider la correction » qu'après une
   correction.**

## Point au 2 novembre 2026

- **Search Console, « Explorée, actuellement non indexée »** : ce n'est pas une erreur
  (voir plus bas). Sur les pages anglaises du site photo, 389 photos portaient encore leur
  titre français. Le 2 novembre, 346 ont reçu un titre anglais ; les 43 autres ont un titre
  qui se lit dans toutes les langues (« Sushi », « Pizza », un nom de lieu). Des pages plus
  distinctes ont plus de chances d'entrer dans Google.
- **« Champ copyrightNotice manquant »** : il ne manquait que sur la page « Utilisées dans
  des projets », dans ses trois langues. Il y est depuis le 2 novembre, et toutes les
  images décrites du site ont désormais cette mention. La correction est en ligne quelques
  minutes après son enregistrement sur `main` : la valider alors dans Search Console (voir
  plus bas).
- **Jetons GitHub (courriels des 23 et 24 octobre)** : rien ne s'est arrêté. Telepex a
  envoyé son relevé le 2 novembre au matin, et la tâche « Jeton Instagram » a réussi le
  26 octobre. Le jeton expiré n'était donc ni celui de Telepex ni celui de la tâche
  Instagram. Pour tout autre jeton, comme « Claude », regarder sa dernière utilisation
  (voir « GitHub »).

## Google Search Console (et Bing Webmaster Tools)

| Message | Ce que cela veut dire | Que faire |
|---|---|---|
| « Explorée, actuellement non indexée » | Google a lu la page, mais ne l'a pas mise (pour l'instant) dans ses résultats. C'est son choix, fréquent pour un site jeune dont beaucoup de pages se ressemblent : une par photo, en trois langues. | Rien, et ne pas lancer de validation. Pour une page importante seulement (accueil, galeries) : **Inspection de l'URL** → **Demander une indexation**. Google limite ces demandes à quelques-unes par jour. |
| « Détectée, actuellement non indexée » | Google connaît l'adresse, mais ne l'a pas encore lue. | Rien : attendre. |
| « Page avec redirection », « Autre page avec balise canonique correcte », « Exclue par la balise noindex » | C'est normal : ce sont d'anciennes adresses qui renvoient ailleurs, des variantes d'une même page, ou le tableau de bord, caché exprès. | Rien. |
| « Introuvable (404) » | L'adresse n'existe plus : une ancienne adresse ou une photo retirée. | Rien, sauf si la page est récente ou importante : alors, une capture à une session. |
| Courriel « Échec de certaines corrections pour Indexation des pages » | Une validation lancée sur « Explorée, actuellement non indexée » ne peut pas réussir tant que Google choisit de ne pas indexer ces pages. Rien n'est cassé. | Rien. Ne pas relancer la validation. |
| Courriel « Données structurées … problèmes non critiques » (par exemple « Champ "copyrightNotice" manquant ») | C'est une suggestion, pas une erreur : la page s'affiche quand même dans Google. | Une capture à une session, qui ajoute le champ. Une fois la correction en ligne : **Améliorations** → le rapport concerné → **Valider la correction**. |
| « Problèmes critiques » dans les données structurées | Plus rare : une information obligatoire manque. | Une capture à une session. |
| Bing : « Your site does not have a sitemap or we are not aware of it » | Bing n'a pas encore pris en compte le plan du site, même si le fichier `robots.txt` le déclare. | Une fois, à la main : dans Bing Webmaster Tools, choisir le site → **Sitemaps** → **Submit sitemap** → `https://photos.karlforterre.fr/sitemap.xml` (pour le site d'auteur : `https://karlforterre.fr/sitemap.xml`). Aucune tâche ne le fait à votre place. |

## Alerte de référencement

Depuis décembre 2026, la tâche Site vérifie chaque nuit que Google garde les deux sites. Quand
quelque chose change, elle ouvre un **ticket** (une *issue*) dans le dépôt PexelsWillwonder,
avec l'étiquette `alerte-referencement`, et GitHub vous l'envoie par courriel. Le ticket dit ce
qui se passe et quoi faire. Une alerte ne part qu'une fois, la nuit du changement : rien ne se
répète chaque nuit. Le 7 novembre 2026, Google avait cessé d'indexer le site photo, et on ne
l'avait vu que trois semaines plus tard : ces tickets sont là pour le voir en un ou deux jours.

| Ticket | Ce que cela veut dire | Que faire |
|---|---|---|
| « Alerte référencement : Google n'indexe plus https://… » | Une des douze pages surveillées (accueils, galeries, mémoire…) n'est plus dans l'index de Google : elle ne peut plus apparaître dans ses résultats. Souvent passager. | Cliquer, dans le ticket, sur « Ouvrir l'inspection de cette page dans Search Console ». Pour l'accueil, les galeries ou le mémoire : **Demander une indexation** (Google en accepte quelques-unes par jour). Si plusieurs pages tombent la même nuit, ou si le ticket est encore ouvert une semaine plus tard : le confier à une session Claude, avec une capture d'écran de l'inspection. |
| « Alerte référencement : photos.karlforterre.fr a disparu de Google » (ou karlforterre.fr) | De toute une semaine, aucune page du site n'est apparue dans la recherche web de Google, alors qu'elles y apparaissaient chaque semaine. | Ne rien changer au site. Dans Search Console : **Indexation** → **Pages**, et une capture d'écran. Puis le ticket et la capture à une session Claude. Ne pas lancer de validation. |
| « Bonne nouvelle : … » | La page, ou le site, est revenu dans Google. Le ticket d'alerte se ferme tout seul, avec ce message. | Rien. |

Bon à savoir :

- **Pour recevoir les courriels**, une fois : sur la page du dépôt PexelsWillwonder, bouton
  **Watch** en haut → **All Activity** (ou **Custom** → **Issues**) ; et dans GitHub → photo de
  profil → **Settings** → **Notifications**, rubrique « Watching » : case **Email** cochée.
- Les pages surveillées se voient chaque nuit dans le tableau de bord, rubrique « Moteurs de
  recherche » : https://photos.karlforterre.fr/tableau-de-bord/#moteurs. La liste se change à la
  ligne `inspecter` de `vitrine/site.ini` (une session Claude peut le faire).
- Un site disparu ne se voit qu'une fois sa semaine finie et comptée par Google, soit une
  dizaine de jours au plus ; une page surveillée, dès la nuit suivante : c'est la première
  alerte à prendre au sérieux.
- Fermer soi-même un ticket (**Close issue**) ne change rien à la surveillance : si le même
  problème revient plus tard, un nouveau ticket s'ouvre.
- Tous les tickets : dépôt → **Issues** → étiquette `alerte-referencement`.
- Si la tâche n'a pas pu ouvrir le ticket (panne de GitHub), elle réessaie la nuit suivante.

## GitHub

| Message | Ce que cela veut dire | Que faire |
|---|---|---|
| Courriel « Run failed », croix rouge dans **Actions** | Une tâche automatique a échoué. Site photo : « Site » chaque nuit, « Photo du jour », « Jeton Instagram » le lundi. Site d'auteur : « Pages en anglais et en chinois », « Darshan ». | Une fois : rien, elle repasse. Deux fois de suite : ouvrir la tâche (lien du courriel), puis l'étape en rouge. Pour la photo du jour, le tableau « En cas de croix rouge » de `reseaux/README.md` (partie 5.9) donne la cause. Sinon, envoyer le lien à une session. |
| « Your fine-grained personal access token is about to expire » ou « has expired » | Un jeton, c'est-à-dire une clé d'accès à GitHub, arrive à échéance. Son nom figure dans le courriel. | Ouvrir GitHub → photo de profil → **Settings** → **Developer settings** → **Personal access tokens** → **Fine-grained tokens**. Chaque jeton y montre son nom, son échéance et sa dernière utilisation (*Last used*). S'il ne sert plus : le laisser expirer, puis le supprimer (**Delete**). S'il sert encore : l'ouvrir, puis **Regenerate token** (ou en créer un nouveau, avec les mêmes droits) ; choisir une nouvelle échéance, puis coller la nouvelle valeur là où il sert (ci-dessous). |
| « Scheduled workflows disabled » | GitHub arrête les tâches planifiées d'un dépôt public resté 60 jours sans activité. Les relevés de Telepex l'évitent. | **Actions** → la tâche → **Enable workflow**. |

Où sert chaque jeton connu :

- **« Jeton Instagram »** : secret `JETON_GITHUB` du dépôt PexelsWillwonder. Il permet de
  renouveler le jeton Instagram chaque lundi. Le mode d'emploi conseille de le créer sans
  échéance (*No expiration*) : un courriel d'échéance à son nom veut dire qu'il en a une,
  et il faut alors le refaire avant la date. Pour le remplacer : dépôt → **Settings** → **Secrets and variables** →
  **Actions** → `JETON_GITHUB` → **Update secret** (pas à pas : `reseaux/README.md`, 5.7).
- **Le jeton de Telepex** : rangé dans le trousseau du Mac, par les réglages de Telepex,
  qui prévient un mois avant son échéance.
- **Tout autre jeton** (par exemple « Claude ») : regarder sa dernière utilisation. Si
  aucune tâche n'échoue après son échéance, il ne servait plus.

## Photo du jour (Bluesky, Mastodon, Instagram)

| Message | Ce que cela veut dire | Que faire |
|---|---|---|
| Pas de photo ce matin | GitHub lance ses tâches avec des heures de retard (jusqu'à 16 heures en décembre 2026) ; chacun des quatre passages du jour publie ce qui manque. | Attendre le soir. Toujours rien le lendemain : voir la croix rouge ci-dessus. |
| Un réseau sans publication plusieurs jours, sans croix rouge | Des passages arrivés trop tard ont pu être abandonnés (c'est ce qui a rendu Mastodon muet du 9 au 14 décembre 2026, corrigé le 16). | Demander un point de veille à une session : elle lit le journal des passages et trouve la cause. |
| Instagram, « code 190 » (*Session has expired*) | Le jeton Instagram a expiré, parce que la tâche « Jeton Instagram » a échoué. | Refaire le jeton : `reseaux/README.md`, étape 5.6. |

## Wikipédia et Commons

| Ce qui arrive | Ce que cela veut dire | Que faire |
|---|---|---|
| Une photo retirée d'un article (notification « modification annulée », ou contrôle de la semaine) | Un autre contributeur a fait un autre choix. | Ne **jamais** la remettre : ce serait une guerre d'édition. Lire la raison dans l'historique de l'article, puis prévenir une session, qui la note « Refusée » dans le suivi. Pour en parler : un message poli sur la page de discussion de l'article, comme pour l'hôtel de ville de Niort. |
| Un message sur votre page de discussion | Un contributeur vous écrit. | Le lire et répondre poliment, en signant `~~~~`. Une session peut préparer la réponse. |
| Un courriel de l'équipe VRT, ou un `{{Permission pending}}` qui dure | Commons attend la confirmation de votre autorisation pour des photos déjà sur Pexels. Sans elle, le fichier peut être supprimé au bout d'environ un mois. | Envoyer le courriel qu'une session prépare et place en tête du suivi (« Vos photos dans Wikipédia »), avec le bouton Copier. Des liens directs seulement : coller soi-même le texte dans un nouveau courriel, jamais un brouillon préparé par une session avec l'outil Gmail ni un lien copié depuis un courriel reçu, qui deviennent des redirections Google que l'équipe refuse (14 décembre 2026). Méthode : `docs/wiki-route.md`, « Autorisations de Commons ». |
| « No permission since » sur un fichier (notification de Commons) | Un contributeur a trouvé la photo sur Pexels sans autorisation enregistrée : le fichier peut être supprimé au bout de sept jours. Arrivé le 11 décembre 2026 pour cinq fichiers. | Vite : remplacer le marquage par `{{subst:PP}}` (une session donne le texte à coller), puis envoyer le courriel d'autorisation qu'elle prépare. |
| « Deletion request » (demande de suppression) sur Commons | Quelqu'un propose d'effacer un fichier, souvent pour une question de droits (œuvre ou bâtiment récent en France). | Pas de panique : la discussion dure au moins une semaine. Envoyer le lien à une session, qui prépare une réponse. |
| L'article a perdu tout son texte après votre modification | Une case de partie a été collée dans l'éditeur de la page entière. | **Historique** de l'article → **annuler** sur votre modification → publier. C'est arrivé le 28 octobre 2026 sur « Moyemont », rétabli en une modification. |
| Wikipédia refuse d'enregistrer | Un filtre a bloqué la modification, par exemple pour un lien interdit. | Ne pas insister : envoyer une capture à une session. |

## Pexels, Telepex et tableau de bord

| Ce qui arrive | Ce que cela veut dire | Que faire |
|---|---|---|
| « Refusée » dans Telepex ou dans la fiche de suivi | La modération de Pexels n'a pas mis la photo en avant. Elle est bien publiée. | Rien. |
| Telepex signale un envoi échoué | Pas de réseau, ou jeton expiré. | Telepex réessaie au relevé suivant. Si son jeton a expiré : voir « GitHub ». |
| Une rubrique du tableau de bord signale un accès manquant (Google, Bing, GoatCounter) | Un secret manque ou a expiré. Le site se construit quand même. | Une capture à une session : elle explique pas à pas comment refaire l'accès. |

## À qui s'adresser

Ouvrez une session Claude Code sur claude.ai/code, dans les dépôts du site, et donnez-lui
la capture d'écran ou le lien de l'alerte, avec ce document. Elle répond pas à pas. Elle
ne demande jamais de mot de passe ni de jeton.
