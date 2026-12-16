"""Point de veille : les chiffres et leurs tendances, tirés des fichiers du dépôt.

Programme de session, sans dépendance ni accès réseau : il lit l'historique des relevés
(vitrine/donnees/historique.json), les relevés Pexels (releves/vues-pexels.csv), le journal
de la photo du jour (reseaux/photo-du-jour.json), son calendrier (reseaux/calendrier.csv) et
les photos dans Wikipédia (vitrine/wikipedia.csv), puis écrit en Markdown les chiffres que
le point de veille commente (procédure : .claude/skills/point-de-veille/SKILL.md).

    python3 releves/point_de_veille.py [--racine DOSSIER] [--jour AAAA-MM-JJ]

--racine lit les fichiers d'un autre dossier (par défaut, la racine du dépôt) ; --jour fixe
la date du point (par défaut, aujourd'hui, en temps universel).
"""

import argparse
import csv
import json
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
RESEAUX = ("bluesky", "instagram", "mastodon")


def lire_json(chemin):
    return json.loads(chemin.read_text(encoding="utf-8")) if chemin.exists() else {}


def lire_csv(chemin):
    if not chemin.exists():
        return []
    with chemin.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def jour_de(texte):
    return datetime.fromisoformat(texte).date() if "T" in texte else date.fromisoformat(texte[:10])


def nombre(n):
    return f"{n:,.0f}".replace(",", " ")


def evolution(actuel, avant):
    if not avant:
        return "sans point de comparaison"
    ecart = (actuel - avant) / avant * 100
    sens = "en hausse" if ecart > 5 else "en baisse" if ecart < -5 else "stable"
    return f"{sens} ({ecart:+.0f} %)"


def pexels(hist, vues_csv, jour):
    releves = sorted((jour_de(k), v) for k, v in hist.get("releves", {}).items())
    if len(releves) < 2:
        return ["Pas assez de relevés Pexels."]
    dernier_j, dernier = releves[-1]

    def rythme(debut, fin):
        """Vues et téléchargements par jour entre les relevés les plus proches de deux dates."""
        a = min(releves, key=lambda r: abs((r[0] - debut).days))
        b = min(releves, key=lambda r: abs((r[0] - fin).days))
        jours = max((b[0] - a[0]).days, 1)
        return ((b[1]["vues"] - a[1]["vues"]) / jours, (b[1]["telechargements"] - a[1]["telechargements"]) / jours,
                a[0], b[0])

    v7, t7, a7, b7 = rythme(dernier_j - timedelta(days=7), dernier_j)
    v28, t28, a28, b28 = rythme(dernier_j - timedelta(days=35), dernier_j - timedelta(days=7))
    lignes = [f"- Dernier relevé : {dernier_j.isoformat()} ({(jour - dernier_j).days} jour(s) avant le point) : "
              f"{nombre(dernier['vues'])} vues, {nombre(dernier['telechargements'])} téléchargements, "
              f"{dernier['photos']} photos, {dernier['retenues']} retenues par la modération, {dernier['jaime']} J'aime.",
              f"- Vues par jour : {nombre(v7)} sur la dernière semaine ({a7} → {b7}), contre {nombre(v28)} sur les "
              f"quatre semaines d'avant ({a28} → {b28}) : {evolution(v7, v28)}.",
              f"- Téléchargements par jour : {t7:.1f} contre {t28:.1f} : {evolution(t7, t28)}."]
    abonnes = [(r["date"], int(r["abonnes"])) for r in vues_csv if r.get("abonnes", "").strip().isdigit()]
    if abonnes:
        lignes.append(f"- Abonnés : {abonnes[-1][1]} au {abonnes[-1][0]} (premier relevé : {abonnes[0][1]} au {abonnes[0][0]}).")
    retenues = [(j, r["retenues"]) for j, r in releves]
    mois = min(retenues, key=lambda r: abs((r[0] - (dernier_j - timedelta(days=30))).days))
    lignes.append(f"- Photos retenues par la modération : {retenues[-1][1]}, contre {mois[1]} au {mois[0]}.")
    return lignes


def photos_qui_montent(hist, n=5):
    semaines = sorted(hist.get("semaines", {}).items())
    if len(semaines) < 2:
        return []
    (s1, a), (s2, b) = semaines[-2], semaines[-1]
    gains = []
    for photo, val in b["photos"].items():
        avant = a["photos"].get(photo)
        if avant:
            gains.append((val[0] - avant[0], photo))
    gains.sort(reverse=True)
    return [f"- Vues gagnées entre les relevés des semaines du {s1} et du {s2} : "
            + ", ".join(f"n° {p} (+{nombre(g)})" for g, p in gains[:n]) + "."]


def semaines_recentes(serie, n=6):
    """Les n dernières semaines complètes d'une série {semaine: {...}}, plus la semaine en cours."""
    items = sorted(serie.items())
    completes = [(k, v) for k, v in items if v.get("complete", True)]
    en_cours = [(k, v) for k, v in items if not v.get("complete", True)]
    return completes[-n:], en_cours[-1:] if en_cours else []


