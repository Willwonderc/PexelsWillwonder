#!/usr/bin/env python3
"""Programme de session : ajoute à la rubrique « Mes photos utilisées dans le monde » les 41
parutions des sessions S56 à S61 du registre de Karl (USE-128 à USE-168), préparées par ALFRED au
format de la rubrique (photos_nouvelles, usages_a_ajouter, villes_a_ajouter).

Karl en a écarté trois (ECARTEES) : 38 parutions entrent.

Usage, depuis la racine du dépôt :
    python3 -I vitrine/rubrique-monde/sources/outils/mise-a-jour-2026-12-22.py <ajout.json>

Contrôle les données contre celles du dépôt (photo publiée, titre français, format, doublons,
adresses, pays), n'écrit rien en cas d'écart, puis recalcule répertoire, totaux et comptes attendus,
comme mise-a-jour-par-lots.py. Aucune parution en ligne n'est modifiée."""
import csv, io, json, sys, unicodedata
from pathlib import Path
from urllib.parse import urlparse

DEPOT = Path(__file__).resolve().parents[4]
RUB = DEPOT / 'vitrine' / 'rubrique-monde'
DATE = '22 décembre 2026'

# Écartées par Karl le 23 décembre 2026 : LineCoaching place le portrait de la photo 38536477 à côté
# de témoignages de perte de poids qui ne sont pas ceux de la personne photographiée.
ECARTEES = {'USE-144', 'USE-145', 'USE-146'}

# Titres relevés sur les pages le 22 décembre 2026, à la place des libellés du registre. Mapcarta,
# btobjob, This Is Vegan et Monumentum refusent les robots : leurs libellés restent ceux du registre.
TITRES = {
    'USE-134': 'Noce de béryl : 23 ans de mariage, pourquoi ce nom un peu étrange',
    'USE-135': 'Noce d’émeraude : 40 ans de mariage, idées et symbolique',
    'USE-136': 'Alliances et bijoux de mariage dans les Hautes-Pyrénées',
    'USE-137': 'Cadeau femme 20 ans luxe : 12 idées de grande maison',
    'USE-138': 'Tous les comparateurs du réseau',
    'USE-139': 'Articles marchés publics et droit public',
    'USE-140': 'Jeu de piste à Niort',
    'USE-141': 'Mon chien a des vers : que faire dans les prochaines 24 heures ?',
    'USE-142': 'Pourquoi votre chien mange-t-il de l’herbe et faut-il l’en empêcher ?',
    'USE-143': 'Recrutement BTP : maçons, électriciens, soudeurs en CDI ou régie',
    'USE-151': 'Un serrurier disponible maintenant à Grand Paris',
    'USE-152': 'O que significa quando um pássaro entra na sua casa? Entenda a possível mensagem espiritual',
    'USE-153': 'Quiz: Co wiesz o ptakach? Te fakty mogą cię zaskoczyć',
    'USE-154': 'Myszołów nie mógł wzbić się w powietrze. Powód był rozbrajający',
}
# Lieu raconté (étiquette de plus sur le globe) : gardé seulement s'il ajoute un lieu au voyage de la
# photo. Répéter la ville de la prise de vue (Cognac cinq fois, Niort, Poitiers) ou celle d'une fiche
# d'annuaire (Toulouse, Civray-de-Touraine) couvrait le globe d'étiquettes, jusqu'en dehors.
RACONTES = {'USE-159'}
# Notice précisée d'après la page (le registre disait « Site de services »).
TEXTES = {'USE-143': 'Site de recrutement du bâtiment. Le portrait illustre la rubrique des avis ; la personne photographiée n’en est pas présentée ici comme l’auteur.'}


def courbe(s):
    return (s or '').replace("'", '’').strip()


def cle_tri(nom):
    n = nom
    for article in ('Les ', 'La ', 'Le ', 'L’'):
        if n.startswith(article):
            n = n[len(article):]
            break
    return ''.join(c for c in unicodedata.normalize('NFD', n.lower()) if unicodedata.category(c) != 'Mn')


