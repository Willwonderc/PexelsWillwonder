#!/usr/bin/env python3
"""Programme de session du 5 décembre 2026, gardé pour mémoire et pour la prochaine mise à jour : avant de le relancer, adapter
ICI (dossier de travail : classeur.json, palettes.json), PAQUET (le paquet de Karl, extrait) et les tables NOUVELLES et PHOTOS.

Reconstruit vitrine/rubrique-monde/donnees/rubrique-monde.json (et complète travail-par-parution.csv,
controle/comptes-attendus.json) à partir de la version du dépôt (HEAD), du classeur de suivi S36 de Karl
(feuille « Usages confirmés », exportée dans classeur.json) et des tables ci-dessous.
Les 23 parutions déjà publiées ne sont pas touchées. Usage : python3 -I generer.py"""
import csv, io, json, subprocess, unicodedata
from urllib.parse import urlparse

ICI = '/tmp/claude-0/-home-user/c775d684-1951-583e-9bfb-20f24539f2e0/scratchpad/usages/'
DEPOT = '/home/user/PexelsWillwonder/'
RUB = DEPOT + 'vitrine/rubrique-monde/'
DATE = '5 décembre 2026'
PAQUET = '/tmp/claude-0/-home-user/c775d684-1951-583e-9bfb-20f24539f2e0/scratchpad/zip-usages/extrait/'
MOIS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre']


def date_fr(iso):
    if not iso:
        return ''
    a, m, j = (int(x) for x in iso[:10].split('-'))
    return f"{'1er' if j == 1 else j} {MOIS[m - 1]} {a}"


def depot(chemin):
    return subprocess.run(['git', '-C', DEPOT, 'show', 'HEAD:' + chemin], capture_output=True, check=True).stdout.decode('utf-8')


FR = (46.6, 2.4)
LIEUX = {  # clé -> (nom, lat, lon, indice, pays)
    'fr-echos': ('France', *FR, 'site francophone consacré à la politique, à la société et aux régions, domaine .fr', 'France'),
    'fr-biograpex': ('France', *FR, 'site francophone, domaine .fr', 'France'),
    'fr-myblox': ('France', *FR, '« site français de guides pratiques » (registre)', 'France'),
    'fr-psy': ('France', *FR, 'annuaire des villes françaises, en français', 'France'),
    'fr-nr': ('France', *FR, 'article en français sur les prévisions de Météo-France (supposé)', 'France'),
    'belgique': ('Belgique', 50.6, 4.6, '« site belge néerlandophone » (registre)', 'Belgique'),
    'angouleme': ('Angoulême', 45.648, 0.156, 'annonces de studios à Angoulême (registre)', 'France'),
    'alpes-maritimes': ('Alpes-Maritimes', 43.93, 7.2, '« site et webradio d’information locale des Alpes-Maritimes » (registre)', 'France'),
    'malaga': ('Málaga', 36.72, -4.42, '« site d’actualité consacré à Málaga et à sa province » (registre)', 'Espagne'),
    'slovenie': ('Slovénie', 46.12, 14.82, 'domaine .si seul (supposé)', 'Slovénie'),
    'lansingerland': ('Lansingerland', 51.99, 4.50, '« portail néerlandais de proximité » de Lansingerland (registre)', 'Pays-Bas'),
    'pologne': ('Pologne', 52.0, 19.4, '« site polonais d’actualité générale » (registre)', 'Pologne'),
    'italie-vivi': ('Italie', 42.8, 12.6, '« site italien » (registre)', 'Italie'),
    'italie-exotica': ('Italie', 42.8, 12.6, '« site italien » (registre)', 'Italie'),
    'indonesie': ('Indonésie', -2.5, 118.0, '« média indonésien » (registre)', 'Indonésie'),
    'nganjuk': ('Nganjuk, Java', -7.60, 111.90, '« entreprise indonésienne établie à Nganjuk, sur l’île de Java » (registre)', 'Indonésie'),
    'chypre': ('Chypre', 35.0, 33.2, '« ferme chypriote » (registre)', 'Chypre'),
    'surrey': ('Surrey', 51.25, -0.42, '« magazine et éditeur britannique, notamment pour le Surrey » (registre)', 'Royaume-Uni'),
    'portugal': ('Portugal', 39.6, -8.0, '« site portugais » (registre)', 'Portugal'),
    'canada': ('Canada', 45.4, -75.7, '« organisateur canadien » (registre) ; ville non établie, point posé sur la capitale', 'Canada'),
    'varsovie': ('Varsovie', 52.23, 21.01, '« site polonais d’information et de guides sur Varsovie » (registre)', 'Pologne'),
    'allemagne': ('Allemagne', 51.2, 10.4, '« site allemand » (registre)', 'Allemagne'),
}
# Villes et régions déjà en place dans le script (version du 28 novembre), reprises dans les données.
VILLES_EXISTANTES = {'Dallas, Texas': 'États-Unis', 'Vexin, Oise': 'France', 'Deux-Sèvres': 'France', 'La Rochelle': 'France'}
# Position de l'étiquette de chaque pays sur le globe de l'index.
POSITIONS = {
    'France': [46.6, 2.4], 'Espagne': [40.2, -3.7], 'Lituanie': [55.2, 23.9], 'États-Unis': [32.78, -96.8], 'Brésil': [-14.2, -51.9],
    'Belgique': [50.6, 4.6], 'Pays-Bas': [51.99, 4.50], 'Royaume-Uni': [51.25, -0.42], 'Allemagne': [51.2, 10.4],
    'Pologne': [52.0, 19.4], 'Italie': [42.8, 12.6], 'Slovénie': [46.12, 14.82], 'Portugal': [39.6, -8.0],
    'Chypre': [35.0, 33.2], 'Canada': [45.4, -75.7], 'Indonésie': [-2.5, 118.0],
}

