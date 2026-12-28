#!/usr/bin/env python3
"""Programme de session : compose les affiches de Karl façon impression riso (encres franches, trame de
points, léger décalage, papier crème), à partir de ses photos de Pexels, dans les formats de composer.py :
  reseaux    4:5, 1440 × 1800, JPEG de moins de 930 Ko : vitrine/statique/affiches/ (affiches.csv)
  a3         A3 à 300 points par pouce, PDF
  imprimeur  A3 avec 3 mm de fond perdu, PDF

Usage : python3 riso.py <dossier de travail, hors du dépôt> [reseaux|a3|imprimeur] [nom de l'affiche]
Il faut Pillow, NumPy, OpenCV, Playwright (Chromium) et, dans le dossier de travail :
  npm i @fontsource-variable/archivo@5 @imgly/background-removal-node@1
(la police, libre, et le détourage des photos, fait sur place). Règles de Karl : voir composer.py.
Longueurs en « unités » : 1440 pour la largeur de l'affiche ; S = pixels par unité."""
import io, math, os, subprocess, sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageCms, ImageDraw
from playwright.sync_api import sync_playwright

DEPOT = Path(__file__).resolve().parents[2]
CHROMIUM = '/opt/pw-browsers/chromium'  # celui des sessions ; ailleurs, celui de Playwright
PAPIER, BLEU, ORANGE, JAUNE, ROSE = '#F4EEE1', '#3255A4', '#FF6C2F', '#FFCB1F', '#FF5F7E'
DETOURAGE = """import {removeBackground as r} from '@imgly/background-removal-node'; import fs from 'fs'; import {pathToFileURL as u} from 'url';
const [a, b] = process.argv.slice(2); const p = await r(u(a).href, {model: 'medium', output: {format: 'image/png'}});
fs.writeFileSync(b, Buffer.from(await p.arrayBuffer()));"""


# ---------------------------------------------------------------- le tirage


def couleur(c):
    return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)


def bruit(h, w, echelle, g):
    n = g.normal(size=(max(2, int(h / echelle)), max(2, int(w / echelle)))).astype(np.float32)
    return cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)


def trame(d, pas, angle=22, doux=.18):
    """Trame à points ronds ; la surface couverte suit la densité d (0 à 1)."""
    h, w = d.shape
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    a = math.radians(angle)
    u, v = (x * math.cos(a) + y * math.sin(a)) / pas, (-x * math.sin(a) + y * math.cos(a)) / pas
    s = (np.cos(2 * np.pi * u) + np.cos(2 * np.pi * v)) / 4 + .5
    s = np.interp(s, np.quantile(s[::7, ::7], np.linspace(0, 1, 256)), np.linspace(0, 1, 256)).astype(np.float32)
    return np.clip((d - (1 - s)) / doux + .5, 0, 1) * (d > .015)


def imprime(couches, mm, graine=7):
    """Superpose les encres : dépôt inégal, petits manques, grain du papier. mm : pixels par millimètre."""
    g = np.random.default_rng(graine)
    h, w = couches[0][1].shape
    im = np.ones((h, w, 3), np.float32) * couleur(PAPIER) * (1 + .012 * bruit(h, w, .5 * mm, g))[..., None]
    for c, d in couches:
        m = 1 - .05 * np.clip(bruit(h, w, 26 * mm, g) * .6 + .5, 0, 2) - .16 * np.clip(bruit(h, w, .34 * mm, g) * .5 + .12, 0, 1)
        trous = cv2.GaussianBlur((bruit(h, w, .55 * mm, g) > 2.75).astype(np.float32), (0, 0), max(.3, .10 * mm))
        im *= 1 - np.clip(d * m * (1 - .85 * trous), 0, 1)[..., None] * (1 - couleur(c))
    return Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8))


# ---------------------------------------------------------------- les photos


def niveaux(g, m, bas, haut, gamma=1.):
    a, b = np.percentile(g[m > .8], [bas, haut])
    return np.clip((g - a) / (b - a), 0, 1) ** gamma


def contraste_local(g, m, s):
    def flou(z):
        return cv2.GaussianBlur(z, (0, 0), s)
    p = flou(m) + 1e-3
    moyenne = flou(g * m) / p
    ecart = np.sqrt(np.maximum(flou(g * g * m) / p - moyenne ** 2, 1e-6))
    return np.clip((g - moyenne) / (ecart + .02) * .22 + .5, 0, 1)


