#!/usr/bin/env python3
"""Programme de session : ajoute à la rubrique « Mes photos utilisées dans le monde » un lot des
52 parutions confirmées après la mise à jour du 5 décembre 2026 (USE-075 à USE-126, sessions S37
à S55 du registre de Karl), découpées en 10 lots à la demande de Karl (10 décembre 2026).

Usage, un lot à la fois, depuis la racine du dépôt :
    python3 -I vitrine/rubrique-monde/sources/outils/mise-a-jour-par-lots.py <classeur S55 .xlsx> <palettes.json> <lot>

Part de donnees/rubrique-monde.json tel qu'il est dans le dépôt (les lots déjà ajoutés compris),
y ajoute les parutions du lot, puis complète travail-par-parution.csv et
controle/comptes-attendus.json. Pour un nouveau lot : compléter NOUVELLES (chaque parution),
PHOTOS (chaque photo nouvelle) et, au besoin, LIEUX et POSITIONS. Le classeur n'a pas de date de
parution : les notices de ces lots restent sans date, faute de source (rien n'est inventé).
Nécessite openpyxl (programme de session, pas de la tâche de nuit)."""
import csv, io, json, sys, unicodedata
from pathlib import Path
from urllib.parse import urlparse

import openpyxl

DEPOT = Path(__file__).resolve().parents[4]
RUB = DEPOT / 'vitrine' / 'rubrique-monde'
DATE = '10 décembre 2026'

LOTS = {
    1: ['USE-075', 'USE-076', 'USE-077', 'USE-078', 'USE-079', 'USE-080'],
    2: ['USE-081', 'USE-082', 'USE-083', 'USE-084', 'USE-085', 'USE-086'],
    3: ['USE-087', 'USE-088', 'USE-089', 'USE-090', 'USE-091'],
    4: ['USE-092', 'USE-093', 'USE-094', 'USE-095', 'USE-096'],
    5: ['USE-097', 'USE-098', 'USE-099', 'USE-100', 'USE-101'],
    6: ['USE-102', 'USE-103', 'USE-104', 'USE-105', 'USE-106'],
    7: ['USE-107', 'USE-108', 'USE-109', 'USE-110', 'USE-111'],
    8: ['USE-112', 'USE-113', 'USE-114', 'USE-115', 'USE-116'],
    9: ['USE-117', 'USE-118', 'USE-119', 'USE-120', 'USE-121'],
    10: ['USE-122', 'USE-123', 'USE-124', 'USE-125', 'USE-126'],
}

FR = (46.6, 2.4)
# clé -> (nom, lat, lon, indice, pays), pour les médias dont le lieu est établi
LIEUX = {
    'fr-zaplo': ('France', *FR, '« collectif français » (registre)', 'France'),
    'belgique': ('Belgique', 50.6, 4.6, '« site belge néerlandophone » (registre)', 'Belgique'),
    # Lot 4
    'fr-echos': ('France', *FR, 'site francophone consacré à la politique, à la société et aux régions, domaine .fr', 'France'),
    'istanbul': ('Istanbul', 41.05, 28.99, '« site professionnel turc » (registre) ; Nişantaşı, quartier d’Istanbul, '
                 'dans le titre de la page', 'Turquie'),
    # Lots 5 à 10
    'fr-sudradio': ('France', *FR, '« station de radio française » (registre)', 'France'),
    'londres': ('Londres', 51.507, -0.128, '« site d’actualité anglophone centré sur Londres » (registre)', 'Royaume-Uni'),
    'alpes-maritimes': ('Alpes-Maritimes', 43.93, 7.2, '« site et webradio d’information locale des Alpes-Maritimes » (registre)', 'France'),
    'vendee': ('Vendée', 46.67, -1.3, '« site francophone consacré à la Vendée » (registre)', 'France'),
    'esp-fotomap': ('Espagne', 40.2, -3.6, '« site espagnol » de repérage de lieux (registre)', 'Espagne'),
    'esp-visita': ('Espagne', 40.2, -3.6, '« guide espagnol » des communes (registre)', 'Espagne'),
    'esp-ultimas': ('Espagne', 40.2, -3.6, '« site espagnol d’actualité générale » (registre)', 'Espagne'),
    'fr-tsp': ('France', *FR, 'annuaire des villes françaises, en français', 'France'),
}
# Position de l'étiquette des pays qui n'en ont pas encore sur le globe.
POSITIONS = {'Turquie': [39.0, 35.2]}