# id -> (support, lieu, langue, lien, texte retouché ou None)
G = 'Guide touristique'
TBM = ('Média local', 'alpes-maritimes', 'fr', 'Lire l’article de TBM06', None)
AIRBNB = ('Plateforme d’hébergement', 'angouleme', 'fr', 'Voir l’annonce sur Airbnb',
          'Airbnb est une plateforme d’annonces d’hébergement, utilisée ici par des hôtes de studios à Angoulême. Photo de la Cité internationale de la bande dessinée dans la galerie de l’annonce d’un studio à Angoulême.')
NOUVELLES = {
    'USE-024': (G, None, 'en', 'Lire le guide de Loire Valley Guide', None),
    'USE-025': (G, None, 'en', 'Lire le guide de Loire Valley Guide', None),
    'USE-026': (G, None, 'en', 'Lire le guide de France Travel', None),
    'USE-027': ('Site d’information', 'fr-echos', 'fr', 'Lire l’article d’Échos Tricolores',
                'Site numérique francophone consacré à la politique, à la société et aux régions. Photo d’un bâtiment historique d’Évron en couverture d’un article sur le nettoyage de façades à Château-Gontier.'),
    'USE-028': ('Site d’information', 'belgique', 'nl', 'Lire l’article d’OpenNieuws',
                'Site belge néerlandophone qui associe articles d’actualité et espace de discussion ; il présente ici une synthèse avec ses sources. La photo du train en noir et blanc, prise à Poitiers, illustre en tête un article sur un accident ferroviaire à Eindhoven.'),
    'USE-029': AIRBNB, 'USE-030': AIRBNB,
    'USE-031': TBM, 'USE-032': TBM, 'USE-046': TBM, 'USE-055': TBM, 'USE-057': TBM, 'USE-058': TBM, 'USE-059': TBM, 'USE-074': TBM,
    'USE-033': ('Presse locale', 'malaga', 'es', 'Lire l’article d’El Diario de Málaga', None),
    'USE-034': ('Annuaire et magazine', None, 'fr', 'Lire le guide d’Aire naturelle de camping', None),
    'USE-035': ('Site marchand', None, 'en', 'Lire l’article de Solar Post Cap Lights', None),
    'USE-036': ('Site de guides', None, 'fr', 'Lire l’article de Biograpex',
                'Site francophone d’articles et de guides sur le jardin. Photo d’une maison couverte de végétation en tête d’un article présentant un site maison et jardin.'),
    'USE-037': (G, None, 'en', 'Lire le guide de SpainBeat', None),
    'USE-038': ('Site de jardinage', None, 'en', 'Lire le guide de YardUtopia', None),
    'USE-039': (G, None, 'fr', 'Lire le guide de SkyLand', None),
    'USE-041': ('Portail local', 'lansingerland', 'nl', 'Voir l’annonce d’In Lansingerland', None),
    'USE-042': ('Guide de voyage', None, 'en', 'Lire l’article d’HimalayanCrest', None),
    'USE-043': ('Site de guides', 'fr-myblox', 'fr', 'Lire l’article de MyBlox',
                'Site français de guides pratiques pour sorties, parcs de loisirs et voyages. Article sur les transports vers le Futuroscope, illustré avec la vue de la gare et d’une rue de Poitiers.'),
    'USE-044': (G, None, 'en', 'Lire le guide de MontSaintMichel.com',
                'Guide touristique indépendant et multilingue consacré au Mont-Saint-Michel, à sa baie et aux destinations voisines. Guide consacré à Granville et aux îles Chausey, illustrant le phare de la Grande Île vu de la mer.'),
    'USE-045': ('Site d’information', 'pologne', 'pl', 'Lire l’article de Wiadomości PRO',
                'Site polonais d’actualité générale. Article sur la nomination du dirigeant du projet Port Polska, illustré par un train en noir et blanc.'),
    'USE-047': ('Site culturel', 'italie-vivi', 'it', 'Lire l’article de ViVi Green Art', None),
    'USE-048': ('Média économique', 'indonesie', 'id', 'Lire l’article de MocoDigital', None),
    'USE-049': (G, None, 'fr', 'Lire le guide d’Hôtels Bruxelles', None),
    'USE-050': ('Entreprise', None, 'en', 'Lire l’article d’Animal Passport', None),
    'USE-051': ('Site de jardinage', 'italie-exotica', 'it', 'Lire l’article d’EXOTICA', None),
    'USE-052': ('Entreprise', 'nganjuk', 'id', 'Voir la page de PT. GKU', None),
    'USE-053': ('Ferme', 'chypre', 'en', 'Lire l’article de Mavronero',
                'Ferme chypriote dont le site présente notamment ses observations et son suivi de la biodiversité. Article sur le suivi acoustique des moineaux, illustré par trois photos, dont celle-ci, placée au centre.'),
    'USE-054': ('Annuaire', 'fr-psy', 'fr', 'Voir la page de Ton Soutien Psy', None),
    'USE-056': ('Magazine local', 'surrey', 'en', 'Lire l’article de VantagePoint Magazine', None),
    'USE-060': ('Entreprise', 'portugal', 'pt', 'Voir la page de Técnico Esquentador', None),
    'USE-061': (G, None, 'fr', 'Lire le guide de Monuvista', None),
    'USE-066': (G, None, 'fr', 'Lire le guide de Monuvista', None),
    'USE-062': ('Annuaire de musées', None, 'de', 'Voir la page de MuseumsAtlas', None),
    'USE-063': ('Guide de campings', None, 'en', 'Voir la fiche de Campervan Atlas', None),
    'USE-064': ('Guide de voyage', None, 'fr', 'Lire le guide de Vivre en Géorgie', None),
    'USE-065': ('Guide de voyage', None, 'fr', 'Lire le guide de Vivre en Tunisie', None),
    'USE-067': ('Magazine en ligne', None, 'fr', 'Lire l’article de NR Magazine', None),
    'USE-068': ('Guide en ligne', None, 'en', 'Lire le guide de Canine Mobility Guide', None),
    'USE-069': ('Organisateur de voyages', 'canada', 'en', 'Voir le voyage de See Sight Tours', None),
    'USE-070': ('Organisateur de voyages', 'canada', 'en', 'Voir le voyage de See Sight Tours', None),
    'USE-071': ('Site d’information', 'varsovie', 'pl', 'Lire l’article de Warszawa z bliska', None),
    'USE-072': ('Site d’information', 'varsovie', 'pl', 'Lire l’article de Warszawa z bliska', None),
    'USE-073': ('Presse économique', 'allemagne', 'de', 'Lire l’article de Finanz-Echo', None),
}