def ellipse(n):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))


class Page:
    def __init__(self, travail, format_):
        self.t, self.reseaux, self.F = travail, format_ == 'reseaux', 0 if format_ == 'reseaux' else 3
        self.S = 1 if self.reseaux else 3508 / 1440
        self.mm, self.hauteur = 1440 / 297 * self.S, 371.25 if self.reseaux else 420
        self.W, self.H = (round((n + 2 * self.F) * self.mm) for n in (297, self.hauteur))

    def f(self, a3, reseaux):
        return reseaux if self.reseaux else a3

    def photo(self, numero, largeur):
        """La photo en gris et son détourage, tous deux entre 0 et 1."""
        source, sortie = self.t / f'{numero}-{largeur}.jpg', self.t / f'{numero}-{largeur}-detouree.png'
        if not source.exists():
            subprocess.run(['curl', '-sf', '-m', '120', '-o', source, f'https://images.pexels.com/photos/{numero}/pexels-photo-{numero}.jpeg?auto=compress&cs=tinysrgb&w={largeur}'], check=True)
        if not sortie.exists():
            (self.t / 'detourage.mjs').write_text(DETOURAGE, encoding='utf-8')
            subprocess.run(['node', 'detourage.mjs', source, sortie], cwd=self.t, check=True)
        gris = np.asarray(Image.open(source).convert('RGB'), np.float32) / 255 @ np.array([.3, .59, .11], np.float32)
        return gris, np.asarray(Image.open(sortie).convert('RGBA').getchannel('A'), np.float32) / 255

    def pose(self, im, x, y, largeur):
        """Pose une image grise ou un masque : coin (x, y) et largeur en unités."""
        marge, k = self.F * self.mm, largeur * self.S / im.shape[1]
        if k < 1:
            im = cv2.GaussianBlur(im, (0, 0), .45 / k)
        return cv2.warpAffine(im, np.float32([[k, 0, x * self.S + marge], [0, k, y * self.S + marge]]), (self.W, self.H),
                              flags=cv2.INTER_CUBIC if k > 1 else cv2.INTER_LINEAR)

    def decale(self, d, dx, dy):
        return cv2.warpAffine(d, np.float32([[1, 0, dx * self.S], [0, 1, dy * self.S]]), (self.W, self.H), borderMode=cv2.BORDER_REPLICATE)

    def texte(self, corps):
        """Les textes, rendus par Chromium ; 1 = encre."""
        l, h = (297 + 2 * self.F) * 96 / 25.4, (self.hauteur + 2 * self.F) * 96 / 25.4
        page = self.t / f'textes-{os.getpid()}.html'
        page.write_text(f'''<!doctype html><meta charset="utf-8"><style>
@font-face{{font-family:Archivo;src:url(node_modules/@fontsource-variable/archivo/files/archivo-latin-standard-normal.woff2);font-weight:100 900;font-stretch:62% 125%}}
*{{margin:0}}body{{background:#fff;color:#000;font-family:Archivo;overflow:hidden}}#c{{position:absolute;left:{self.F}mm;top:{self.F}mm;width:297mm;height:{self.hauteur}mm}}
p{{position:absolute;white-space:nowrap}}</style><div id="c">{corps}</div>''', encoding='utf-8')
        with sync_playwright() as pw:
            navigateur = pw.chromium.launch(executable_path=CHROMIUM if Path(CHROMIUM).exists() else None)
            p = navigateur.new_page(viewport={'width': int(l) + 1, 'height': int(h) + 1}, device_scale_factor=self.W / l)
            p.goto(page.as_uri())
            p.evaluate('document.fonts.ready')
            im = Image.open(io.BytesIO(p.screenshot(clip={'x': 0, 'y': 0, 'width': l, 'height': h}))).convert('L').resize((self.W, self.H))
            navigateur.close()
        page.unlink()
        return 1 - np.asarray(im, np.float32) / 255


# ---------------------------------------------------------------- les affiches


