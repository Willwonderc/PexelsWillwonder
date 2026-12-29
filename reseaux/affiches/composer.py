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
CHROMIUM = '/opt/pw-browsers/chromium'  # celui des sessions ; ailleurs, celui de Playwright
DEPOT = Path(__file__).resolve().parents[2]
KF, KFS = 'Photographie de Karl Forterre', 'Photographies de Karl Forterre'


class Page:
    """Une affiche dans un format : L × H en mm, F = fond perdu."""
    def __init__(self, travail, format_):
        self.t, self.reseaux, self.F = travail, format_ == 'reseaux', 3 if format_ == 'imprimeur' else 0
        self.L, self.H = 297, 371.25 if self.reseaux else 420

    def f(self, a3, reseaux):
        return reseaux if self.reseaux else a3

    def source(self, numero):
        """La photo d'origine, téléchargée la première fois."""
        source = self.t / f'{numero}.jpg'
        if not source.exists():
            subprocess.run(['curl', '-sf', '-m', '120', '-o', source, f'https://images.pexels.com/photos/{numero}/pexels-photo-{numero}.jpeg'], check=True)
        return source

    def pose(self, numero, x, y, largeur, cadre=None, fichier=None):
        """Photo de « largeur » mm, son coin en (x, y), vue dans le cadre (x, y, l, h) ou entière.
        Un cadre qui touche le bord de la page va jusqu'au fond perdu, la photo un peu agrandie s'il le faut."""
        source, F = self.source(numero), self.F
        a, b = Image.open(source).size
        h = largeur * b / a
        cx, cy, cl, ch = cadre or (x, y, largeur, h)
        x0, y0 = cx - F * (cx <= 0), cy - F * (cy <= 0)
        x1, y1 = cx + cl + F * (cx + cl >= self.L), cy + ch + F * (cy + ch >= self.H)
        if cadre:
            mx, my = cx + cl / 2, cy + ch / 2
            k = max(1, (mx - x0) / (mx - x), (x1 - mx) / (x + largeur - mx), (my - y0) / (my - y), (y1 - my) / (y + h - my))
            x, y, largeur, h = mx - (mx - x) * k, my - (my - y) * k, largeur * k, h * k
        return (f'<div class="a" style="left:{x0:.3f}mm;top:{y0:.3f}mm;width:{x1 - x0:.3f}mm;height:{y1 - y0:.3f}mm;overflow:hidden">'
                f'<img class="a" src="{fichier or source.name}" style="left:{x - x0:.3f}mm;top:{y - y0:.3f}mm;width:{largeur:.3f}mm;height:{h:.3f}mm"></div>')

    def photo(self, numero, largeur, fx, fy, y=0, masque='', fichier=None):
        """Photo de « largeur » mm, de y jusqu'au bas ; (fx, fy) : son point placé au centre du cadre."""
        source = self.source(numero)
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


def voile(p, corps, degrade):
    """Un calque de la page entière, fond perdu compris, qui s'efface selon un dégradé."""
    return (f'<div class="a" style="inset:{-p.F}mm;-webkit-mask-image:{degrade};mask-image:{degrade}">'
            f'<div class="a" style="left:{p.F}mm;top:{p.F}mm;width:{p.L}mm;height:{p.H}mm">{corps}</div></div>')


def niort_hiver(p):
    """Huit photos de Niort sous le givre et la neige, autour du nom de la ville."""
    y1, l1, y2, h2, y3 = p.f((7.9, 203.2, 200.1, 88.6, 290.8), (7.5, 172, 177, 78.5, 257.6))
    corps = p.pose('41023511', (297 - l1) / 2, y1, l1)
    for y, h, numeros in ((y2, h2, ('41490532', '40970964', '41076613', '41342596')), (y3, 76.65, ('41205971', '40970963', '41345614'))):
        largeurs = [h * a / b for a, b in (Image.open(p.source(n)).size for n in numeros)]
        x = (297 - sum(largeurs) - 1.8 * (len(numeros) - 1)) / 2
        for n, l in zip(numeros, largeurs):
            corps += p.pose(n, x, y, l)
            x += l + 1.8
    return (corps + f'<h1 class="a b">Niort</h1><p class="a l" style="left:8mm">Sous le givre et la neige</p><p class="a l" style="right:8mm">{KFS}</p>',
            f'body{{background:#fff}}h1{{left:0;width:297mm;top:{p.f(138.8, 117.5)}mm;text-align:center;font-size:{p.f(60.5, 55)}mm;line-height:1.1}}'
            f'p{{bottom:{p.f(17.7, 10)}mm}}h1,p{{color:#3e4a62}}')