NIORT = ('Niort', 46.323, -0.464)
VILLANDRY = ('Villandry', 47.34, 0.514)
T = 'titre de la photo'
# photo -> (titre court, nom du lieu, lat, lon, indice) ; None : lieu non indiqué
PHOTOS = {
    '39423921': ('Irun', 'Irun', 43.338, -1.789, T),
    '39423920': ('Irun', 'Irun', 43.338, -1.789, T),
    '12076681': ('Angoulême', 'Angoulême', 45.655, 0.151, T),
    '40014637': ('Bilbao', 'Bilbao', 43.268, -2.934, T),
    '40274380': ('Évron', 'Évron', 48.157, -0.403, T),
    '38279684': ('Niort', *NIORT, 'texte de la photo sur le site : « la Sèvre niortaise, à Niort »'),
    '40970962': ('Niort', *NIORT, T),
    '40949842': ('Niort', *NIORT, T),
    '40060773': ('Salies-de-Béarn', 'Salies-de-Béarn', 43.474, -0.924, T),
    '40189676': ('Bordeaux', 'Bordeaux', 44.845, -0.576, T),
    '34894970': ('Chausey', 'Chausey', 48.870, -1.822, T),
    '39228275': ('Près de Pau', 'Près de Pau', 43.30, -0.37, T),
    '38694052': ('Villandry', *VILLANDRY, T),
    '38694056': ('Villandry', *VILLANDRY, T),
    '38694051': ('Villandry', *VILLANDRY, T),
    '39517000': ('Saint-Jacques-de-Compostelle', 'Saint-Jacques-de-Compostelle', 42.881, -8.545, T),
    '39228699': ('Gijón', 'Gijón', 43.525, -5.615, T),
    '13041935': ('Longemer', 'Longemer, Vosges', 48.068, 6.948, T),
    '39296054': ('Le border collie', 'Pyrénées', 42.95, -0.35, 'texte de la photo sur le site : « photographié dans les Pyrénées » ; point approximatif'),
    '35039650': ('Le sapin de Noël', None),
    '34793920': ('Le moineau', None),
}
TITRES_SURCHARGE = {}  # photo -> titre court de remplacement, si l'affiche déborde