# id -> (support, lieu ou None pour « en ligne, lieu non établi », langue, libellé du lien, texte retouché ou None)
ARTIA = ('Site d’information', None, 'fr', 'Lire l’article d’Artia13', None)
VOLS = 'Comparateur de vols'
ZAPLO = ('Agence web', 'fr-zaplo', 'fr', 'Voir la page de Zaplo Studio', None)
OPEN = ('Site d’information', 'belgique', 'nl', 'Lire l’article d’OpenNieuws', None)
# Début de notice commun ; la fin dit la page et la photo.
VIA = ('Guide du patrimoine', None, 'fr', 'Voir la page de Via Nostalgia',
       'Service de découverte du patrimoine et des lieux historiques, appuyé sur des données ouvertes et Wikimedia Commons. ')
TSP = ('Annuaire', 'fr-tsp', 'fr', 'Voir la page de Ton Soutien Psy',
       'Annuaire en ligne référençant des psychologues conventionnés dans les villes françaises. ')
NOUVELLES = {
    # Lot 1
    'USE-075': (VOLS, None, 'en', 'Voir la page de FlightConnect', None),
    'USE-076': ARTIA, 'USE-077': ARTIA, 'USE-078': ARTIA,
    'USE-080': ARTIA[:4] + ('Site francophone d’actualité, d’analyses et d’informations régionales. Article sur le mentorat des jeunes, '
                            'illustré par une fontaine du monument dit « aux Girondins », à Bordeaux.',),
    'USE-079': (VOLS, None, 'en', 'Voir la page de Flight Deal Spot', None),
    # Lot 2
    'USE-081': ARTIA, 'USE-082': ARTIA, 'USE-083': ARTIA, 'USE-084': ARTIA, 'USE-085': ARTIA,
    'USE-086': ('Agence web', 'fr-zaplo', 'fr', 'Voir la page de Zaplo Studio',
                'Collectif français proposant des sites web, des outils IA et du référencement local. Page de services pour Angers, '
                'illustrée par une photo de l’église Notre-Dame-des-Victoires.'),
    # Lot 3
    'USE-087': ZAPLO,
    'USE-088': ZAPLO[:4] + ('Collectif français proposant des sites web, des outils IA et du référencement local. Page de services pour '
                            'les Deux-Sèvres, illustrée par les flèches de l’église Saint-André de Niort.',),
    'USE-089': ZAPLO,
    'USE-090': OPEN[:4] + ('Site belge néerlandophone combinant actualité et discussion. Article sur une interruption du trafic ferroviaire '
                           'entre la Belgique et les Pays-Bas, illustré par la photo d’un train en gare de Poitiers.',),
    'USE-091': OPEN[:4] + ('Site belge néerlandophone combinant actualité et discussion. Article sur une collision près du tunnel sous la '
                           'Manche, illustré par la même photo d’un train en gare de Poitiers, sans lien avec l’accident.',),
    # Lot 4 (médias déjà présents : mêmes support, lieu, langue et libellé que leurs notices existantes)
    'USE-092': ('Site d’information', 'fr-echos', 'fr', 'Lire l’article d’Échos Tricolores',
                'Site numérique francophone consacré à la politique, à la société et aux régions. Article sur une manifestation à '
                'Poitiers, illustré par la vue d’une rue de la ville, qui ne montre pas l’événement.'),
    'USE-093': ('Site marchand', None, 'en', 'Lire l’article de Solar Post Cap Lights',
                'Site marchand anglophone de lampes solaires pour poteaux, avec des guides et FAQ. Photo du reflet d’un lampadaire et de '
                'fleurs à Niort, dans un guide sur les lampes d’une même allée qui ne s’allument pas toutes.'),
    'USE-094': ('Guide de voyage', None, 'en', 'Voir la page de Yeppa',
                'Plateforme de voyage présentant des destinations et des idées de visite. Page sur la forêt domaniale de Villandry et '
                'les étangs de Guesnes, illustrée par une barque amarrée sur les berges, à Villandry.'),
    'USE-095': ('Cabinet médical', 'istanbul', 'tr', 'Lire l’article d’Ozan Gökuç',
                'Site professionnel d’un médecin turc, avec des informations sur les soins esthétiques. Article sur le prix d’un soin '
                'esthétique, illustré par le visage de la Melpomène d’Enrique Barros, à Bilbao.'),
    'USE-096': ('Guide touristique', None, 'fr', 'Lire le guide de Monuvista',
                'Guide touristique en ligne consacré aux monuments et voyages en France. Guide du château de Villandry, illustré par le '
                'carré de l’Amour passionné de ses jardins.'),
    # Lot 5
    'USE-097': ('Radio', 'fr-sudradio', 'fr', 'Lire l’article de Sud Radio',
                'Station de radio française d’information et de débat, qui publie aussi des articles sur son site. Bulletin météo '
                'national, illustré par la place de la Brèche, à Niort, sous la brume et le givre.'),
    'USE-098': ('Radio', 'fr-sudradio', 'fr', 'Lire l’article de Sud Radio',
                'Station de radio française d’information et de débat, qui publie aussi des articles sur son site. Autre bulletin '
                'météo national, illustré par la même photo de la place de la Brèche sous le givre.'),
    'USE-099': ('Site d’information', 'londres', 'en', 'Lire l’article de London Star',
                'Site d’actualité anglophone centré sur Londres. Article sur des perturbations ferroviaires entre Oxford et Londres, '
                'illustré par la photo d’un train en gare de Poitiers.'),
    'USE-100': ('Site de guides', None, 'fr', 'Lire l’article de Biograpex',
                'Site francophone d’articles et de guides sur le jardin. Article sur le prix des bovins, illustré par une vache '
                'charolaise près de Pau.'),
    'USE-101': ('Site de guides', None, 'fr', 'Lire l’article de Biograpex',
                'Site francophone d’articles et de guides sur le jardin. Article présentant un blog et une association d’écologie, '
                'illustré par les jardins du château de Villandry.'),
    # Lot 6
    'USE-102': ('Site marchand', None, 'en', 'Lire l’article de Solar Post Cap Lights',
                'Site marchand anglophone de lampes solaires pour poteaux, avec des guides et FAQ. Photo du reflet d’un lampadaire et de '
                'fleurs à Niort, dans un article sur une promotion de lampes solaires.'),
    'USE-103': ('Site marchand', None, 'en', 'Lire l’article de Solar Post Cap Lights',
                'Site marchand anglophone de lampes solaires pour poteaux, avec des guides et FAQ. Photo du reflet d’un lampadaire et de '
                'fleurs à Niort, dans un guide pour déneiger les lampes solaires.'),
    'USE-104': ('Guide en ligne', None, 'fr', 'Lire l’article d’Achat-gros.com',
                'Guide francophone de l’achat en gros et de la logistique. Article sur l’ouverture d’un entrepôt près de Strasbourg, '
                'illustré par la photo des anciens chais d’Angoulême, sans lien avec cet entrepôt.'),
    'USE-105': ('Site spécialisé', None, 'fr', 'Lire l’article de Lorrain Expo',
                'Site francophone consacré aux salons professionnels et aux stands d’exposition. Article sur des salons parisiens, '
                'illustré par une fontaine du monument dit « aux Girondins », à Bordeaux.'),
    'USE-106': ('Média local', 'alpes-maritimes', 'fr', 'Lire l’article de TBM06',
                'Site et webradio d’information locale des Alpes-Maritimes. Article sur des ateliers du plan de mobilité, avec la '
                'photographie de la mairie d’Irun comme illustration.'),
    # Lot 7
    'USE-107': ('Magazine en ligne', None, 'fr', 'Lire le guide de Sariano Coiffure',
                'Magazine francophone de guides sur les cheveux et la coiffure. Guide sur la coupe en dégradé pour homme, illustré par '
                'un portrait masculin.'),
    'USE-108': ('Média immobilier', None, 'fr', 'Lire l’article du Carnet Immo',
                'Site francophone de conseils sur l’achat, la vente et la location immobilière. Guide sur la révision des loyers de '
                'bureaux, illustré par une tour d’Isozaki Atea et l’arc du Zubizuri, à Bilbao.'),
    'USE-109': ('Magazine local', 'vendee', 'fr', 'Lire l’article de L’Écho de l’Hermine',
                'Site francophone consacré à la Vendée, aux escapades et à la vie quotidienne. Article sur le choix d’un notaire à '
                'La Roche-sur-Yon, illustré par une vue d’un parc de Niort.'),
    'USE-110': ('Guide de voyage', None, 'en', 'Lire le guide de NexaCurrent',
                'Site anglophone d’actualité et de guides de voyage. Guide sur un hôtel de Poitiers, illustré par la vue d’une rue de '
                'la ville.'),
    'USE-111': ('Site de jardinage', None, 'en', 'Lire l’article de Yard Utopia',
                'Site anglophone de conseils de jardinage et d’aménagement paysager. Article comparant les styles de jardins, illustré '
                'par une vue aérienne des parterres de Villandry.'),
    # Lot 8
    'USE-112': ('Guide touristique', None, 'en', 'Voir la page d’Atlas of Seasons',
                'Guide touristique anglophone : climat, destinations et informations pratiques. Fiche d’Irun, dont la galerie présente '
                'la photo de son hôtel de ville.'),
    'USE-113': ('Guide touristique', 'esp-fotomap', 'es', 'Voir la page de fotoMap',
                'Site espagnol de repérage de lieux à photographier et de découverte touristique. Galerie de la cathédrale '
                'Saint-Jacques de Bilbao, avec la photo de sa façade et de sa flèche.'),
    'USE-114': ('Guide de voyage', None, 'en', 'Voir la page de Yeppa',
                'Plateforme de voyage présentant des destinations et des idées de visite. Page sur Poitiers, dont la galerie présente '
                'la vue d’une rue de la ville.'),
    'USE-115': ('Guide touristique', 'esp-visita', 'es', 'Voir la page de Visitalugares',
                'Guide espagnol des communes et du patrimoine, illustré d’images sous licences libres. Galerie de photographies d’Irun, '
                'avec la façade de son hôtel de ville.'),
    'USE-116': ('Site cartographique', None, 'fr', 'Voir la page de Mapcarta',
                'Site de découverte géographique fondé sur des données ouvertes et des photographies de contributeurs. Fiche de '
                'l’hôtel de ville de Cognac, avec la photo reprise de Wikimedia Commons.'),
    # Lot 9
    'USE-117': ('Site de guides', None, 'fr', 'Lire le guide de Maison Motorisée',
                'Guide indépendant francophone sur les équipements de la maison, les volets et les automatismes. Guide de réparation '
                'des volets en bois, illustré par une vieille maison couverte de vigne vierge, à Salies-de-Béarn.'),
    'USE-118': ('Site d’information', 'esp-ultimas', 'es', 'Lire l’article d’Últimas Noticias de Hoy',
                'Site espagnol d’actualité générale. Article sur la sécurité ferroviaire en Espagne, illustré par la photo d’un train en '
                'gare de Poitiers, sans lien avec les incidents évoqués.'),
    'USE-119': VIA[:4] + (VIA[4] + 'Fiche de l’hôtel de ville de Bilbao, avec la photo de la statue de la Justice.',),
    'USE-120': VIA[:4] + (VIA[4] + 'Fiche de l’hôtel de ville de Bilbao, avec la photo de la statue de la Loi.',),
    'USE-121': VIA[:4] + (VIA[4] + 'Fiche de la cathédrale Saint-Jacques de Bilbao, avec la photo de sa façade et de sa flèche.',),
    # Lot 10
    'USE-122': VIA[:4] + (VIA[4] + 'Fiche de l’Universidad Laboral de Gijón, avec la photo de sa tour et de son église.',),
    'USE-123': TSP[:4] + (TSP[4] + 'La page de Limoges présente en couverture, comme « vue de Limoges », la photo des anciens chais '
                          'd’Angoulême.',),
    'USE-124': TSP[:4] + (TSP[4] + 'La page de Poitiers présente en couverture la vue d’une rue de la ville.',),
    'USE-125': TSP[:4] + (TSP[4] + 'La page de Niort présente dans son bandeau animé un banc dans un parc, en automne.',),
    'USE-126': TSP[:4] + (TSP[4] + 'La page de Limoges présente dans son bandeau animé, comme « vue de Limoges », la vue d’une rue '
                          'de Poitiers.',),
}
# Titre de page retouché : jamais le nom d'un particulier (règle du dépôt public).
# titre de page retouché -> (titre affiché, raison notée dans travail-par-parution.csv)
TITRES = {
    'USE-078': ('Trente ans après une disparition, l’enquête relancée à Laval en Mayenne',
                'titre de la page abrégé : nom d’un particulier retiré'),
    'USE-092': ('Poitiers sous tension',
                'titre de la page abrégé à la demande de Karl (21 décembre 2026)'),
}