# Chaque chat : numéro, centre et largeur de la tête dans la photo (2200 pixels de large) ; centre de la
# tête et sa largeur sur l'affiche, en 4:5 puis en A3 ; encre (jaune, rose, ou bleu seul).
CHATS = [
    ('10699313', (1080, 650, 960), (180, 560, 330), (182, 625, 335), ROSE), ('23409059', (900, 1350, 1500), (560, 560, 360), (565, 625, 368), JAUNE),
    ('10459984', (1500, 560, 1250), (900, 540, 370), (905, 605, 380), ROSE), ('10669795', (1150, 650, 900), (1262, 560, 345), (1262, 625, 350), JAUNE),
    ('16093235', (900, 650, 820), (15, 850, 340), (15, 955, 360), JAUNE), ('10815620', (560, 620, 990), (870, 870, 400), (872, 975, 415), BLEU),
    ('30957681', (620, 520, 585), (1250, 905, 400), (1245, 1015, 435), ROSE), ('29435831', (850, 1480, 1200), (425, 880, 385), (428, 985, 405), ROSE),
    ('19654381', (945, 560, 775), (205, 1226, 410), (212, 1408, 465), BLEU), ('35363731', (930, 780, 705), (655, 1235, 415), (672, 1400, 440), JAUNE),
    ('30957682', (1134, 987, 2132), (330, 1650, 630), (338, 1868, 665), ROSE), ('12473274', (1077, 819, 2155), (1025, 1590, 840), (1022, 1800, 860), BLEU)]