def main(chemin):
    ajout = json.loads(Path(chemin).read_text(encoding='utf-8'))
    ancien = json.loads((RUB / 'donnees' / 'rubrique-monde.json').read_text(encoding='utf-8'))
    fiches = json.loads((DEPOT / 'vitrine' / 'donnees' / 'fiches.json').read_text(encoding='utf-8'))
    titres = {r[0]: r[1] for r in csv.reader(open(DEPOT / 'vitrine' / 'donnees' / 'textes-fr.csv', encoding='utf-8-sig', newline='')) if r}
    avant = {u['id']: json.dumps(u, ensure_ascii=False) for p in ancien['photos'] for u in p['usages']}
    photos = {p['id']: p for p in ancien['photos']}
    ordre = [p['id'] for p in ancien['photos']]
    ajout['usages_a_ajouter'] = {p: g for p, l in ajout['usages_a_ajouter'].items() if (g := [u for u in l if u['id'] not in ECARTEES])}
    ajout['photos_nouvelles'] = [p for p in ajout['photos_nouvelles'] if p['id'] in ajout['usages_a_ajouter']]
    ecarts, travail, vus = [], [], {(u['url'], p['id']) for p in ancien['photos'] for u in p['usages']}

    for p in ajout['photos_nouvelles']:
        pid, f = p['id'], fiches.get(p['id'])
        if pid in photos or not f:
            ecarts.append(f'{pid} : photo déjà en ligne ou inconnue du site'); continue
        if courbe(titres.get(pid)) != courbe(p['libelle']):
            ecarts.append(f"{pid} : titre « {p['libelle']} », le site dit « {titres.get(pid)} »")
        ratio = round(int(f['largeur']) / int(f['hauteur']), 4)
        if abs(ratio - p['ratio']) > .002:
            ecarts.append(f"{pid} : format {p['ratio']}, le site dit {ratio}")
        photos[pid] = {**p, 'libelle': courbe(p['libelle']), 'ratio': ratio, 'usages': []}
        ordre.append(pid)
    for pid, usages in ajout['usages_a_ajouter'].items():
        for u in usages:
            u = {**u, 'titre': TITRES.get(u['id'], u['titre']), 'texte': TEXTES.get(u['id'], u['texte']),
                 'raconte': u['raconte'] if u['id'] in RACONTES else None}
            hote = urlparse(u['url']).netloc.removeprefix('www.')
            if u['id'] in avant or u['id'] in {t['parution'] for t in travail}: ecarts.append(f"{u['id']} : numéro déjà pris")
            if (u['url'], pid) in vus: ecarts.append(f"{u['id']} : même page et même photo qu'une autre parution")
            if hote != u['hote'] or not u['url'].startswith('https://'): ecarts.append(f"{u['id']} : adresse {u['url']}")
            vus.add((u['url'], pid))
            photos[pid]['usages'].append({**u, **{c: courbe(u[c]) for c in ('nom', 'support', 'texte', 'titre', 'lien')}})
            L = u['lieu']
            travail.append({
                'parution': u['id'], 'photo_pexels': pid, 'titre_photo': photos[pid]['libelle'], 'media': u['nom'], 'lien': u['url'],
                'verifie': 'usage confirmé, tiers (registre de Karl, sessions S56 à S61, transmis par ALFRED le 22 décembre 2026)',
                'suppose': 'lieu du média : ' + (f"{L['nom']} ({L['indice']})" if L else 'non établi : « en ligne »')
                           + ('' if u['date'] else ' ; date de parution non affichée'),
                'source': f"Registre de Karl, référence {u['id']} (preuves chez Karl)"})

    villes = dict(sorted({**ancien['villes'], **ajout['villes_a_ajouter']}.items()))
    rang = {pid: i for i, pid in enumerate(ordre)}
    liste = sorted(photos.values(), key=lambda p: (-len(p['usages']), rang[p['id']]))
    usages = [(u, p) for p in liste for u in p['usages']]
    pays = sorted({villes.get(u['lieu']['nom'], u['lieu']['nom']) for u, _ in usages if u['lieu']})
    ecarts += [f'pays sans étiquette : {x}' for x in pays if x not in ancien['positions_pays']]
    ecarts += [f'parution en ligne modifiée : {i}' for i, j in avant.items() if j not in {json.dumps(u, ensure_ascii=False) for u, _ in usages if u['id'] == i}]
    medias = {}
    for u, p in usages:
        m = medias.setdefault(u['nom'], {'nom': u['nom'], 'support': u['support'], 'parutions': []})
        if m['support'] != u['support']: ecarts.append(f"{u['nom']} : « {m['support']} » et « {u['support']} »")
        m['parutions'].append({'usage': u['id'], 'photo': p['id']})
    if ecarts:
        sys.exit('Rien n’est écrit. Écarts :\n- ' + '\n- '.join(ecarts))
    repertoire = sorted(medias.values(), key=lambda m: cle_tri(m['nom']))
    for m in repertoire:
        m['parutions'].sort(key=lambda q: q['usage'])
        m['lettre'] = cle_tri(m['nom'])[0].upper()

    note = ancien['_note'].replace('mise à jour du 10 décembre 2026', f'mise à jour du {DATE}').replace(
        ', regroupées par photo Pexels', ', puis sessions S56 à S61 (22 décembre 2026), regroupées par photo Pexels')
    sortie = {'_note': note, 'date': DATE, 'total': len(usages), 'pays': pays, 'en_ligne': sum(1 for u, _ in usages if not u['lieu']),
              'villes': villes, 'positions_pays': {k: ancien['positions_pays'][k] for k in pays}, 'repertoire': repertoire, 'photos': liste}
    (RUB / 'donnees' / 'rubrique-monde.json').write_text(json.dumps(sortie, ensure_ascii=False, indent=1), encoding='utf-8')
    csv_ = RUB / 'donnees' / 'travail-par-parution.csv'
    base = open(csv_, encoding='utf-8', newline='').read()  # fins de ligne gardées
    fin = '\r\n' if '\r\n' in base else '\n'
    tampon = io.StringIO(newline='')
    csv.DictWriter(tampon, fieldnames=list(travail[0]), lineterminator=fin).writerows(sorted(travail, key=lambda t: t['parution']))
    with open(csv_, 'w', encoding='utf-8', newline='') as f:
        f.write(base + ('' if base.endswith('\n') else fin) + tampon.getvalue())
    json.dump({'photos': {p['id']: len(p['usages']) for p in liste}, 'total': len(usages), 'medias': len(repertoire)},
              open(RUB / 'controle' / 'comptes-attendus.json', 'w'), indent=1)
    print(f"{len(travail)} parutions ajoutées ; {len(liste)} photos, {len(usages)} parutions, {len(repertoire)} médias, {len(pays)} pays, {sortie['en_ligne']} en ligne")


if __name__ == '__main__':
    main(sys.argv[1])
