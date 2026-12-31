"""Photos de l'appli voyageurs : mêmes photos et mêmes pièces que le site officiel.

Usage : python3 photos_appli.py  (après photos_pro.py)
Lit contenu/photos-pro.json et écrit ../assets/photos-gites.js. Ensuite, changer le « ?v= » de ce fichier dans ../index.html.
Photos « pro-NN » : tailles 640 et 1375. Les autres : 640, 1280 et 2000.
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, '..', 'site', 'assets', 'img')
pro = json.load(open(os.path.join(HERE, 'contenu', 'photos-pro.json'), encoding='utf-8'))
meta = json.load(open(os.path.join(HERE, 'imgmeta.json')))
appli = {}
for g in ('1', '2'):
    appli[g] = [{'p': r['nom'], 'f': [[x['k'], *meta[x['k']]] for x in r['photos']]} for r in pro[g]]
    for r in appli[g]:
        for k, *_ in r['f']:
            for t in ((640, 1375) if k.startswith('pro-') else (640, 1280, 2000)):
                assert os.path.exists(os.path.join(IMG, f'{k}-{t}.webp')), f'{k}-{t}'
with open(os.path.join(HERE, '..', 'assets', 'photos-gites.js'), 'w', encoding='utf-8') as f:
    f.write('/* Généré par site-source/photos_appli.py : photos des pièces par gîte (les mêmes que le site officiel). */\n')
    f.write('window.RP = window.RP || {};\nRP.photosGites = ' + json.dumps(appli, ensure_ascii=False) + ';\n')
print({g: sum(len(r['f']) for r in appli[g]) for g in appli})