def visites(hist):
    completes, en_cours = semaines_recentes(hist.get("goatcounter", {}).get("semaines", {}))
    if not completes:
        return ["Pas de semaines GoatCounter."]
    texte = ", ".join(f"{k} : {v.get('visites', 0)}" for k, v in completes)
    lignes = [f"- Visites du site photo, semaine par semaine : {texte}."]
    if en_cours:
        k, v = en_cours[0]
        lignes.append(f"- Semaine en cours ({k}) : {v.get('visites', 0)} visites, {v.get('clics_photos', 0)} clics vers Pexels.")
    clics = sum(v.get("clics_photos", 0) for _, v in completes)
    lignes.append(f"- Clics vers Pexels sur ces {len(completes)} semaines : {clics}.")
    return lignes


def moteurs(hist):
    m = hist.get("moteurs", {})
    lignes = []
    for site in ("karlforterre.fr", "photos.karlforterre.fr"):
        morceaux = []
        for nom, serie in (("Google web", m.get("google", {}).get(site, {}).get("web", {})),
                           ("Google Images", m.get("google", {}).get(site, {}).get("image", {})),
                           ("Bing", m.get("bing", {}).get(site, {}))):
            completes, _ = semaines_recentes(serie, 4)
            if completes:
                imp = sum(v.get("impressions", 0) for _, v in completes)
                cl = sum(v.get("clics", 0) for _, v in completes)
                morceaux.append(f"{nom} {imp} impressions, {cl} clics")
        etat = m.get("etats", {}).get(site, {})
        suffixe = f" ; état : {etat.get('etat')} depuis le {etat.get('depuis')}" if etat else ""
        lignes.append(f"- {site}, quatre dernières semaines complètes : " + " ; ".join(morceaux) + suffixe + ".")
    return lignes


def reseaux(journal, calendrier, jour, fenetre=14):
    lignes = []
    prevus = {(r["date"], r["reseau"]) for r in calendrier}
    for r in RESEAUX:
        dates = {v.get("date") for v in journal.get(r, {}).values() if isinstance(v, dict)}
        jours = [(jour - timedelta(days=i)).isoformat() for i in range(1, fenetre + 1)]
        manques = sorted(j for j in jours if j not in dates)
        semaine = sum(1 for i in range(1, 8) if (jour - timedelta(days=i)).isoformat() in dates)
        avant = sum(1 for i in range(8, 15) if (jour - timedelta(days=i)).isoformat() in dates)
        texte = (f"- {r.capitalize()} : {semaine} publication{'s' if semaine > 1 else ''} sur les 7 derniers jours "
                 f"(contre {avant} la semaine d'avant)")
        if manques:
            au_calendrier = [j for j in manques if (j, r) in prevus]
            texte += (f" ; jours sans publication sur {fenetre} jours : {', '.join(j[5:] for j in manques)}"
                      + (f" (dont {len(au_calendrier)} prévus au calendrier)" if au_calendrier else ""))
        lignes.append(texte + ".")
    return lignes


def wikipedia(lignes_csv, jour):
    if not lignes_csv:
        return ["Pas de fichier vitrine/wikipedia.csv."]
    par_mois = Counter((l.get("ajoutee_le") or "")[:7] for l in lignes_csv)
    recentes = sum(1 for l in lignes_csv if (l.get("ajoutee_le") or "") >= (jour - timedelta(days=30)).isoformat())
    articles = {(l["wiki"], l["article"]) for l in lignes_csv}
    wikis = {l["wiki"] for l in lignes_csv}
    fichiers = {l["fichier"] for l in lignes_csv}
    return [f"- {len(lignes_csv)} placements dans {len(articles)} articles de {len(wikis)} Wikipédias, "
            f"{len(fichiers)} fichiers ; {recentes} ajoutés ces 30 derniers jours.",
            "- Par mois d'ajout : " + ", ".join(f"{m} : {n}" for m, n in sorted(par_mois.items()) if m) + "."]


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--racine", type=Path, default=RACINE)
    p.add_argument("--jour", default=datetime.now(timezone.utc).date().isoformat())
    a = p.parse_args()
    r, jour = a.racine, date.fromisoformat(a.jour)
    hist = lire_json(r / "vitrine" / "donnees" / "historique.json")
    sections = [
        ("Pexels", pexels(hist, lire_csv(r / "releves" / "vues-pexels.csv"), jour) + photos_qui_montent(hist)),
        ("Site photo (GoatCounter)", visites(hist)),
        ("Moteurs de recherche", moteurs(hist)),
        ("Photo du jour", reseaux(lire_json(r / "reseaux" / "photo-du-jour.json"),
                                  lire_csv(r / "reseaux" / "calendrier.csv"), jour)),
        ("Wikipédia", wikipedia(lire_csv(r / "vitrine" / "wikipedia.csv"), jour)),
    ]
    print(f"# Chiffres du point de veille du {jour.isoformat()}\n")
    for titre, lignes in sections:
        print(f"## {titre}\n")
        print("\n".join(lignes) + "\n")


if __name__ == "__main__":
    main()
