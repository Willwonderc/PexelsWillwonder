#!/usr/bin/env python3
"""Programme de session : place plus précisément les parutions de la rubrique « Mes photos utilisées
dans le monde » (demande de Karl, 23 décembre 2026 : « des points de chute plus précis […] sur la
base de la langue ou des sujets abordés »).

Usage, depuis la racine du dépôt : python3 -I vitrine/rubrique-monde/sources/outils/lieux-2026-12-23.py

Deux sortes de lieux :
- ETABLIS : le site dit lui-même où il est (mentions légales, page de contact ou « À propos », lues le
  23 décembre 2026). On ne garde que la ville, jamais l'adresse ni le nom d'un particulier ;
- DEDUITS : langue, domaine ou sujet du site. Ils portent « suppose », un repère que
  le visiteur ne voit pas, et ils ne comptent pas dans le « dans N pays » de karlforterre.fr.
Un média absent des deux tables garde son lieu. Le programme se relance sans effet."""
import csv, io, json
from pathlib import Path

DEPOT = Path(__file__).resolve().parents[4]
RUB = DEPOT / 'vitrine' / 'rubrique-monde'
ML, CO, AP = 'mentions légales', 'page de contact', 'page « À propos »'

# média -> (lieu affiché, pays, latitude, longitude, preuve)
ETABLIS = {
    'Wrimos': ('Saint-Aubin-en-Bray', 'France', 49.42, 1.88, CO), 'Mexens': ('Biard, près de Poitiers', 'France', 46.58, 0.31, ML),
    'Les pros de la petite enfance': ('Paris', 'France', 48.857, 2.352, ML), 'Off We Gooo': ('Paris', 'France', 48.857, 2.352, ML),
    'Fédération des élus des entreprises publiques locales': ('Paris', 'France', 48.857, 2.352, ML), 'Opolo': ('Paris', 'France', 48.857, 2.352, ML),
    'Zaplo Studio': ('Paris', 'France', 48.857, 2.352, 'accueil, « Studio basé à Paris » ; sièges à Angers et à Menton'),
    'Les Idées Cadeaux': ('Paris', 'France', 48.857, 2.352, AP + ', « Média indépendant · Paris »'),
    'Edenight': ('Neuilly-sur-Seine', 'France', 48.885, 2.269, ML), 'Météocity': ('Puteaux', 'France', 48.884, 2.238, ML),
    'Sud Radio': ('Courbevoie', 'France', 48.897, 2.256, ML), 'Cabinet Sellier': ('Lille', 'France', 50.633, 3.066, ML),
    'UrbanQuest': ('Bordeaux', 'France', 44.838, -0.579, ML), 'Anto.info': ('Le Soler', 'France', 42.682, 2.794, ML),
    'Loire Valley Guide': ('Amboise', 'France', 47.413, 0.983, AP),
    'Ton Soutien Psy': ('Glasgow', 'Royaume-Uni', 55.861, -4.25, ML + ', société écossaise'),
    'OpenNieuws': ('Lievegem', 'Belgique', 51.13, 3.6, 'page « Privacy », société Devout BV'),
    'MuseumsAtlas': ('Lemwerder', 'Allemagne', 53.163, 8.612, 'Impressum'), 'Finanz-Echo': ('Steißlingen', 'Allemagne', 47.8, 8.93, 'Impressum'),
    'Visitalugares': ('Málaga', 'Espagne', 36.72, -4.42, 'aviso legal'), 'Merca2': ('Madrid', 'Espagne', 40.417, -3.703, 'aviso legal'),
    'fotoMap': ('Mairena del Aljarafe', 'Espagne', 37.345, -6.064, 'aviso legal'),
    'In Terris': ('Fabriano', 'Italie', 43.336, 12.904, 'page « Privacy », siège de l’association propriétaire ; journal inscrit au tribunal de Rome'),
    'Wiadomości PRO': ('Wrocław', 'Pologne', 51.11, 17.04, 'page « O nas »'),
    'Interia Kobieta': ('Cracovie', 'Pologne', 50.062, 19.938, CO), 'Interia Zielona': ('Cracovie', 'Pologne', 50.062, 19.938, CO),
    'Mavronero': ('Larnaca', 'Chypre', 34.918, 33.632, 'imprint'), 'NXTL eSIM': ('Vilnius', 'Lituanie', 54.687, 25.28, ML),
    'Técnico Esquentador': ('Lisbonne', 'Portugal', 38.722, -9.139, 'accueil, dépannage à Lisbonne et à Porto'),
    'HimalayanCrest': ('New Delhi', 'Inde', 28.639, 77.075, AP), 'DailyAstroAI': ('Inde', 'Inde', 22.5, 79.0, 'conditions d’utilisation, « operates this website from India »'),
    'Animal Passport': ('Karachi', 'Pakistan', 24.861, 67.01, 'accueil, « Made in Pakistan », « Issued at Karachi »'),
    'See Sight Tours': ('Niagara Falls, Ontario', 'Canada', 43.09, -79.08, CO), 'Flight Deal Spot': ('Ottawa', 'Canada', 45.421, -75.697, 'conditions de vente'),
    'Easy Everyday Recipes': ('Atlanta', 'États-Unis', 33.774, -84.363, CO + ', adresse postale'),
    'iMean AI': ('États-Unis', 'États-Unis', 39.8, -98.6, 'page « Privacy », société StellarRoverUS Inc.'),
    'Real World Appeal': ('États-Unis', 'États-Unis', 39.8, -98.6, 'conditions d’utilisation, droit américain'),
}
FR = ('France', 'France', 46.6, 2.4)
US = ('États-Unis', 'États-Unis', 39.8, -98.6)
DEDUITS = {
    'France Travel': ('Bayonne', 'France', 43.493, -1.475, 'créateur originaire de Bayonne (page « About »)'),
    'Artia13': ('Bouches-du-Rhône', 'France', 43.53, 5.1, 'rubrique « Région PACA » et numéro 13 du nom ; droit français'),
    'MontSaintMichel.com': ('Mont-Saint-Michel', 'France', 48.636, -1.511, 'sujet du site'),
    'Monuvista': (*FR, 'site en français sur les monuments de France'), 'Achat-gros.com': (*FR, 'site en français, grossistes et règles français'),
    'Biograpex': (*FR, 'site en français, renvoi à la CNIL'), 'Aire naturelle de camping': (*FR, 'annuaire de campings français'),
    'Lorrain Expo': (*FR, 'site en français sur les salons français'), 'Maison Motorisée': (*FR, 'site en français, renvoi à la CNIL'),
    'Sariano Coiffure': (*FR, 'site en français, domaine .fr, renvoi à la CNIL'), 'Le Carnet Immo': (*FR, 'site en français, domaine .fr, droit immobilier français'),
    'NR Magazine': (*FR, 'magazine en français'), 'btobjob': (*FR, 'annuaire en français de professionnels de France'),
    'Hôtels Bruxelles': ('Bruxelles', 'Belgique', 50.847, 4.352, 'sujet du site'), 'SpainBeat': ('Espagne', 'Espagne', 40.2, -3.6, 'sujet du site, pour les étrangers installés en Espagne'),
    'Vivre en Géorgie': ('Tbilissi', 'Géorgie', 41.716, 44.783, 'sujet du site'), 'Vivre en Tunisie': ('Tunis', 'Tunisie', 36.806, 10.182, 'sujet du site'),
    'SkyLand': ('Slovénie', 'Slovénie', 46.1, 14.8, 'domaine .si'), 'Yeppa': ('Pays-Bas', 'Pays-Bas', 52.2, 5.3, 'adresse de page en néerlandais (« privacybeleid »)'),
    'Vesper': ('Turquie', 'Turquie', 39.0, 35.2, 'édition turque par défaut'), 'Campervan Atlas': ('Royaume-Uni', 'Royaume-Uni', 52.6, -1.5, 'anglais britannique, Royaume-Uni en tête'),
    'HTT News': (*US, 'société LLC, publicités et liens marchands américains'),
    'NexaCurrent': (*US, 'anglais américain, entreprises et prix américains'), 'YardUtopia': (*US, 'anglais américain'), 'Yard Utopia': (*US, 'anglais américain'),
    'DualAirFryers': (*US, 'anglais américain, mesures américaines'), 'Solar Post Cap Lights': (*US, 'anglais américain, droit américain cité'),
    'Plutonic Planes': (*US, 'anglais américain, formateurs américains'),
}
# Place de l'étiquette des pays nouveaux sur le globe.
POSITIONS = {'Inde': [22.5, 79.0], 'Pakistan': [29.5, 69.0], 'Géorgie': [42.2, 43.5], 'Tunisie': [34.5, 9.4], 'Slovénie': [46.1, 14.8]}