def courbe(s):
    return s.replace("'", '’')


def cle_tri(nom):
    n = nom
    for article in ('Les ', 'La ', 'Le ', 'L’'):
        if n.startswith(article):
            n = n[len(article):]
            break
    return ''.join(c for c in unicodedata.normalize('NFD', n.lower()) if unicodedata.category(c) != 'Mn')


def main():
    ancien = json.loads(depot('vitrine/rubrique-monde/donnees/rubrique-monde.json'))
    cl = json.load(open(ICI + 'classeur.json'))
    export = json.load(open(PAQUET + 'donnees/export-site-par-photo.json'))
    dates = {u['id']: u.get('date_publication_affichee') for p in export['photos'] for u in p['usages']}
    assert {u['id'] for p in export['photos'] for u in p['usages']} == {r[0] for r in cl['Usages confirmés'][1:]}
    lignes = [dict(zip(cl['Usages confirmés'][0], r)) for r in cl['Usages confirmés'][1:]]
    deja = {u['id'] for p in ancien['photos'] for u in p['usages']}
    attendues = {x['Référence'] for x in lignes} - deja
    assert attendues == set(NOUVELLES), (attendues ^ set(NOUVELLES))
    fiches = json.load(open(DEPOT + 'vitrine/donnees/fiches.json'))
    titres = {r[0]: r[1] for r in csv.reader(open(DEPOT + 'vitrine/donnees/textes-fr.csv', encoding='utf-8-sig', newline='')) if r}
    palettes = json.load(open(ICI + 'palettes.json'))
    palettes.update(json.load(open(ICI + 'palettes-surcharge.json')))

    photos = {p['id']: p for p in ancien['photos']}
    ordre = [p['id'] for p in ancien['photos']]
    travail = []
    for x in lignes:
        ref, pid = x['Référence'], x['Photo']
        if ref in deja:
            continue
        support, lieu, langue, lien, texte = NOUVELLES[ref]
        if pid not in photos:
            d = PHOTOS[pid]
            f = fiches[pid]
            origine = ({'nom': 'France, lieu non indiqué', 'lat': 46.6, 'lon': 2.4, 'indice': 'la page de la photo ne donne pas de lieu', 'inconnu': True}
                       if d[1] is None else {'nom': d[1], 'lat': d[2], 'lon': d[3], 'indice': d[4]})
            photos[pid] = {
                'id': pid, 'libelle': courbe(titres[pid]), 'titre': TITRES_SURCHARGE.get(pid, d[0]),
                'ratio': round(int(f['largeur']) / int(f['hauteur']), 4),
                'vignette': f'https://images.pexels.com/photos/{pid}/pexels-photo-{pid}.jpeg?auto=compress&cs=tinysrgb&w=600',
                'grande': f'https://images.pexels.com/photos/{pid}/pexels-photo-{pid}.jpeg?auto=compress&cs=tinysrgb&w=1300',
                'pexels': f'https://www.pexels.com/photo/{pid}/', 'site': f'https://photos.karlforterre.fr/photo/{pid}/',
                'origine': origine, 'palette': palettes[pid], 'usages': []}
            ordre.append(pid)
        hote = urlparse(x['Page']).netloc
        hote = hote[4:] if hote.startswith('www.') else hote
        retouche = texte is not None
        texte = texte or (x['Présentation'].strip() + ' ' + x['Contexte'].strip())
        assert "'" not in texte and "'" not in lien, ref
        L = LIEUX[lieu] if lieu else None
        photos[pid]['usages'].append({
            'id': ref, 'nom': x['Site'].strip(), 'support': support, 'texte': texte, 'titre': x['Titre'].strip(), 'date': date_fr(dates.get(ref)),
            'url': x['Page'].strip(), 'hote': hote, 'lien': lien,
            'lieu': {'nom': L[0], 'lat': L[1], 'lon': L[2], 'indice': L[3]} if L else None, 'raconte': None, 'langue': langue})
        travail.append({
            'parution': ref, 'photo_pexels': pid, 'titre_photo': photos[pid]['libelle'], 'media': x['Site'].strip(), 'lien': x['Page'].strip(),
            'verifie': f"statut confirmé, tiers (classeur de suivi S36 du 5 décembre 2026, feuille « Usages confirmés ») ; première observation {x['Première observation']} ; session {x['Session']}",
            'suppose': ('lieu du média : ' + (f"{L[4]} ({L[3]})" if L else 'non établi : « en ligne »') + ' ; crédit : ' + x['Crédit'].strip()
                        + (' ; texte de la notice retouché (voir A-VERIFIER.md)' if retouche else '') + (f" ; date affichée par la page : {dates[ref]} (non vérifiée indépendamment)" if dates.get(ref) else ' ; date de l’article non relevée')),
            'source': f"Classeur de suivi S36, référence {ref} ; dossier de preuves {x['Dossier de preuves']} (chez Karl)"
                      + (f" ; {x['Lien avec autres cas'].split(';')[0].strip()}" if x['Lien avec autres cas'] and ref not in ('USE-029', 'USE-030') else '')})

    rang = {pid: i for i, pid in enumerate(ordre)}
    liste = sorted(photos.values(), key=lambda p: (-len(p['usages']), rang[p['id']]))

    villes = dict(VILLES_EXISTANTES)
    for L in LIEUX.values():
        if L[0] != L[4]:
            villes[L[0]] = L[4]
    usages = [(u, p) for p in liste for u in p['usages']]
    pays = sorted({villes.get(u['lieu']['nom'], u['lieu']['nom']) for u, _ in usages if u['lieu']})
    assert set(pays) <= set(POSITIONS), set(pays) - set(POSITIONS)
    medias = {}
    for u, p in usages:
        m = medias.setdefault(u['nom'], {'nom': u['nom'], 'support': u['support'], 'parutions': []})
        assert m['support'] == u['support'], u['nom']
        m['parutions'].append({'usage': u['id'], 'photo': p['id']})
    repertoire = sorted(medias.values(), key=lambda m: cle_tri(m['nom']))
    for m in repertoire:
        m['parutions'].sort(key=lambda q: q['usage'])
        m['lettre'] = cle_tri(m['nom'])[0].upper()

    sortie = {
        '_note': 'Rubrique « Mes photos utilisées dans le monde », version 4A, mise à jour du 5 décembre 2026. Parutions confirmées (tiers) du registre de '
                 'traçabilité de Karl, session S36 (paquet du 5 décembre 2026), regroupées par photo Pexels. Lieux des médias et titres courts : voir A-VERIFIER.md. '
                 '« villes » rattache un lieu à son pays ; « positions_pays » place l’étiquette de chaque pays sur le globe. Les images sont servies par Pexels.',
        'date': DATE, 'total': len(usages), 'pays': pays, 'en_ligne': sum(1 for u, _ in usages if not u['lieu']),
        'villes': dict(sorted(villes.items())), 'positions_pays': {k: POSITIONS[k] for k in pays},
        'repertoire': repertoire, 'photos': liste}
    open(RUB + 'donnees/rubrique-monde.json', 'w', encoding='utf-8').write(json.dumps(sortie, ensure_ascii=False, indent=1))

    # travail-par-parution.csv : les lignes du dépôt, puis les nouvelles
    base = depot('vitrine/rubrique-monde/donnees/travail-par-parution.csv')
    tampon = io.StringIO(newline='')
    w = csv.DictWriter(tampon, fieldnames=['parution', 'photo_pexels', 'titre_photo', 'media', 'lien', 'verifie', 'suppose', 'source'], lineterminator='\n')
    for t in travail:
        w.writerow(t)
    open(RUB + 'donnees/travail-par-parution.csv', 'w', encoding='utf-8', newline='').write(base + ('' if base.endswith('\n') else '\n') + tampon.getvalue())

    json.dump({'photos': {p['id']: len(p['usages']) for p in liste}, 'total': len(usages), 'medias': len(repertoire)},
              open(RUB + 'controle/comptes-attendus.json', 'w'), indent=1)
    print(f"{len(liste)} photos, {len(usages)} parutions, {len(repertoire)} médias, {len(pays)} pays, {sortie['en_ligne']} en ligne")
    print('pays :', ', '.join(pays))
    print('médias en ligne :', len({u['nom'] for u, _ in usages if not u['lieu']}))
    print('ordre :', ' '.join(f"{p['id']}({len(p['usages'])})" for p in liste))


main()