def eclipse(p):
    """Trois phases, la totalité, la date."""
    def rond(numero, x, y, largeur, cx, cy, plein, bord):
        return voile(p, p.pose(numero, x, y, largeur), f'radial-gradient(circle at {cx + p.F}mm {cy + p.F}mm,#000 {plein}mm,transparent {bord}mm)')
    k, d = p.f(1, .86), p.f(0, -14)
    corps = rond('38995522', 148.5 - 173.6 * k, p.f(205.5, 181.5) - 200.5 * k, 323.9 * k, 148.5, p.f(205.5, 181.5), 76 * k, 137 * k)
    for numero, x, y, largeur, cx in (('38993391', -8.6, -2.2, 104, 51.5), ('38993497', 95.9, 13.8, 106, 148), ('38993636', 185.8, -4.1, 106, 244.3)):
        corps += rond(numero, x, y + d, largeur, cx, 61.5 + d, 20, 35.5)
    return (corps + '<h1 class="a b">12 août 2026</h1><p class="a l" style="left:18mm">Éclipse totale de Soleil,<br>vue de Galice</p>'
            '<p class="a l" style="right:18mm;text-align:right">Photographies<br>de Karl Forterre</p>',
            f'body{{background:#0a0906}}h1{{left:0;width:297mm;top:{p.f(335.6, 295)}mm;text-align:center;font-size:34.9mm;line-height:1.2;color:#f8d18e}}'
            f'p{{bottom:{p.f(17, 11)}mm;color:#c9a565}}')


def estran(p):
    """Une silhouette au milieu du vide."""
    return (p.pose('34762321', 0, p.f(-25.4, -48), 297, (0, 0, 297, p.H)) + '<h1 class="a k">Estran</h1>'
            '<p class="a k" style="left:17.5mm">Une personne seule, pieds nus, à marée basse</p><p class="a k" style="right:17.5mm">Karl Forterre</p>',
            f'h1{{left:15.4mm;top:{p.f(14, 10)}mm;font-size:47mm;font-weight:300;font-stretch:125%;line-height:1;letter-spacing:-.058em}}'
            f'p{{top:{p.f(66.5, 60)}mm;font-size:{p.f(4.6, 5.4)}mm;font-weight:500;font-stretch:110%}}h1,p{{color:#262d47}}')


def chausey(p):
    """La tour du Loup, seule en mer ; sous la photo, l'eau du premier plan est prolongée, puis s'assombrit."""
    l, x = p.f(297, 330), p.f(0, -24)
    h, e = l * 2 / 3, l * .087  # hauteur de la photo, et de la bande d'eau sans la tour ni son reflet
    source, d = p.source('34894953').name, 'linear-gradient(#000,rgba(0,0,0,.75) 28%,rgba(0,0,0,.3) 65%,transparent)'
    mer = f'<div class="a" style="left:{-p.F}mm;right:{-p.F}mm;top:{h - .2:.2f}mm;height:{4 * e:.2f}mm;-webkit-mask-image:{d};mask-image:{d}">'
    for i, (sens, dx, plus) in enumerate((('top:0;transform:scaleY(-1)', 0, 0), ('bottom:0', -40, 60), ('top:0;transform:scaleY(-1)', -40, 60), ('bottom:0', -15, 40))):
        mer += (f'<div class="a" style="left:0;right:0;top:{i * (e - .05):.2f}mm;height:{e:.2f}mm;overflow:hidden">'
                f'<img class="a" src="{source}" style="{sens};left:{x + dx}mm;width:{l + plus + 2 * p.F}mm;height:{h}mm"></div>')
    return (mer + '</div>' + p.pose('34894953', x, 0, l, (0, 0, 297, h)) + '<h1 class="a k">Chausey</h1>'
            f'<p class="a k" style="left:17.5mm">Le phare du Loup, dans la brume</p><p class="a k" style="right:17.5mm">{KF}</p>',
            f'body{{background:linear-gradient(#6f8c99 {h + p.F:.1f}mm,#2c4654)}}h1{{left:126.7mm;top:{p.f(29.6, 31)}mm;font-size:32.1mm;font-weight:480;'
            f'font-stretch:125%;line-height:1;letter-spacing:-.055em;color:#263849}}p{{bottom:{p.f(16, 12)}mm;font-size:{p.f(4.6, 5.4)}mm;font-weight:500;font-stretch:110%;color:#e6edf0}}')