def main():
    chemin = RUB / 'donnees' / 'rubrique-monde.json'
    d = json.loads(chemin.read_text(encoding='utf-8'))
    usages = [u for p in d['photos'] for u in p['usages']]
    noms = {u['nom'] for u in usages}
    assert not set(ETABLIS) & set(DEDUITS) and set(ETABLIS) | set(DEDUITS) <= noms, (set(ETABLIS) | set(DEDUITS)) - noms
    villes, change = dict(d['villes']), {}
    for u in usages:
        t = ETABLIS.get(u['nom']) or DEDUITS.get(u['nom'])
        if not t:
            continue
        nom, pays, lat, lon, preuve = t
        lieu = {'nom': nom, 'lat': lat, 'lon': lon, 'indice': preuve, **({'suppose': True} if u['nom'] in DEDUITS else {})}
        if nom != pays:
            villes[nom] = pays
        if u['lieu'] != lieu:
            u['lieu'], change[u['id']] = lieu, lieu
    servis = {u['lieu']['nom'] for u in usages if u['lieu']}
    d['villes'] = {k: v for k, v in sorted(villes.items()) if k in servis}
    d['pays'] = sorted({villes.get(n, n) for n in servis})
    positions = {**d['positions_pays'], **POSITIONS}
    d['positions_pays'] = {k: positions[k] for k in d['pays']}
    d['en_ligne'] = sum(not u['lieu'] for u in usages)
    d['_note'] = d['_note'].split(' Lieux précisés')[0] + ' Lieux précisés le 23 décembre 2026 (lieux-2026-12-23.py) ; « suppose » : lieu déduit de la langue, du domaine ou du sujet du site.'
    chemin.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf-8')

    csv_ = RUB / 'donnees' / 'travail-par-parution.csv'
    texte = open(csv_, encoding='utf-8', newline='').read()
    fin = '\r\n' if '\r\n' in texte else '\n'
    lignes = list(csv.DictReader(io.StringIO(texte, newline='')))
    for l in lignes:
        if l['parution'] in change:
            L = change[l['parution']]
            l['suppose'] += f" ; lieu précisé le 23 décembre 2026 : {L['nom']} ({'déduit : ' if L.get('suppose') else ''}{L['indice']})"
    tampon = io.StringIO(newline='')
    w = csv.DictWriter(tampon, fieldnames=list(lignes[0]), lineterminator=fin)
    w.writeheader(); w.writerows(lignes)
    open(csv_, 'w', encoding='utf-8', newline='').write(tampon.getvalue())
    surs = {villes.get(u['lieu']['nom'], u['lieu']['nom']) for u in usages if u['lieu'] and not u['lieu'].get('suppose')}
    print(f"{len(change)} parutions placées ou précisées ; {len(d['pays'])} pays sur le globe, {len(surs)} sans supposition ; "
          f"{sum(bool(u['lieu'] and u['lieu'].get('suppose')) for u in usages)} lieux supposés ; {d['en_ligne']} encore en ligne : "
          + ', '.join(sorted({u['nom'] for u in usages if not u['lieu']})))


if __name__ == '__main__':
    main()