# photo nouvelle dans la rubrique -> (titre court, nom du lieu, lat, lon, indice)
T = 'titre de la photo'
PHOTOS = {
    '39386271': ('Bordeaux', 'Bordeaux', 44.845, -0.576, T),
    # Lot 2
    '34894953': ('Chausey', 'Chausey', 48.870, -1.822, 'phare du Loup, aux îles Chausey (confirmé par Karl le 28 septembre 2026)'),
    '32053231': ('Angers', 'Angers', 47.471, -0.551, T),
    # Lot 3
    '33035661': ('Niort', 'Niort', 46.323, -0.464, T),
    '35168742': ('Mayenne', 'Mayenne', 48.15, -0.65, 'titre de la photo (« en Mayenne », le département) ; point posé au centre du département'),
    # Lot 4
    '38688489': ('Villandry', 'Villandry', 47.34, 0.514, T),
    '40036567': ('Bilbao', 'Bilbao', 43.263, -2.935, T),
    # Lots 5 à 10 (sixième élément : lieu de prise non indiqué, comme les photos déjà présentes sans lieu)
    '40970963': ('Niort', 'Niort', 46.323, -0.464, T),
    '38694058': ('Villandry', 'Villandry', 47.34, 0.514, T),
    '38561990': ('Un regard', 'France, lieu non indiqué', 46.6, 2.4, 'la page de la photo ne donne pas de lieu', True),
    '40014631': ('Bilbao', 'Bilbao', 43.263, -2.935, T),
    '38279506': ('Niort', 'Niort', 46.323, -0.464, T),
    '39903591': ('Bilbao', 'Bilbao', 43.263, -2.935, T),
    '39903593': ('Bilbao', 'Bilbao', 43.263, -2.935, T),
    '39903594': ('Bilbao', 'Bilbao', 43.263, -2.935, T),
    '23414383': ('Niort', 'Niort', 46.323, -0.464, 'classée à Niort : mot-clé « niort » donné par l’auteur, lieu confirmé par Karl '
                 'le 28 septembre 2026 (atelier/resultats/niort-classement.csv)'),
}


