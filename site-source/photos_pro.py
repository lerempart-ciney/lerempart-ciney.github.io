"""Photos professionnelles du gîte 1 (reportage Ardennes-Étape) et retouche légère des photos au téléphone.

Usage : python3 photos_pro.py /chemin/vers/hd   (dossier avec 01.jpg ... 80.jpg, numéros de la fiche)
- Crée site/assets/img/pro-NN-{640,1375}.webp : la photo n'est ni recadrée ni modifiée (le logo reste).
- Crée site/assets/img/<clé>-r-{640,1280,2000}.webp : balance des blancs, lumière et contraste doux.
- Écrit contenu/photos-pro.json (lu par build.py) et met à jour imgmeta.json.
L'appli voyageurs garde ses propres photos (assets/photos-gites.js) : rien ne change pour elle.
"""
import json, os, sys
from PIL import Image, ImageFilter, ImageOps, ImageStat

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'site', 'assets', 'img')

# Pièce -> [(numéro de la fiche, légende)] ; une clé en texte = photo au téléphone conservée.
G1 = [
 ('Jardin et terrasse', [(1, "cour intérieure, pelouse et façades de pierre"), (72, "transats et parasol sur la pelouse"), (74, "transats face à la ferme"), (75, "grandes tables devant la façade"), (9, "table, parasol et coin barbecue"), (73, "terrasse et coin barbecue"), (8, "table sur l'allée pavée"), (10, "transats le long du mur fleuri"), (71, "escalier de pierre et massifs fleuris")]),
 ('Entrée', [(14, "passage de pierre vers le séjour"), 'g1-entree-01', 'g1-entree-02', 'g1-entree-03']),
 ('Séjour et salle à manger', [(19, "grand salon sous les voûtains de brique"), (4, "salon et cheminée"), (15, "canapés et mur de pierre"), (17, "salon et coin TV"), (20, "table dressée pour douze"), (21, "table et mur de pierre"), (22, "salle à manger"), (16, "jeu d'échecs et verres sur la table basse"), (18, "coin lecture près de la fenêtre"), 'g1-salle-a-manger-et-salon-06']),
 ('Cuisine', [(23, "îlot et voûtains de brique"), (27, "îlot dressé pour le petit-déjeuner"), (26, "îlot et fours encastrés"), (24, "plan de travail"), (25, "machine à café à grains"), 'g1-cuisine-02']),
 ('Salle de jeux', [(11, "volume ouvert et escalier"), (6, "flipper et kicker"), (12, "kicker et tabourets"), (13, "flipper et kicker, détail")]),
 ('Bibliothèque et billard', [(5, "billard et grande bibliothèque"), (45, "billard et tableau"), (46, "bibliothèque et canapé")]),
 ('Piscine et sauna', [(2, "piscine intérieure"), (30, "piscine et escalier"), (29, "bassin vu depuis les fauteuils"), (31, "fauteuils au bord de l'eau"), (3, "sauna")]),
 ('Chambre 1', [(34, "lit double et niche murale"), (33, "lit double et rangements"), (37, "armoire et TV"), (38, "penderie avec fer et planche à repasser"), (35, "salle de bain, baignoire et vasque"), (36, "salle de bain, douche et baignoire")]),
 ('Chambre 2', [(39, "lit double"), (41, "bureau et TV"), (40, "lit et fenêtre"), (43, "salle de bain, douche"), (42, "salle de bain, vasque")]),
 ('Chambre 3', [(57, "lit double et décoration murale"), (53, "lit double et bureau"), (55, "bureau et TV"), (54, "lit et fenêtre cintrée"), (56, "salle de bain, douche et vasque")]),
 ('Chambre 4', [(61, "lit double et mur de pierre"), (60, "chambre sous les toits"), (64, "miroir et console"), (63, "salle de bain, vasque"), (62, "salle de bain, baignoire")]),
 ('Chambre 5', [(65, "chambre sous les toits"), (66, "lit double"), (67, "miroir et accès à la salle de bain"), (68, "salle de bain, douche et vasque")]),
 ('Chambre 6', [(47, "charpente apparente et grand volume"), (7, "lit double sous la charpente"), (52, "coin salon"), (49, "canapé"), (48, "lit et coin café"), (50, "salle de bain, vasque"), (51, "salle de bain, douche")]),
 ('Buanderie', [(28, "lave-linge et sèche-linge")]),
]
DOMAINE = {69: "Allée pavée entre les bâtiments de pierre de la ferme", 70: "La cour intérieure et ses façades de pierre",
           76: "Parking et façade arrière du domaine", 78: "Emplacements de parking le long de la haie",
           79: "Borne de recharge pour voitures électriques", 80: "Portail d'entrée du domaine"}

