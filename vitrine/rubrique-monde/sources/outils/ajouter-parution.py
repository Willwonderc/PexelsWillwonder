#!/usr/bin/env python3
"""Programme de session : ajoute à la rubrique « Mes photos utilisées dans le monde » une ou plusieurs
parutions trouvées une par une (lien envoyé par Karl). Il remplace, pour ces ajouts, les programmes
datés des grandes mises à jour.

Usage, depuis la racine du dépôt (Pillow requis pour la palette d'une photo nouvelle) :
    python3 -I vitrine/rubrique-monde/sources/outils/ajouter-parution.py <ajout.json>

<ajout.json> : {"date": "27 décembre 2026", "source": "lien envoyé par Karl le 27 décembre 2026",
  "villes": {lieu: pays, s'il en faut un nouveau},
  "photos": {numéro: {"titre": titre court, "origine": lieu de prise de vue, "image": fichier local}},  (photos nouvelles)
  "usages": {numéro de photo: [notices au format de donnees/rubrique-monde.json, sans numéro USE]}}

Donne à chaque parution le numéro USE suivant, contrôle les données et n'écrit rien en cas d'écart,
puis recalcule répertoire, totaux et comptes attendus. Aucune parution en ligne n'est modifiée."""
import csv, importlib.util, io, json, sys
from pathlib import Path
from urllib.parse import urlparse

ICI = Path(__file__).resolve().parent
DEPOT = ICI.parents[3]
RUB = DEPOT / 'vitrine' / 'rubrique-monde'
CHAMPS = ['id', 'nom', 'support', 'texte', 'titre', 'date', 'url', 'hote', 'lien', 'lieu', 'raconte', 'langue']


def module(nom):
    spec = importlib.util.spec_from_file_location(nom.replace('-', '_'), ICI / f'{nom}.py')
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main(chemin):
    maj = module('mise-a-jour-2026-12-22')
    courbe, cle_tri = maj.courbe, maj.cle_tri
    ajout = json.loads(Path(chemin).read_text(encoding='utf-8'))
    donnees = RUB / 'donnees' / 'rubrique-monde.json'
    d = json.loads(donnees.read_text(encoding='utf-8'))
    fiches = json.loads((DEPOT / 'vitrine' / 'donnees' / 'fiches.json').read_text(encoding='utf-8'))
    titres = {r[0]: r[1] for r in csv.reader(open(DEPOT / 'vitrine' / 'donnees' / 'textes-fr.csv', encoding='utf-8-sig', newline='')) if r}
    photos = {p['id']: p for p in d['photos']}
    ordre = list(photos)
    vus = {(u['url'], p['id']) for p in d['photos'] for u in p['usages']}
    numero = max(int(u['id'].split('-')[1]) for p in d['photos'] for u in p['usages'])
    ecarts, travail = [], []

    for pid, usages in ajout['usages'].items():
        if pid not in photos:
            f, neuve = fiches.get(pid), ajout.get('photos', {}).get(pid)
            if not f or not neuve:
                ecarts.append(f'{pid} : photo inconnue du site, ou sans titre court ni lieu'); continue
            image = f'https://images.pexels.com/photos/{pid}/pexels-photo-{pid}.jpeg?auto=compress&cs=tinysrgb&w='
            photos[pid] = {'id': pid, 'libelle': courbe(titres.get(pid)), 'titre': courbe(neuve['titre']),
                           'ratio': round(int(f['largeur']) / int(f['hauteur']), 4), 'vignette': image + '600', 'grande': image + '1300',
                           'pexels': f'https://www.pexels.com/photo/{pid}/', 'site': f'https://photos.karlforterre.fr/photo/{pid}/',
                           'origine': neuve['origine'], 'palette': module('palette').palette(neuve['image']), 'usages': []}
            ordre.append(pid)
        for u in usages:
            numero += 1
            u = {**u, 'id': f'USE-{numero:03d}', 'hote': urlparse(u['url']).netloc.removeprefix('www.')}
            manque = [c for c in CHAMPS if c not in u]
            if manque: ecarts.append(f"{u['url']} : champs absents {manque}"); continue
            if (u['url'], pid) in vus: ecarts.append(f"{u['url']} : parution déjà dans la rubrique")
            if not u['url'].startswith('https://'): ecarts.append(f"adresse {u['url']}")
            vus.add((u['url'], pid))
            u = {c: courbe(u[c]) if c in ('nom', 'support', 'texte', 'titre', 'lien') else u[c] for c in CHAMPS}
            photos[pid]['usages'].append(u)
            L = u['lieu']
            travail.append({
                'parution': u['id'], 'photo_pexels': pid, 'titre_photo': photos[pid]['libelle'], 'media': u['nom'], 'lien': u['url'],
                'verifie': f"usage confirmé, tiers ({ajout['source']})",
                'suppose': 'lieu du média : ' + (f"{L['nom']} ({'déduit : ' if L.get('suppose') else ''}{L['indice']})" if L else 'non établi : « en ligne »')
                           + ('' if u['date'] else ' ; date de parution non affichée'),
                'source': 'Page lue en session, crédit de Karl Forterre affiché'})

    rang = {pid: i for i, pid in enumerate(ordre)}
    liste = sorted(photos.values(), key=lambda p: (-len(p['usages']), rang[p['id']]))
    usages = [(u, p) for p in liste for u in p['usages']]
    villes = dict(sorted({**d['villes'], **ajout.get('villes', {})}.items()))
    pays = sorted({villes.get(u['lieu']['nom'], u['lieu']['nom']) for u, _ in usages if u['lieu']})
    ecarts += [f'pays sans étiquette (positions_pays) : {x}' for x in pays if x not in d['positions_pays']]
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

    d.update(date=ajout['date'], total=len(usages), pays=pays, en_ligne=sum(not u['lieu'] for u, _ in usages), villes=villes,
             positions_pays={k: d['positions_pays'][k] for k in pays}, repertoire=repertoire, photos=liste)
    d['_note'] = d['_note'].split(' Dernier ajout')[0] + f" Dernier ajout le {ajout['date']} (ajouter-parution.py)."
    donnees.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf-8')
    csv_ = RUB / 'donnees' / 'travail-par-parution.csv'
    base = open(csv_, encoding='utf-8', newline='').read()  # fins de ligne gardées
    fin = '\r\n' if '\r\n' in base else '\n'
    tampon = io.StringIO(newline='')
    csv.DictWriter(tampon, fieldnames=list(travail[0]), lineterminator=fin).writerows(travail)
    with open(csv_, 'w', encoding='utf-8', newline='') as f:
        f.write(base + ('' if base.endswith('\n') else fin) + tampon.getvalue())
    json.dump({'photos': {p['id']: len(p['usages']) for p in liste}, 'total': len(usages), 'medias': len(repertoire)},
              open(RUB / 'controle' / 'comptes-attendus.json', 'w'), indent=1)
    print(', '.join(t['parution'] for t in travail), f': {len(liste)} photos, {len(usages)} parutions, {len(repertoire)} médias, {len(pays)} pays')


if __name__ == '__main__':
    main(sys.argv[1])
