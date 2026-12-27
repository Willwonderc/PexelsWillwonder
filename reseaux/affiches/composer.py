#!/usr/bin/env python3
"""Programme de session : compose les affiches de Karl (une photo, un titre), à partir des photos
d'origine de Pexels, en trois formats :
  reseaux    4:5, 1440 × 1800, JPEG de moins de 930 Ko : vitrine/statique/affiches/ (affiches.csv)
  a3         A3 à 300 points par pouce, PDF
  imprimeur  A3 avec 3 mm de fond perdu, PDF

Usage : python3 composer.py <dossier de travail, hors du dépôt> [reseaux|a3|imprimeur] [nom de l'affiche]
Il faut Pillow, Playwright (Chromium) et, dans le dossier de travail, les polices libres (SIL OFL) :
  npm i @fontsource-variable/bodoni-moda@5 @fontsource-variable/archivo@5

Règles de Karl (28 décembre 2026) : une seule idée par affiche, peu de photos, le titre fait partie de
l'image. Une affiche ne va jamais sur Pexels (aucun texte sur les fichiers qui y sont destinés).
Ajouter un modèle : une fonction dans MODELES ; « f » donne les valeurs (A3, 4:5)."""
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageChops, ImageCms, ImageDraw, ImageFilter
from playwright.sync_api import sync_playwright

Image.MAX_IMAGE_PIXELS = None
DEPOT = Path(__file__).resolve().parents[2]
KF = 'Photographie de Karl Forterre'


class Page:
    """Une affiche dans un format : L × H en mm, F = fond perdu."""
    def __init__(self, travail, format_):
        self.t, self.reseaux, self.F = travail, format_ == 'reseaux', 3 if format_ == 'imprimeur' else 0
        self.L, self.H = 297, 371.25 if self.reseaux else 420

    def f(self, a3, reseaux):
        return reseaux if self.reseaux else a3

    def photo(self, numero, largeur, fx, fy, y=0, masque='', fichier=None):
        """Photo de « largeur » mm, de y jusqu'au bas ; (fx, fy) : son point placé au centre du cadre."""
        source = self.t / f'{numero}.jpg'
        if not source.exists():
            subprocess.run(['curl', '-sf', '-m', '120', '-o', source, f'https://images.pexels.com/photos/{numero}/pexels-photo-{numero}.jpeg'], check=True)
        a, b = Image.open(source).size
        F, haut, h = self.F, 0 if y else self.F, self.H - y
        w2, h2 = self.L + 2 * F, h + haut + F
        # le fond perdu agrandit un peu la photo s'il le faut, sans laisser de bord vide
        largeur = max(largeur, w2 + .2, (h2 + .2) * a / b)
        hp = largeur * b / a
        x0 = min(0, max(w2 - largeur, w2 / 2 - fx * largeur))
        y0 = min(0, max(h2 - hp, h / 2 + haut - fy * hp))
        return (f'<div class="a" style="left:{-F}mm;top:{y - haut}mm;width:{w2}mm;height:{h2}mm;overflow:hidden;{masque}">'
                f'<img class="a" src="{fichier or source.name}" style="left:{x0:.3f}mm;top:{y0:.3f}mm;width:{largeur:.3f}mm;height:{hp:.3f}mm"></div>')

    def html(self, corps, css):
        police = 'node_modules/@fontsource-variable'
        return f'''<!doctype html><html lang="fr"><meta charset="utf-8"><style>
@font-face{{font-family:Bodoni;src:url({police}/bodoni-moda/files/bodoni-moda-latin-standard-normal.woff2);font-weight:400 900}}
@font-face{{font-family:Bodoni;font-style:italic;src:url({police}/bodoni-moda/files/bodoni-moda-latin-standard-italic.woff2);font-weight:400 900}}
@font-face{{font-family:Archivo;src:url({police}/archivo/files/archivo-latin-standard-normal.woff2);font-weight:100 900;font-stretch:62% 125%}}
*{{box-sizing:border-box;margin:0;padding:0}}html,body{{width:{self.L + 2 * self.F}mm;height:{self.H + 2 * self.F}mm;overflow:hidden}}
#c{{position:absolute;left:{self.F}mm;top:{self.F}mm;width:{self.L}mm;height:{self.H}mm}}.a{{position:absolute}}
.b{{font-family:Bodoni;font-variation-settings:'opsz' 28;font-weight:400}}.k{{font-family:Archivo}}
.l{{font:italic 500 {self.f(5.6, 6.6)}mm/1.35 Bodoni;font-variation-settings:'opsz' 11}}{css}</style><body><div id="c">{corps}</div></body></html>'''