def slug(s):
    import re, unicodedata
    return re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()).strip('-')

def ecrire(im, k, tailles, q):
    for t in tailles:
        c = im.copy(); c.thumbnail((t, t), Image.LANCZOS)
        c.save(os.path.join(OUT, f'{k}-{t}.webp'), 'WEBP', quality=q, method=6)

def og(im, k):
    ImageOps.fit(im, (1200, 630), Image.LANCZOS).save(os.path.join(OUT, f'{k}-og.jpg'), quality=84, optimize=True)

def retouche(im):
    """Correction douce et globale : aucun objet n'est ajouté, retiré ou déplacé."""
    r, v, b = ImageStat.Stat(im).mean
    m = (r + v + b) / 3
    im = Image.merge('RGB', [c.point(lambda x, f=1 + .35 * (m / n - 1): min(255, int(x * f + .5))) for c, n in zip(im.split(), (r, v, b))])
    im = ImageOps.autocontrast(im, cutoff=(.3, .3), preserve_tone=True)
    lum = ImageStat.Stat(im.convert('L')).mean[0]
    g = max(.78, min(1, 1 - (128 - lum) / 220)) if lum < 128 else 1
    im = im.point([int(255 * (x / 255) ** g + .5) for x in range(256)] * 3)
    return im.filter(ImageFilter.UnsharpMask(1.2, 45, 2))

def main(src):
    meta = json.load(open(os.path.join(HERE, 'imgmeta.json')))
    base = json.load(open(os.path.join(HERE, 'contenu', 'photos.json'), encoding='utf-8'))
    alts = {p['k']: p['alt'] for g in base.values() for r in g for p in r['photos']}
    def pro(n):
        k = f'pro-{n:02d}'
        im = Image.open(os.path.join(src, f'{n:02d}.jpg')).convert('RGB')
        ecrire(im, k, (640, 1375), 84); og(im, k); meta[k] = list(im.size)
        return k
    def tel(k):
        im = retouche(Image.open(os.path.join(OUT, f'{k}-2000.webp')).convert('RGB')) if os.path.exists(os.path.join(OUT, f'{k}-2000.webp')) else retouche(Image.open(os.path.join(OUT, f'{k}-1280.webp')).convert('RGB'))
        ecrire(im, k + '-r', [t for t in (640, 1280, 2000) if t <= max(im.size)], 78); meta[k + '-r'] = list(im.size)
        return k + '-r'
    g1 = []
    for nom, ph in G1:
        photos = []
        for x in ph:
            if isinstance(x, str): photos.append({'k': tel(x), 'alt': alts[x]})
            else: photos.append({'k': pro(x[0]), 'alt': f'Gîte 1 · {nom} : {x[1]}'})
        g1.append({'nom': nom, 'slug': slug(nom), 'photos': photos})
    g2 = [{'nom': r['nom'], 'slug': r['slug'], 'photos': [{'k': tel(p['k']), 'alt': p['alt']} for p in r['photos']]} for r in base['2']]
    for k in ('gite-2-01', 'gite-2-02', 'gite-2-03'): 
        tel(k); og(Image.open(os.path.join(OUT, f'{k}-r-1280.webp')).convert('RGB'), k + '-r')
    # Accueil sur téléphone : partie de la photo n° 1, en hauteur.
    im = Image.open(os.path.join(src, '01.jpg')).convert('RGB'); w, h = im.size
    im = im.crop((int(w * .06), 0, int(w * .06) + int(h * .8), h)); ecrire(im, 'pro-01p', (640, 917), 84); meta['pro-01p'] = list(im.size)
    dom = {pro(n): a for n, a in DOMAINE.items()}
    json.dump(meta, open(os.path.join(HERE, 'imgmeta.json'), 'w'))
    json.dump({'1': g1, '2': g2, 'domaine': dom}, open(os.path.join(HERE, 'contenu', 'photos-pro.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('ok', sum(len(r['photos']) for r in g1), 'photos gîte 1,', sum(len(r['photos']) for r in g2), 'photos gîte 2')

if __name__ == '__main__':
    main(sys.argv[1])
