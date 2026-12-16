"""Veille Commons : l'état de chaque fichier de Karl et sa présence dans les articles.

Programme de session, en lecture seule (point de veille, .claude/skills/point-de-veille/).
Il lit la liste des fichiers du compte (Special:ListFiles), puis la page de chaque fichier,
une toutes les 10 secondes (bonnes manières de docs/wiki-route.md) : ses catégories disent
s'il attend une autorisation (« Permission pending »), s'il a son dossier (« VRTS permission
confirmed ») ou s'il est menacé (suppression, « No permission since ») ; sa partie « File
usage on other wikis » donne les articles qui l'affichent, comparés à vitrine/wikipedia.csv.
Il passe par les pages (index.php) et non par l'API, souvent refusée depuis les machines
partagées des sessions. Il ne modifie rien.

    python3 docs/wiki-suivi/veille_commons.py [--compte Karl_Forterre] [--pause 10]

Il écrit un compte rendu en Markdown. Ne jamais retirer une ligne de vitrine/wikipedia.csv :
une photo absente d'un article se signale seulement à Karl.
"""

import argparse
import csv
import html
import json
import re
import subprocess
import time
import urllib.parse
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parent.parent
UA = "KarlForterre-session/1.0 (contact@karlforterre.fr)"
COMMONS = "https://commons.wikimedia.org"
MENACE = re.compile(r"(?i)deletion|no permission|missing permission|copyright violation|copyvio|speedy|"
                    r"without (source|license|permission)|disputed|unknown (source|license)")
ATTENTE = re.compile(r"(?i)permission pending")
DOSSIER = re.compile(r"(?i)permission confirmed")


def lire(url, agent):
    r = subprocess.run(["curl", "-sS", "-L", "--fail", "--max-time", "60", "-A", agent, url],
                       capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"{url} : {r.stderr.strip()}")
    return r.stdout


def fichiers_du_compte(compte, agent):
    t = lire(f"{COMMONS}/w/index.php?title=Special:ListFiles/{compte}&limit=500", agent)
    noms = []
    for ligne in re.findall(r"<tr[^>]*>(.*?)</tr>", t, re.S):
        cases = [html.unescape(re.sub(r"<[^>]+>", "", c)).strip() for c in re.findall(r"<td[^>]*>(.*?)</td>", ligne, re.S)]
        if len(cases) > 2:
            noms.append((re.sub(r"\s*\(file\)\s*$", "", cases[1]).strip(), cases[0]))
    return noms


def etat_du_fichier(nom, agent):
    t = lire(f"{COMMONS}/wiki/File:" + urllib.parse.quote(nom.replace(" ", "_"), safe=""), agent)
    m = re.search(r'"wgCategories":\[(.*?)\]', t)
    categories = json.loads("[" + m.group(1) + "]") if m else []
    debut = t.find('id="mw-imagepage-section-globalusage"')
    usages = set()
    if debut >= 0:
        bloc = t[debut:debut + 60000]
        fin = bloc.find('id="mw-imagepage-section-metadata"')
        bloc = bloc[:fin] if fin > 0 else bloc
        for wiki, page in re.findall(r'href="(?:https:)?//([a-z0-9-]+)\.wikipedia\.org/wiki/([^"#]+)"', bloc):
            usages.add((wiki, urllib.parse.unquote(page).replace("_", " ")))
    return categories, usages


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--compte", default="Karl_Forterre")
    p.add_argument("--pause", type=float, default=10.0, help="secondes entre deux pages (8 au moins)")
    p.add_argument("--agent", default=UA, help="User-Agent envoyé à Wikimédia")
    a = p.parse_args()
    pause = max(a.pause, 8.0)
    noms = fichiers_du_compte(a.compte, a.agent)
    etats, usages = {}, {}
    for nom, _ in noms:
        time.sleep(pause)
        try:
            etats[nom], usages[nom] = etat_du_fichier(nom, a.agent)
        except RuntimeError as erreur:
            etats[nom], usages[nom] = None, set()
            print(f"<!-- {erreur} -->")
    print(f"# Veille Commons : {len(noms)} fichiers du compte {a.compte}\n")
    menaces = [(n, [c for c in etats[n] or [] if MENACE.search(c)]) for n, _ in noms]
    menaces = [(n, c) for n, c in menaces if c]
    attente = [(n, [c for c in etats[n] or [] if ATTENTE.search(c)]) for n, _ in noms]
    attente = [(n, c) for n, c in attente if c]
    avec_dossier = [n for n, _ in noms if any(DOSSIER.search(c) for c in etats[n] or [])]
    illisibles = [n for n, _ in noms if etats[n] is None]
    print("## Menaces (à traiter tout de suite)\n")
    print("\n".join(f"- {n} : {'; '.join(c)}" for n, c in menaces) or "- Aucune.")
    print("\n## En attente d'autorisation\n")
    print("\n".join(f"- {n} : {'; '.join(c)}" for n, c in attente) or "- Aucun.")
    print(f"\n## Avec leur dossier : {len(avec_dossier)} fichiers\n")
    sans = [n for n, _ in noms if n not in avec_dossier and n not in dict(attente) and n not in dict(menaces)
            and etats[n] is not None]
    if sans:
        print("Sans dossier ni attente (normal pour une photo publiée d'abord sur Commons) : " + " ; ".join(sans) + ".")
    if illisibles:
        print("\nPages non lues (à relire plus tard) : " + " ; ".join(illisibles) + ".")
    print("\n## Placements de vitrine/wikipedia.csv\n")
    absents, verifies = [], 0
    with (RACINE / "vitrine" / "wikipedia.csv").open(encoding="utf-8", newline="") as f:
        for ligne in csv.DictReader(f):
            fichier, article = ligne["fichier"].strip(), ligne["article"].replace("_", " ").strip()
            if fichier not in usages or etats.get(fichier) is None:
                continue
            verifies += 1
            if not any(w == ligne["wiki"] and a.lower() == article.lower() for w, a in usages[fichier]):
                absents.append(f"- {ligne['wiki']} « {article} » ({ligne['partie'] or 'sans partie'}) : "
                               f"{fichier} n'y apparaît plus. À signaler à Karl, sans retirer la ligne.")
    print(f"{verifies} placements vérifiés.\n")
    print("\n".join(absents) or "- Toutes les photos sont toujours dans leurs articles.")


if __name__ == "__main__":
    main()