def courbe(s):
    return (s or '').replace("'", '’').strip()


def cle_tri(nom):
    n = nom
    for article in ('Les ', 'La ', 'Le ', 'L’'):
        if n.startswith(article):
            n = n[len(article):]
            break
    return ''.join(c for c in unicodedata.normalize('NFD', n.lower()) if unicodedata.category(c) != 'Mn')


def registre(xlsx):
    """Feuille « Usages » du classeur : {référence: ligne}."""
    lignes = list(openpyxl.load_workbook(xlsx, read_only=True, data_only=True)['Usages'].iter_rows(values_only=True))
    tete = next(i for i, r in enumerate(lignes) if r and 'Usage' in r and 'Photo Pexels' in r)
    cols = [str(c).strip() if c else '' for c in lignes[tete]]
    sortie = {}
    for r in lignes[tete + 1:]:
        if any(r):
            d = {cols[j]: r[j] for j in range(len(cols)) if cols[j]}
            sortie[str(d['Usage']).strip()] = d
    return sortie


def main(xlsx, chemin_palettes, lot):
    ancien = json.loads((RUB / 'donnees' / 'rubrique-monde.json').read_text(encoding='utf-8'))
    reg = registre(xlsx)
    refs = LOTS[lot]
    deja = {u['id'] for p in ancien['photos'] for u in p['usages']}
    assert not set(refs) & deja, set(refs) & deja
    assert set(refs) <= set(NOUVELLES), set(refs) - set(NOUVELLES)
    fiches = json.loads((DEPOT / 'vitrine' / 'donnees' / 'fiches.json').read_text(encoding='utf-8'))
    titres = {r[0]: r[1] for r in csv.reader(open(DEPOT / 'vitrine' / 'donnees' / 'textes-fr.csv', encoding='utf-8-sig', newline='')) if r}
    palettes = json.loads(Path(chemin_palettes).read_text(encoding='utf-8'))

    photos = {p['id']: p for p in ancien['photos']}
    ordre = [p['id'] for p in ancien['photos']]
    travail = []
    for ref in refs:
        x = reg[ref]
        pid = str(x['Photo Pexels']).strip()
        support, lieu, langue, lien, texte = NOUVELLES[ref]
        if pid not in photos:
            d = PHOTOS[pid]
            f = fiches[pid]
            photos[pid] = {
                'id': pid, 'libelle': courbe(titres[pid]), 'titre': d[0],
                'ratio': round(int(f['largeur']) / int(f['hauteur']), 4),
                'vignette': f'https://images.pexels.com/photos/{pid}/pexels-photo-{pid}.jpeg?auto=compress&cs=tinysrgb&w=600',
                'grande': f'https://images.pexels.com/photos/{pid}/pexels-photo-{pid}.jpeg?auto=compress&cs=tinysrgb&w=1300',
                'pexels': f'https://www.pexels.com/photo/{pid}/', 'site': f'https://photos.karlforterre.fr/photo/{pid}/',
                'origine': {'nom': d[1], 'lat': d[2], 'lon': d[3], 'indice': d[4], **({'inconnu': True} if d[5:] == (True,) else {})},
                'palette': palettes[pid], 'usages': []}
            ordre.append(pid)
        url = str(x['URL de la page']).strip()
        hote = urlparse(url).netloc
        hote = hote[4:] if hote.startswith('www.') else hote
        retouche = texte is not None
        texte = courbe(texte or (str(x['Présentation du média']).strip() + ' ' + str(x['Contexte']).strip()))
        titre = TITRES[ref][0] if ref in TITRES else courbe(str(x['Page ou publication']))
        L = LIEUX[lieu] if lieu else None
        photos[pid]['usages'].append({
            'id': ref, 'nom': str(x['Site']).strip(), 'support': support, 'texte': texte, 'titre': titre, 'date': '',
            'url': url, 'hote': hote, 'lien': lien,
            'lieu': {'nom': L[0], 'lat': L[1], 'lon': L[2], 'indice': L[3]} if L else None, 'raconte': None, 'langue': langue})
        travail.append({
            'parution': ref, 'photo_pexels': pid, 'titre_photo': photos[pid]['libelle'], 'media': str(x['Site']).strip(), 'lien': url,
            'verifie': f"usage confirmé, tiers (classeur de suivi S55 du 7 décembre 2026, feuille « Usages ») ; session {x['Session']} ; lot {lot} sur 10",
            'suppose': ('lieu du média : ' + (f"{L[4]} ({L[3]})" if L else 'non établi : « en ligne »') + ' ; crédit : ' + courbe(str(x['Crédit observé']))
                        + (' ; texte de la notice retouché (voir A-VERIFIER.md)' if retouche else '')
                        + (' ; ' + TITRES[ref][1] if ref in TITRES else '')
                        + ' ; date de parution non relevée au registre'),
            'source': f"Classeur de suivi S55, référence {ref} ; dossier de preuves {x['Archive']} (chez Karl)"})

    rang = {pid: i for i, pid in enumerate(ordre)}
    liste = sorted(photos.values(), key=lambda p: (-len(p['usages']), rang[p['id']]))

    villes = dict(ancien['villes'])
    for L in LIEUX.values():
        if L[0] != L[4]:
            villes[L[0]] = L[4]
    positions = dict(ancien['positions_pays'], **POSITIONS)
    usages = [(u, p) for p in liste for u in p['usages']]
    pays = sorted({villes.get(u['lieu']['nom'], u['lieu']['nom']) for u, _ in usages if u['lieu']})
    assert set(pays) <= set(positions), set(pays) - set(positions)
    medias = {}
    for u, p in usages:
        m = medias.setdefault(u['nom'], {'nom': u['nom'], 'support': u['support'], 'parutions': []})
        assert m['support'] == u['support'], u['nom']
        m['parutions'].append({'usage': u['id'], 'photo': p['id']})
    repertoire = sorted(medias.values(), key=lambda m: cle_tri(m['nom']))
    for m in repertoire:
        m['parutions'].sort(key=lambda q: q['usage'])
        m['lettre'] = cle_tri(m['nom'])[0].upper()

    faits = sorted(n for n, r in LOTS.items() if set(r) <= {u['id'] for u, _ in usages})
    sortie = {
        '_note': 'Rubrique « Mes photos utilisées dans le monde », version 4A, mise à jour du ' + DATE + '. Parutions confirmées (tiers) du registre de '
                 'traçabilité de Karl : session S36 (paquet du 5 décembre 2026), puis sessions S37 à S55 (classeur du 7 décembre 2026), ajoutées par lots '
                 f'(lots faits : {", ".join(map(str, faits))} sur 10), regroupées par photo Pexels. Lieux des médias et titres courts : voir A-VERIFIER.md. '
                 '« villes » rattache un lieu à son pays ; « positions_pays » place l’étiquette de chaque pays sur le globe. Les images sont servies par Pexels.',
        'date': DATE, 'total': len(usages), 'pays': pays, 'en_ligne': sum(1 for u, _ in usages if not u['lieu']),
        'villes': dict(sorted(villes.items())), 'positions_pays': {k: positions[k] for k in pays},
        'repertoire': repertoire, 'photos': liste}
    (RUB / 'donnees' / 'rubrique-monde.json').write_text(json.dumps(sortie, ensure_ascii=False, indent=1), encoding='utf-8')

    base = open(RUB / 'donnees' / 'travail-par-parution.csv', encoding='utf-8', newline='').read()  # fins de ligne gardées
    tampon = io.StringIO(newline='')
    w = csv.DictWriter(tampon, fieldnames=['parution', 'photo_pexels', 'titre_photo', 'media', 'lien', 'verifie', 'suppose', 'source'], lineterminator='\n')
    for t in travail:
        w.writerow(t)
    fin = '\r\n' if '\r\n' in base else '\n'
    with open(RUB / 'donnees' / 'travail-par-parution.csv', 'w', encoding='utf-8', newline='') as f:
        f.write(base + ('' if base.endswith('\n') else fin) + tampon.getvalue().replace('\n', fin))

    json.dump({'photos': {p['id']: len(p['usages']) for p in liste}, 'total': len(usages), 'medias': len(repertoire)},
              open(RUB / 'controle' / 'comptes-attendus.json', 'w'), indent=1)
    print(f"lot {lot} : {len(refs)} parutions ajoutées ; {len(liste)} photos, {len(usages)} parutions, {len(repertoire)} médias, "
          f"{len(pays)} pays, {sortie['en_ligne']} en ligne")


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]))