def contour_net(numero, gris, a):
    """Le détourage d'un chat : trous bouchés, moustaches et poils épars retirés, bord un peu anguleux, comme aux ciseaux."""
    b = np.clip((a - .45) / .4, 0, 1)
    if numero == '12473274':  # chat noir sur fond noir : rattraper ce que le détourage a perdu
        b = np.maximum(b, cv2.GaussianBlur(((cv2.GaussianBlur(gris, (0, 0), 3) < .42) & (cv2.GaussianBlur(a, (0, 0), 9) > .12)).astype(np.float32), (0, 0), 2))
    d = cv2.morphologyEx((b > .5).astype(np.uint8), cv2.MORPH_CLOSE, ellipse(31 if numero in ('10815620', '12473274') else 7))
    plein = np.zeros_like(d)
    cv2.drawContours(plein, cv2.findContours(d, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], -1, 1, -1)
    _, zones, mesures, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(plein, cv2.MORPH_OPEN, ellipse(41)))
    corps = cv2.dilate((zones == 1 + np.argmax(mesures[1:, 4])).astype(np.uint8), ellipse(17))
    lisse = (cv2.GaussianBlur((plein * corps).astype(np.float32), (0, 0), 10) > .5).astype(np.uint8)
    c = cv2.approxPolyDP(max(cv2.findContours(lisse, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea), 3.0, True)
    r = np.zeros(d.shape, np.uint8)
    cv2.fillPoly(r, [c], 255, cv2.LINE_AA)
    return r.astype(np.float32) / 255


def douze_chats(p):
    """Une photo de classe, chats découpés et serrés."""
    couches = {c: np.zeros((p.H, p.W), np.float32) for c in (JAUNE, ROSE, BLEU)}
    for numero, (cx, cy, tete), reseaux, a3, encre in CHATS:
        gris, a = p.photo(numero, 2200)
        x, y, largeur = p.f(a3, reseaux)
        k = largeur / tete
        cadre = (x - cx * k, y - cy * k, gris.shape[1] * k)
        a = contour_net(numero, gris, a)
        g, m = p.pose(gris, *cadre), np.clip(p.pose(a, *cadre), 0, 1)
        d = np.clip((1 - (.7 * niveaux(g, m, 1.5, 98.5, .85) + .42 * contraste_local(g, m, 24 * p.S))) * 1.14 - .12, 0, 1)
        m2 = p.decale(m, -9, -7)
        devant = np.clip(cv2.dilate(np.maximum(m, m2), ellipse(max(3, round(11 * p.S) | 1))), 0, 1)  # liseré de papier
        for c in couches:
            couches[c] *= 1 - devant
        couches[BLEU] += d * m
        if encre != BLEU:
            couches[encre] = np.maximum(couches[encre], m2)
    t = p.texte(f'''<p style="left:11.5mm;top:{p.f(15, 11)}mm;font-size:50.6mm;font-weight:880;font-stretch:71%;line-height:1;letter-spacing:-.025em">DOUZE CHATS</p>
<p style="left:13mm;top:{p.f(10.5, 7)}mm;font-size:5.2mm;font-weight:640">Photographies de Karl Forterre</p>''')
    return [(JAUNE, couches[JAUNE]), (ROSE, couches[ROSE]), (BLEU, np.maximum(trame(couches[BLEU], 5.2 * p.S), t))]


def bancs_publics(p):
    """Deux bancs, deux saisons, entre les deux mots du titre."""
    def retouche(a, points, x, y, k, garder):
        """Ajoute au détourage, ou en retire, un polygone relevé à la main."""
        z = Image.new('L', a.shape[::-1], 0)
        ImageDraw.Draw(z).polygon([(x + u * k, y + v * k) for u, v in points], fill=255)
        z = cv2.GaussianBlur(np.asarray(z, np.float32) / 255, (0, 0), 1.5)
        return np.maximum(a, z) if garder else a * (1 - z)

    orange = np.zeros((p.H, p.W), np.float32)
    bleu = orange.copy()
    for numero, x, y, largeur in (('23414383', -70, p.f(50, -20), 1580), ('41205971', -95, p.f(680, 545), 1590)):
        gris, a = p.photo(numero, 3000)
        a = np.clip((a - .45) / .3, 0, 1)
        neige = numero == '41205971'
        if neige:
            z = (300, 1050, 4 / 3)
            a = retouche(a, [(326, 232), (900, 190), (1580, 143), (1572, 190), (1522, 330), (1500, 420), (360, 520), (352, 430), (326, 330)], *z, False)
            a = retouche(a, [(135, 190), (330, 168), (322, 300), (352, 440), (290, 462), (240, 385), (190, 378), (165, 465), (100, 440), (95, 400), (130, 330), (130, 260)], *z, True)
        else:
            z = (150, 1050, 2700 / 1650)
            a = retouche(a, [(50, 95), (85, 95), (85, 225), (92, 300), (78, 342), (55, 342), (48, 230)], *z, True)
            a = retouche(a, [(1542, 95), (1582, 95), (1572, 262), (1535, 256), (1540, 180)], *z, True)
        g, m = p.pose(gris, x, y, largeur), np.clip(p.pose(a, x, y, largeur), 0, 1)
        n = niveaux(g, m, 1, 99)
        d = np.clip(1 - (.7 * n + .42 * contraste_local(g, m, 26 * p.S)), 0, 1)
        # le banc d'automne en aplat orange ; sous la neige, l'orange ne reste que dans les ombres
        orange = np.maximum(orange, p.decale(np.clip(1 - n * 1.5, 0, 1) * m if neige else m, -13, -10))
        bleu = np.maximum(bleu, (np.clip(d + .06, 0, 1) if neige else d) * m)
    gros = 'font-size:62mm;font-weight:880;font-stretch:84%;line-height:.9;letter-spacing:-.03em'
    t = p.texte(f'''<p style="left:12.5mm;top:{p.f(12, 9)}mm;{gros}">BANCS</p><p style="right:12.5mm;bottom:{p.f(9, 6)}mm;{gros}">PUBLICS</p>
<p style="right:13mm;top:{p.f(17.5, 14.5)}mm;text-align:right;font-size:5.4mm;font-weight:640;line-height:1.36">Photographies<br>de Karl Forterre</p>''')
    return [(ORANGE, orange), (BLEU, np.maximum(trame(bleu, 5.4 * p.S), t))]


MODELES = {'douze-chats': douze_chats, 'bancs-publics': bancs_publics}


def main(travail, format_='reseaux', seule=None):
    t = Path(travail).resolve()
    t.mkdir(parents=True, exist_ok=True)
    srgb = ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
    for nom, modele in MODELES.items():
        if seule and nom != seule:
            continue
        p = Page(t, format_)
        im = imprime(modele(p), p.mm)
        if p.reseaux:
            sortie = DEPOT / 'vitrine' / 'statique' / 'affiches' / f'{nom}.jpg'
            for qualite in range(92, 60, -2):
                im.save(sortie, quality=qualite, optimize=True, progressive=True)
                if sortie.stat().st_size <= 930_000:
                    break
        else:
            sortie = t / f'{nom}-{format_}.pdf'
            if format_ == 'a3':  # composée avec son fond perdu, puis rognée
                b = round(p.F * p.mm)
                im = im.crop((b, b, im.width - b, im.height - b))
            im.save(sortie, 'PDF', resolution=im.width / (297 if format_ == 'a3' else 303) * 25.4, quality=92, title=nom, author='Karl Forterre', icc_profile=srgb)
        print(sortie, im.size, f'{sortie.stat().st_size // 1000} Ko')


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(*sys.argv[1:])