def fondu(debut, fin):
    return f'-webkit-mask-image:linear-gradient({debut},{fin});mask-image:linear-gradient({debut},{fin})'


def niort_brume(p):
    """Le nom de la ville se dissout dans le brouillard."""
    return (p.photo('40970964', p.f(316, 302), .5, p.f(.5, .52)) + '<h1 class="a b">Niort</h1>'
            f'<p class="a l" style="left:15mm">La Sèvre, un matin de brouillard</p><p class="a l" style="right:15mm">{KF}</p>',
            f'h1{{left:0;width:297mm;top:{p.f(14, 3)}mm;text-align:center;font-size:{p.f(108, 106)}mm;line-height:1.3;letter-spacing:-.01em;'
            f'color:#4b3f3a;{fondu("#000 38%", "rgba(0,0,0,0) 86%")}}}p{{bottom:{p.f(13, 11)}mm;color:#f3ece6}}')


def devant_fleche(p):
    """La flèche de Notre-Dame découpée : son contour relevé à la main, plus les crochets, plus sombres que le ciel."""
    sortie = p.t / 'fleche-devant.png'
    if not sortie.exists():
        im = Image.open(p.t / '32419525.jpg').convert('RGB').resize((5200, 7800), Image.LANCZOS)
        w, h = im.size
        ys = [.150, .198, .237, .276, .315, .354, .393, .432, .472]
        gauche = [.568, .556, .550, .543, .536, .526, .518, .508, .499]
        droite = [.577, .589, .595, .602, .609, .616, .622, .627, .634]

        def contour(e):
            m = Image.new('L', (w, h), 0)
            ImageDraw.Draw(m).polygon([((x - e) * w, y * h) for x, y in zip(gauche, ys)]
                                      + [((x + e) * w, y * h) for x, y in list(zip(droite, ys))[::-1]], fill=255)
            return m
        large = contour(.010)
        ImageDraw.Draw(large).rectangle((.565 * w, .107 * h, .587 * w, .152 * h), fill=255)  # le coq
        vert = im.getchannel('G').filter(ImageFilter.GaussianBlur(3))
        ciel = vert.filter(ImageFilter.GaussianBlur(120)).point(lambda v: int(v * .86))
        sombre = ImageChops.subtract(ciel, vert).point(lambda v: 255 if v > 0 else 0)
        im.putalpha(ImageChops.lighter(contour(-.003), ImageChops.darker(sombre, large)).filter(ImageFilter.GaussianBlur(2.5)))
        im.save(sortie, compress_level=1)
    return sortie.name


def niort_fleche(p):
    """La flèche passe devant le nom de la ville."""
    cadre = ('32419525', p.f(300, 300), .5, p.f(.485, .445))
    fond = p.photo(*cadre)
    return (fond + '<h1 class="a k">NIORT</h1>' + p.photo(*cadre, fichier=devant_fleche(p))
            + '<p class="a k" style="left:14mm">Travaux d’église</p><p class="a k" style="right:14mm">Karl Forterre</p>',
            f'h1{{left:-4mm;width:297mm;top:{p.f(57, 52)}mm;text-align:center;font-size:100mm;font-weight:850;font-stretch:84%;line-height:1;'
            f'letter-spacing:-.04em}}p{{top:{p.f(13, 12)}mm;font-size:{p.f(5, 6)}mm;font-weight:600;font-stretch:108%}}h1,p{{color:#fff0ea}}')