def nocturnes(p):
    """Le ciel rouge d'un 14 Juillet, puis la nuit."""
    d, F = p.f(0, -32), p.F
    return (voile(p, p.pose('12956180', -92.2, 16.9 + d, 559.9), f'linear-gradient(transparent {50 + d + F}mm,#000 {p.f(116, 84) + F}mm,#000 {235 + d + F}mm,transparent {268 + d + F}mm)')
            + '<h1 class="a b">Nocturnes<br>républicains</h1><p class="a l" style="left:18mm">Niort, un soir<br>de 14 Juillet</p>'
            '<p class="a l" style="right:18mm;text-align:right">Photographie<br>de Karl Forterre</p>',
            f'body{{background:#030303}}h1{{left:0;width:297mm;top:{p.f(268, 232)}mm;text-align:center;font-size:40mm;line-height:1.035;color:#ee5b3d}}'
            f'p{{bottom:{p.f(16.5, 11)}mm;color:#c25b45}}')


def il_fait_sa_ronde(p):
    """Le chat géant du quartier ; les plaques des voitures sont floutées."""
    flou = p.t / 'ronde-plaques.jpg'
    if not flou.exists():
        im = Image.open(p.source('10368253')).convert('RGB')
        for coins in (((1152, 2290), (1238, 2282), (1240, 2302), (1154, 2307)), ((2641, 2127), (2723, 2129), (2726, 2156), (2643, 2156))):
            z = (min(x for x, _ in coins), min(y for _, y in coins), max(x for x, _ in coins), max(y for _, y in coins))
            plaque = Image.new('L', im.size, 0)
            ImageDraw.Draw(plaque).polygon(coins, fill=255)
            lisse = im.crop(z).resize((3, 1), Image.BOX).resize((z[2] - z[0], z[3] - z[1]), Image.BICUBIC)  # trois taches de couleur
            im.paste(lisse, z, plaque.crop(z).filter(ImageFilter.GaussianBlur(1)))
        im.save(flou, quality=95)
    bas = p.f(351.6, 304)
    k = bas / 351.6
    return (p.pose('10368253', p.f(-145.4, -115.4), -3.9 * k, 489.8 * k, (0, 0, 297, bas), flou.name)
            + f'<div class="a" style="left:{-p.F}mm;right:{-p.F}mm;top:{bas}mm;bottom:{-p.F}mm;background:#14181d"></div><h1 class="a k">IL FAIT SA RONDE</h1>'
            f'<p class="a k" style="left:15mm">Vu au ras du bitume</p><p class="a k" style="right:15mm">{KF}</p>',
            f'h1{{left:0;width:297mm;top:{bas + p.f(5, 3)}mm;text-align:center;white-space:nowrap;font-size:47mm;font-weight:800;font-stretch:62%;line-height:1;'
            f'letter-spacing:-.012em;color:#f5efe8}}p{{bottom:{p.f(10, 8)}mm;font-size:{p.f(4.8, 5.6)}mm;font-weight:450;font-stretch:108%;color:#b0b5bb}}')


MODELES = {'niort-brume': niort_brume, 'niort-fleche': niort_fleche, 'les-chiens-aboient': les_chiens_aboient, 'chut': chut,
           'niort-hiver': niort_hiver, 'eclipse': eclipse, 'estran': estran, 'chausey': chausey, 'nocturnes': nocturnes, 'il-fait-sa-ronde': il_fait_sa_ronde}


def main(travail, format_='reseaux', seule=None):
    t = Path(travail).resolve()
    t.mkdir(parents=True, exist_ok=True)
    srgb = ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
    with sync_playwright() as pw:
        navigateur = pw.chromium.launch(executable_path=CHROMIUM if Path(CHROMIUM).exists() else None)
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
