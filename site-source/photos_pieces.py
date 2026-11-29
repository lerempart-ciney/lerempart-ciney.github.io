"""Prépare les photos des pièces (dossier « photos » des ressources) pour le site et l'appli.

Usage : python3 photos_pieces.py /mnt/project-files/photos
- Crée site/assets/img/<clé>-{640,1280,2000}.webp (photos redressées, visages flous si listés).
- Écrit contenu/photos.json (pièces et photos par gîte), met à jour imgmeta.json,
  et écrit ../assets/photos-gites.js pour l'appli voyageurs.
"""
import json, os, re, sys, unicodedata
from PIL import Image, ImageOps, ImageFilter, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else '/mnt/project-files/photos'
OUT = os.path.join(HERE, '..', 'site', 'assets', 'img')
os.makedirs(OUT, exist_ok=True)

# Ordre et nom affiché des pièces. Le gîte 3 est en travaux : pas de photos.
PIECES = {
    '1': ['Entrée', 'Salle à manger et salon', 'Cuisine', 'Salle de jeux', 'Billard', 'Piscine',
          'Chambre 1', 'Chambre 2', 'Chambre 3', 'Chambre 4', 'Chambre 5', 'Chambre 6'],
    '2': ['Salle à manger et salon', 'Cuisine', 'Bibliothèque', 'Dressing',
          'Chambre 1', 'Chambre 2', 'Chambre 3', 'Chambre 4'],
}
NOM = {'Billard': 'Bibliothèque et billard', 'Salle à manger et salon': 'Séjour et salle à manger'}

# Personnes visibles : zone floutée (fractions x0, y0, x1, y1 de l'image redressée).
FLOU = {
    'Gite 1 - Vue billard': (0.355, 0.25, 0.435, 0.315),
    'Gite 1 - Chambre 6 sdb entrée': (0.0, 0.0, 0.095, 0.14),
    'Gite 1 - Cuisine vue fours': (0.21, 0.415, 0.29, 0.515),
    'Gite 2 - Chambre 1 Vue sortie 2': (0.21, 0.485, 0.265, 0.555),
    'Gite 2 - Chambre 1 Vue sdb douche': (0.0, 0.325, 0.055, 0.415),
}

def slug(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')

def legende(stem, g, piece):
    t = re.sub(r'^Gite \d+ - ', '', stem)
    t = re.sub(r'^(Salon - sam|Salon|Sam|Salle de jeux|Cuisine|Piscine|Dressing)\s*', '', t, flags=re.I)
    t = re.sub(r'^Chambre \d+\s*', '', t)
    t = re.sub(r'^sdb \d+ ', 'sdb, ', t)
    t = t.replace('sdb', 'salle de bain').replace('Sdb', 'Salle de bain').replace('sam', 'salle à manger').strip(' -')
    t = t.lower() if t else 'vue d\'ensemble'
    t = t.replace('la vie', '« La vie »').replace('tv', 'TV').replace('vue 1', 'vue d\'ensemble').replace('vue 2', 'vue vers les marches')
    return f"Gîte {g} · {NOM.get(piece, piece)} : {t}"

def ordre(stem):
    s = stem.lower()
    bain = any(w in s for w in ('sdb', 'douche', 'baignoire', 'wc', 'évier'))
    entree = 'entrée' in s and not bain
    return (bain, not entree, s)

meta = json.load(open(os.path.join(HERE, 'imgmeta.json')))
manif = {}
for g, pieces in PIECES.items():
    manif[g] = []
    for piece in pieces:
        d = os.path.join(SRC, f'Gîte {g}', piece)
        if not os.path.isdir(d):
            continue
        stems = sorted((os.path.splitext(f)[0] for f in os.listdir(d) if f.lower().endswith('.jpg')), key=ordre)
        photos = []
        for i, stem in enumerate(stems, 1):
            k = f'g{g}-{slug(piece)}-{i:02d}'
            im = ImageOps.exif_transpose(Image.open(os.path.join(d, stem + '.jpg'))).convert('RGB')
            W, H = im.size
            if stem in FLOU:
                x0, y0, x1, y1 = FLOU[stem]
                box = (int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H))
                # Flou doux : zone floutée collée avec un masque ovale aux bords fondus.
                r = max(8, (box[2] - box[0]) // 5)
                flou = im.crop(box).filter(ImageFilter.GaussianBlur(r))
                masque = Image.new('L', flou.size, 0)
                m = max(2, min(flou.size) // 8)
                ImageDraw.Draw(masque).ellipse((m, m, flou.size[0] - m, flou.size[1] - m), fill=255)
                im.paste(flou, box, masque.filter(ImageFilter.GaussianBlur(m)))
            for size in (640, 1280, 2000):
                c = im.copy()
                c.thumbnail((size, size), Image.LANCZOS)
                c.save(os.path.join(OUT, f'{k}-{size}.webp'), 'WEBP', quality=74, method=5)
            meta[k] = [W, H]
            photos.append({'k': k, 'alt': legende(stem, g, piece), 'w': W, 'h': H})
            print(k, stem, W, H, '(flou)' if stem in FLOU else '')
        manif[g].append({'piece': piece, 'nom': NOM.get(piece, piece), 'slug': slug(piece), 'photos': photos})

json.dump(meta, open(os.path.join(HERE, 'imgmeta.json'), 'w'))
json.dump(manif, open(os.path.join(HERE, 'contenu', 'photos.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
# Appli voyageurs : mêmes fichiers, servis depuis site/assets/img.
appli = {g: [{'p': x['piece'], 'f': [[ph['k'], ph['w'], ph['h']] for ph in x['photos']]} for x in v] for g, v in manif.items()}
with open(os.path.join(HERE, '..', 'assets', 'photos-gites.js'), 'w', encoding='utf-8') as f:
    f.write('/* Généré par site-source/photos_pieces.py : photos des pièces par gîte. */\n')
    f.write('window.RP = window.RP || {};\nRP.photosGites = ' + json.dumps(appli, ensure_ascii=False) + ';\n')
print('ok', sum(len(x['photos']) for v in manif.values() for x in v))
