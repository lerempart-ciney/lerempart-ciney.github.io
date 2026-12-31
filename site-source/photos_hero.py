"""Grandes photos plein écran (accueil, gîte 1, piscine), plus nettes sur téléphone et grand écran.

  python3 photos_hero.py DOSSIER_ORIGINAUX DOSSIER_AGRANDIS
  python3 photos_hero.py PHOTO_GITE_2

Les originaux font 1375 x 917 ; un iPhone a besoin d'environ 2300 points de haut. DOSSIER_AGRANDIS contient les
mêmes photos agrandies 4 fois avec Real-ESRGAN (NN.jpg). On garde les couleurs exactes de l'original et une part
de sa matière, puis on écrit hero-NN-2400.webp (paysage) et hero-NN-p-{1000,1450}.webp (portrait, téléphone).
"""
import os, sys
import numpy as np
from PIL import Image, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site', 'assets', 'img')
# centre horizontal du cadrage portrait
CENTRE = {'01': .327, '02': .5, '19': .5, '20': .5, '74': .5, '30': .5}

def fusion(o, g):
    W, H = 3300, 2200
    o = o.resize((W, H), Image.LANCZOS); g = g.resize((W, H), Image.LANCZOS)
    f = lambda i: np.asarray(i, np.float32)
    flou = ImageFilter.GaussianBlur(18)
    r = .75 * f(g) + .25 * f(o)
    r += f(o.filter(flou)) - f(Image.fromarray(r.clip(0, 255).astype('uint8')).filter(flou))  # couleurs de l'original
    return Image.fromarray(r.clip(0, 255).astype('uint8'))

def gite2(src):
    """Ouverture du gîte 2 (choix de Sacha, 31/12) : table ovale, photo de téléphone en pleine taille (3024 x 4032)."""
    from PIL import ImageOps
    from photos_pro import retouche, og
    im = retouche(ImageOps.exif_transpose(Image.open(src)).convert('RGB'))
    pa = im.crop((0, 1050, 3024, 3066))
    for l in (640, 1375, 2400): pa.resize((l, round(l * 2 / 3)), Image.LANCZOS).save(os.path.join(OUT, f'hero-g2-{l}.webp'), quality=78, method=6)
    po = im.crop((60, 0, 2720, 4032))
    for l in (1000, 1450): po.resize((l, round(l * 4032 / 2660)), Image.LANCZOS).save(os.path.join(OUT, f'hero-g2-p-{l}.webp'), quality=78, method=6)
    og(pa, 'g2-salle-a-manger-et-salon-04-r')

if __name__ == '__main__':
    if len(sys.argv) == 2: gite2(sys.argv[1]); sys.exit()
    for n, c in CENTRE.items():
        im = fusion(Image.open(os.path.join(sys.argv[1], n + '.jpg')).convert('RGB'), Image.open(os.path.join(sys.argv[2], n + '.jpg')).convert('RGB'))
        im.resize((2400, 1600), Image.LANCZOS).save(os.path.join(OUT, f'hero-{n}-2400.webp'), quality=80, method=6)
        w, h = im.size; l = 1450; x = max(0, min(w - l, int(c * w - l / 2)))
        po = im.crop((x, 0, x + l, h))
        po.save(os.path.join(OUT, f'hero-{n}-p-1450.webp'), quality=78, method=6)
        po.resize((1000, round(h * 1000 / l)), Image.LANCZOS).save(os.path.join(OUT, f'hero-{n}-p-1000.webp'), quality=78, method=6)
        print(n, [os.path.getsize(os.path.join(OUT, f'hero-{n}-{s}.webp')) // 1024 for s in ('2400', 'p-1450', 'p-1000')], 'Ko', flush=True)