def les_chiens_aboient(p):
    """Le proverbe crié, puis dit tout bas à côté du chat."""
    y = p.f(196, 166)
    return (p.photo('12453008', p.f(398.4, 372), .415, p.f(.5, .505), y=y, masque=fondu('transparent', '#000 15%'))
            + '<h1 class="a k">LES<br>CHIENS<br>ABOIENT</h1><p class="a k g">la caravane passe</p><p class="a k d">Karl Forterre</p>',
            f'body{{background:#264759;color:#f2e4cf}}h1{{left:12mm;top:{p.f(12, 9)}mm;font-weight:880;font-stretch:{p.f(80, 84)}%;'
            f'font-size:{p.f(70, 62)}mm;line-height:.87;letter-spacing:{p.f(-.035, -.03)}em}}.g{{left:11.5mm;top:{p.f(380, 334)}mm;font-weight:880;'
            f'font-stretch:80%;font-size:{p.f(28, 27)}mm;line-height:1;letter-spacing:-.03em;white-space:nowrap;color:#1d3f4e}}'
            f'.d{{right:14mm;top:{p.f(15, 12)}mm;font-weight:600;font-size:{p.f(4.6, 5.6)}mm;font-stretch:108%}}')


def chut(p):
    """Un seul mot, à voix basse."""
    return (p.photo('36946795', p.f(330, 316), .52, p.f(.52, .552)) + f'<h1 class="a b">chut.</h1><p class="a l">{KF}</p>',
            f'h1{{right:16mm;bottom:{p.f(58, 47)}mm;font-style:italic;font-size:{p.f(30, 32)}mm;line-height:1}}'
            f'p{{right:16mm;bottom:{p.f(13, 11)}mm}}h1,p{{color:#2a1d14}}')


MODELES = {'niort-brume': niort_brume, 'niort-fleche': niort_fleche, 'les-chiens-aboient': les_chiens_aboient, 'chut': chut}


def main(travail, format_='reseaux', seule=None):
    t = Path(travail).resolve()
    t.mkdir(parents=True, exist_ok=True)
    srgb = ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
    with sync_playwright() as pw:
        navigateur = pw.chromium.launch()
        for nom, modele in MODELES.items():
            if seule and nom != seule:
                continue
            p = Page(t, format_)
            html, png = t / f'{nom}-{format_}.html', t / f'{nom}-{format_}.png'
            html.write_text(p.html(*modele(p)), encoding='utf-8')
            l, h = ((p.L + 2 * p.F) * 96 / 25.4, (p.H + 2 * p.F) * 96 / 25.4)
            page = navigateur.new_page(viewport={'width': int(l) + 1, 'height': int(h) + 1}, device_scale_factor=1440 / l if p.reseaux else 3.125)
            page.goto(html.as_uri())
            page.evaluate('async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>i.decode()))}')
            page.screenshot(path=str(png), clip={'x': 0, 'y': 0, 'width': l, 'height': h})
            page.close()
            im = Image.open(png).convert('RGB')
            if p.reseaux:
                im, sortie = im.resize((1440, 1800), Image.LANCZOS), DEPOT / 'vitrine' / 'statique' / 'affiches' / f'{nom}.jpg'
                for qualite in range(92, 60, -2):
                    im.save(sortie, quality=qualite, optimize=True)
                    if sortie.stat().st_size <= 930_000:
                        break
            else:
                sortie = t / f'{nom}-{format_}.pdf'
                im.save(sortie, 'PDF', resolution=im.width / (p.L + 2 * p.F) * 25.4, quality=93, title=nom, author='Karl Forterre', icc_profile=srgb)
            print(sortie, im.size, f'{sortie.stat().st_size // 1000} Ko')
        navigateur.close()


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(*sys.argv[1:])
