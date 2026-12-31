#!/usr/bin/env python3
"""Les Remparts · générateur du site officiel.

Lit contenu/*.json et écrit des pages HTML statiques dans ../out (ou un dossier donné).
    python3 build.py            -> out/ (adresses propres : /gites/gite-1/)
    python3 build.py --preview  -> preview/ (liens vers .../index.html, pour un aperçu sans serveur)
Seule dépendance : Pillow (aperçus des grandes photos). Les textes des pages sont dans ce fichier ; les données dans contenu/.
"""
import base64, io, json, os, shutil, sys, html, re
from PIL import Image
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
PREVIEW = '--preview' in sys.argv
OUT = os.path.join(HERE, '..', 'site-preview' if PREVIEW else 'site')
C = lambda f: json.load(open(os.path.join(HERE, 'contenu', f), encoding='utf-8'))
import hashlib
# Version des fichiers style/script dans les liens (?v=...) : le navigateur prend la nouvelle version dès qu'un fichier change
VER = {f: hashlib.sha1(open(os.path.join(HERE, 'assets', f), 'rb').read()).hexdigest()[:8] for f in ('site.css', 'site.js')}
S, G, R = C('site.json'), C('gites.json'), C('region.json')
TOT = sum(g['personnes'] for g in G); CH = sum(g['chambres'] for g in G); SDB = sum(g['sdb'] for g in G)
from urllib.parse import quote as _q
GUIDE_MSG = _q("Bonjour, je séjourne aux Remparts. Pourriez-vous m'envoyer le lien de mon guide du séjour ?\n\nNom de la réservation : \nGîte (1, 2, 3 ou domaine entier) : \nDate d'arrivée : \nDate de départ : \nLangue du guide (FR, NL, EN, DE, ES) : \nMerci !")
IMG = json.load(open(os.path.join(HERE, 'imgmeta.json')))
E = html.escape
TODAY = date.today().isoformat()

# ---------- dessins au trait (même style que l'appli voyageurs) ----------
DESSINS = {
 'ferme': '<path d="M8 96h104"/><path d="M14 96V58l20-16 20 16v38"/><path d="M54 96V50h52v46"/><path d="M50 50l30-22 30 22"/><path d="M24 96V76h20v20"/><path d="M68 96V72a8 8 0 0 1 16 0v24"/><path d="M92 64h8v10h-8z"/><path d="M60 64h0"/><path d="M28 62h12"/>',
 'lit': '<path d="M14 92V40"/><path d="M106 92V64"/><path d="M14 74h92"/><path d="M14 64h92"/><path d="M22 64v-8a6 6 0 0 1 6-6h22a6 6 0 0 1 6 6v8"/><path d="M14 92h0M106 92h0"/>',
 'bain': '<path d="M14 62h92"/><path d="M20 62v14a18 18 0 0 0 18 18h44a18 18 0 0 0 18-18V62"/><path d="M30 94l-4 8M90 94l4 8"/><path d="M30 62V30a10 10 0 0 1 20 0"/><path d="M46 38h8"/>',
 'cuisine': '<path d="M14 100h92"/><path d="M20 100V60h80v40"/><path d="M20 72h80"/><path d="M60 72v28"/><path d="M38 84h8M74 84h8"/><circle cx="38" cy="52" r="7"/><circle cx="62" cy="52" r="7"/><path d="M86 60V36h10v24"/>',
 'sauna': '<path d="M22 96V44l38-22 38 22v52"/><path d="M14 96h92"/><path d="M34 96V62h52v34"/><path d="M34 74h52M34 86h52"/><path d="M48 62v34M72 62v34"/><path d="M50 40c-4-5 4-8 0-13M60 38c-4-5 4-8 0-13M70 40c-4-5 4-8 0-13"/>',
 'flipper': '<path d="M34 104l6-74h40l6 74"/><path d="M40 30l4-12h32l4 12"/><circle cx="54" cy="48" r="5"/><circle cx="68" cy="56" r="5"/><circle cx="58" cy="66" r="3"/><path d="M48 86l10 6M72 86l-10 6"/><path d="M30 104h60"/>',
 'jardin': '<path d="M10 100h100"/><path d="M60 100V54"/><path d="M60 54c-22 0-30-14-24-28 6-12 20-12 24-4 4-8 18-8 24 4 6 14-2 28-24 28z"/><path d="M60 74l-10-8M60 66l10-8"/><path d="M20 100v-8h16v8M84 100v-8h16v8"/>',
 'feu': '<path d="M18 100h84"/><path d="M28 100V36h64v64"/><path d="M22 36h76"/><path d="M38 100V52h44v48"/><path d="M46 94l28-8M46 86l28 8"/><path d="M60 84c-9-6-6-15 0-22 1 6 6 7 6 13 0 5-3 8-6 9z"/>',
}
def dessin(k, cls=''):
    return f'<svg class="{cls}" viewBox="0 0 120 120" fill="none" stroke="currentColor" stroke-width="1.15" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{DESSINS[k]}</svg>'

CATS_EQ = [('couchages', 'Couchages', 'lit'), ('salle_de_bain', 'Salles de bain', 'bain'), ('cuisine', 'Cuisine', 'cuisine'),
           ('bien_etre', 'Bien-être', 'sauna'), ('divertissement', 'Divertissement', 'flipper'), ('confort', 'Confort', 'feu'),
           ('exterieur', 'Extérieur', 'jardin')]

ALT = {
 'cour-7458': "Les Remparts : allée pavée et façades de pierre",
 'cour-7454': "Allée pavée entre les bâtiments de pierre de la ferme",
 'cour-7455': "Façade de pierre aux fenêtres cintrées de brique, le long de l'allée pavée",
 'cour-7456': "La ferme en carré, vue d'ensemble des façades de pierre",
 'cour-7459': "Bâtiments de pierre et pavés anciens",
 'exterieur-01': "Terrasse pavée, table et parasol entre les haies de buis",
 'exterieur-02': "Table de bois sur la pelouse, dans l'allée pavée du domaine",
 'exterieur-03': "Terrasse de pierre au pied d'un talus planté",
 'facade-cour': "La ferme en carré : façades de pierre, portes en arc de briques et toits d'ardoise",
 'exterieur-04': "Façade de pierre et grande baie vitrée, pelouse et parasol",
 'gite-1-01': "Gîte 1 : table dressée devant la cuisine, sous les poutres",
 'gite-1-02': "Gîte 1 : longue table dressée pour douze sous les voûtains de brique",
 'g1-piscine-01': "Gîte 1 : la piscine intérieure",
 'gite-1-03': "Gîte 1 : salle de jeux voûtée avec flipper et kicker",
 'gite-1-04': "Gîte 1 : piscine intérieure et fauteuils",
 'gite-1-05': "Gîte 1 : sauna en bois clair",
 'gite-1-06': "Gîte 1 : vitrine éclairée de verres et de tasses",
 'gite-2-01': "Gîte 2 : table ovale et chaises en bouclette devant la cheminée",
 'gite-2-02': "Gîte 2 : salon avec canapé, poufs et cheminée",
 'gite-2-03': "Gîte 2 : cuisine en îlot face à la grande baie vitrée",
}

# Photos des pièces (générées par photos_pieces.py) : légendes et pièces par gîte.
_ph = os.path.join(HERE, 'contenu', 'photos.json')
PH = json.load(open(_ph, encoding='utf-8')) if os.path.exists(_ph) else {}
# Photos professionnelles (générées par photos_pro.py) : elles remplacent la liste du site, pas celle de l'appli.
_pro = os.path.join(HERE, 'contenu', 'photos-pro.json')
if os.path.exists(_pro):
    _d = json.load(open(_pro, encoding='utf-8'))
    PH['1'], PH['2'] = _d['1'], _d['2']
    ALT.update(_d['domaine'])
for _g in PH.values():
    for _r in _g:
        for _p in _r['photos']: ALT[_p['k']] = _p['alt']
for _k in ('gite-2-01', 'gite-2-02', 'gite-2-03'): ALT[_k + '-r'] = ALT[_k]

# ---------- liens et images ----------
class Page:
    def __init__(self, path):
        self.path = path  # ex. 'gites/gite-1/' ou '' pour l'accueil
        self.depth = path.count('/')
    def rel(self, target):
        """target = chemin depuis la racine du site, ex. 'gites/gite-1/' ou 'assets/site.css'"""
        up = '../' * self.depth
        if target.endswith('/') or target == '':
            t = up + target
            if PREVIEW: t += 'index.html'
            return t or './'
        return up + target

def tailles(k):
    """Largeurs disponibles d'une photo. Photos professionnelles : 640 et taille d'origine (1375)."""
    w = IMG[k][0]
    if k == 'pro-01p': return [640, 917]
    if k.startswith('pro-'): return [640, 1375]
    return [x for x in (640, 1280, 2000) if x == 640 or x <= w]

def grande(p, k): return p.rel(f'assets/img/{k}-{tailles(k)[-1]}.webp')

def srcset(p, k):
    w, h = IMG[k]
    sizes = tailles(k)
    larg = lambda x: min(x, w) if w >= h else max(1, round(min(x, h) * w / h))  # largeur réelle : le plus grand côté fait x
    return ', '.join(f"{p.rel(f'assets/img/{k}-{x}.webp')} {larg(x)}w" for x in sizes), sizes[-1]

def img(p, k, sizes='100vw', eager=False, alt=None):
    ss, big = srcset(p, k)
    w, h = IMG[k]
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return f'<img src="{p.rel(f"assets/img/{k}-{min(big, 1280) if not k.startswith('pro-') else big}.webp")}" srcset="{ss}" sizes="{sizes}" width="{w}" height="{h}" alt="{E(alt if alt is not None else ALT.get(k, ""))}" {load}>'

def apercu(nom):
    """Aperçu minuscule (24 px, quelques centaines d'octets) mis dans la page : jamais d'écran vide avant la grande photo."""
    im = Image.open(os.path.join(OUT, 'assets', 'img', nom + '-640.webp')).convert('RGB')
    im = im.resize((24, round(24 * im.height / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'WEBP', quality=50, method=6)
    return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()

def plein(p, n, alt, eager=False):
    """Photo plein écran : cadrage en hauteur sur téléphone, grande taille sur ordinateur (voir photos_hero.py)."""
    a = lambda f: p.rel('assets/img/' + f + '.webp')
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    pl = 'hero-g2' if n == 'g2' else f'pro-{n}'
    fond = f" style=\"background-image:url('{apercu(pl)}')\"" if eager else ''
    return (f'<picture{fond}><source media="(max-aspect-ratio: 4/5)" srcset="{a(f"hero-{n}-p-1000")} 1000w, {a(f"hero-{n}-p-1450")} 1450w" sizes="130vw">'
            f'<img src="{a(f"{pl}-1375")}" srcset="{a(f"{pl}-640")} 640w, {a(f"{pl}-1375")} 1375w, {a(f"hero-{n}-2400")} 2400w" sizes="100vw" width="1375" height="917" alt="{E(alt)}" {load}></picture>')

def todo(label='Photographie à venir', ratio='r-34', cls=''):
    return f'<div class="ph todo {ratio} {cls}" role="img" aria-label="{E(label)}"><div class="todo-in">{dessin("ferme")}<span>{E(label)}</span></div></div>'

def gite_url(g): return f'gites/{g["slug"]}/'

# ---------- gabarit ----------
NAV = [('la-demeure/', 'La demeure'), ('gites/', 'Nos gîtes'), ('decouvertes/', 'Nature et découvertes'), ('localisation/', 'Localisation'), ('livre-dor/', "Livre d'or"), ('reserver/', 'Réservation')]

def header(p, over):
    cur = ' aria-current="page"'
    sub = lambda cls: f'<div class="{cls}">' + ''.join(f'<a href="{p.rel(gite_url(g))}"{cur if p.path == gite_url(g) else ""}>{g["nom"]}<small>{g["personnes"]} pers.</small></a>' for g in G) + '</div>'
    def item(u, t):
        a = f'<a href="{p.rel(u)}"{cur if p.path.startswith(u) else ""}>{t}</a>'
        return f'<span class="has-sub">{a}{sub("subnav")}</span>' if u == 'gites/' else a
    items = ''.join(item(u, t) for u, t in NAV[:4])
    mitems = ''.join(f'<li><a href="{p.rel(u)}"><span class="num">{i:02d}</span>{t}</a>' + (sub('msub') if u == 'gites/' else '') + '</li>' for i, (u, t) in enumerate([('', 'Accueil')] + NAV, 1))
    return f'''<a class="skip" href="#main">Aller au contenu</a>
<header class="hd{' over' if over else ''}">
 <div class="wrap">
  <a class="brand" href="{p.rel('')}" aria-label="Les Remparts, accueil"><span class="mono" aria-hidden="true">R</span><span class="wordmark"><b>Les Remparts</b><small>Trois gîtes · Ciney</small></span></a>
  <nav class="nav" aria-label="Navigation principale">{items}</nav>
  <div style="display:flex;align-items:center;gap:18px"><!--LANGS--><a class="btn book" href="{p.rel('reserver/')}">Réserver</a><button class="burger" type="button" aria-expanded="false" aria-controls="menu">Menu <i></i></button></div>
 </div>
</header>
<div class="menu" id="menu" aria-hidden="true" role="dialog" aria-label="Menu">
 <div class="menu-top"><a class="brand" href="{p.rel('')}"><span class="mono" aria-hidden="true">R</span><span class="wordmark"><b>Les Remparts</b><small>Trois gîtes · Ciney</small></span></a><button class="menu-close" type="button" data-close-menu>Fermer</button></div>
 <ol>{mitems}</ol>
 <div class="menu-foot"><!--LANGS--><a class="btn" href="{p.rel('reserver/')}">Demander un séjour</a><p>{E(S['adresse'])}<br><a href="https://wa.me/{S['whatsapp_num']}">{E(S['whatsapp'])}</a> · <a href="mailto:{S['email']}">{S['email']}</a></p></div>
</div>'''

def footer(p):
    gl = ''.join(f'<li><a href="{p.rel(gite_url(g))}">{g["nom"]} · {g["personnes"]} personnes</a></li>' for g in G)
    return f'''<footer class="ft">
 <div class="wrap">
  <div class="ft-grid">
   <div class="stack"><a class="brand" href="{p.rel('')}"><span class="mono" aria-hidden="true">R</span><span class="wordmark"><b>Les Remparts</b><small>Trois gîtes · Ciney</small></span></a><p style="max-width:22em;color:rgba(247,244,238,.75)">Une ancienne ferme en carré au cœur de Ciney, en province de Namur. Trois gîtes, chacun avec ses propres équipements.</p></div>
   <div><h4>Les gîtes</h4><ul>{gl}<li><a href="{p.rel('gites/')}#domaine">Le domaine entier · {TOT} personnes</a></li></ul></div>
   <div><h4>Le domaine</h4><ul><li><a href="{p.rel('la-demeure/')}">La demeure</a></li><li><a href="{p.rel('decouvertes/')}">Nature et découvertes</a></li><li><a href="{p.rel('localisation/')}">Comment venir</a></li><li><a href="{p.rel('groupes/')}">Séjour en groupe</a></li><li><a href="{p.rel('questions-frequentes/')}">Questions fréquentes</a></li><li><a href="{p.rel('livre-dor/')}">Livre d'or</a></li><li><a href="{p.rel('reserver/')}">Réservation</a></li></ul></div>
   <div><h4>Nous écrire</h4><ul><li>{E(S['rue'])}<br>{S['cp']} {S['ville']}</li><li><a href="https://wa.me/{S['whatsapp_num']}">WhatsApp {E(S['whatsapp'])}</a></li><li><a href="mailto:{S['email']}">{S['email']}</a></li><li><a href="{p.rel('contact/')}">Formulaire de contact</a></li></ul></div>
  </div>
  <div class="ft-bottom"><span>© <span id="year">2026</span> Les Remparts · <a href="{p.rel('mentions-legales/')}">Mentions légales</a> · <a href="{p.rel('confidentialite/')}">Confidentialité et cookies</a></span><span><a href="https://wa.me/{S['whatsapp_num']}?text={GUIDE_MSG}" target="_blank" rel="noopener">Vous séjournez chez nous ? Demandez votre guide du séjour</a></span></div>
 </div>
</footer>'''

def cta(p, title='Votre séjour commence par une date.', text='Dites-nous quand vous venez et combien vous serez. Nous vous répondons personnellement.'):
    return f'''<section class="cta-band"><div class="wrap rv"><span class="eyebrow">Réservation</span><h2 class="h2">{title}</h2><p class="muted prose">{text}</p><a class="btn" href="{p.rel('reserver/')}">Demander un séjour</a></div></section>'''

def page(p, title, desc, body, over=False, jsonld=None, og='cour-7458'):
    canon = S['url_base'].rstrip('/') + '/' + p.path
    robots = '' if S['indexable'] else '<meta name="robots" content="noindex, nofollow">'
    ld = ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (jsonld or []))
    full_title = title if 'Les Remparts' in title else f'{title} · Les Remparts, Ciney'
    doc = f'''<!doctype html>
<html lang="fr" class="noscript">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(full_title)}</title>
<meta name="description" content="{E(desc)}">
{robots}
<link rel="canonical" href="{E(canon)}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Les Remparts"><meta property="og:locale" content="fr_BE">
<meta property="og:title" content="{E(full_title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{E(canon)}">
<meta property="og:image" content="{E(S['url_base'].rstrip('/') + '/assets/img/' + og + '-og.jpg')}">
<meta name="theme-color" content="#F7F4EE" media="(prefers-color-scheme: light)"><meta name="theme-color" content="#141414" media="(prefers-color-scheme: dark)">
<link rel="icon" href="{p.rel('assets/favicon.svg')}" type="image/svg+xml">
<link rel="preload" href="{p.rel('assets/fonts/cormorant-garamond-latin-wght-normal.woff2')}" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{p.rel('assets/fonts/jost-latin-wght-normal.woff2')}" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{p.rel('assets/fonts/fonts.css')}?v=1">
<link rel="stylesheet" href="{p.rel('assets/site.css')}?v={VER['site.css']}">
{ld}
</head>
<body>
{header(p, over)}
<main id="main">
{body}
</main>
{footer(p)}
<script src="{p.rel('assets/site.js')}?v={VER['site.js']}" defer></script>
</body>
</html>'''
    dest = os.path.join(OUT, p.path, 'index.html') if (p.path.endswith('/') or p.path == '') else os.path.join(OUT, p.path)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    doc = re.sub(r'\n\s*\n', '\n', doc)
    open(dest, 'w', encoding='utf-8').write(doc)
    PAGES.append(p.path)
    DOCS[p.path] = (doc, p.depth)

PAGES = []
API = 'https://pnqhxoemzprhcnomlkyk.supabase.co/functions/v1/rempart'  # serveur Supabase « gites » (livre d'or)
DOCS = {}

def lodging_ld():
    return {"@context": "https://schema.org", "@type": "LodgingBusiness", "name": "Les Remparts",
            "alternateName": "Gîtes Les Remparts à Ciney",
            "description": "Gîtes à Ciney, en Wallonie (province de Namur) : trois gîtes de caractère dans une ancienne ferme en carré, de 6 à 12 personnes, ou les trois gîtes ensemble pour un groupe de 26 personnes. Séjour minimum 2 nuits.",
            "url": S['url_base'] + '/', "numberOfRooms": 13, "checkoutTime": "11:00", "email": S['email'], "telephone": S['whatsapp'],
            "image": [S['url_base'] + f'/assets/img/{k}-1375.webp' for k in ('pro-01', 'pro-02', 'pro-20', 'pro-47')],
            "hasMap": f"https://www.google.com/maps/search/?api=1&query={S['lat']},{S['lon']}",
            "address": {"@type": "PostalAddress", "streetAddress": S['rue'], "postalCode": S['cp'], "addressLocality": S['ville'], "addressRegion": "Namur", "addressCountry": S['pays']},
            "geo": {"@type": "GeoCoordinates", "latitude": S['lat'], "longitude": S['lon']},
            "checkinTime": "16:00", "petsAllowed": False,
            "amenityFeature": [{"@type": "LocationFeatureSpecification", "name": n, "value": True} for n in ("Parking", "Borne de recharge pour véhicule électrique", "Wi-Fi", "Feu de bois", "Piscine intérieure (gîte 1)", "Sauna (gîte 1)")]}

def website_ld():
    """Nom du site affiché par Google au-dessus des résultats (page d'accueil seulement)."""
    return {"@context": "https://schema.org", "@type": "WebSite", "name": "Les Remparts", "alternateName": ["Les Remparts Ciney", "lesremparts.be"], "url": S['url_base'] + '/'}

def rental_photos(g):
    """Photos données à Google : galerie, puis la première et la dernière photo de chaque pièce (chambres ET salles de bain).
    Google en demande au moins 8, dont une chambre, une salle de bain et une pièce de vie."""
    ks = list(g['galerie'])
    for r in PH.get(g['id'], []):
        if r['nom'] not in ('Entrée', 'Buanderie', 'Dressing'): ks += [r['photos'][0]['k'], r['photos'][-1]['k']]
    return [S['url_base'] + f'/assets/img/{k}-{tailles(k)[-1]}.webp' for k in dict.fromkeys(ks)]

def rental_ld(g):
    """Données « Location de vacances » de Google. Les noms d'équipements (pool, wifi...) sont ceux de la documentation de Google.
    Pas de note ni d'avis tant qu'il n'y en a pas de vrais (aggregateRating, review)."""
    eq = ' '.join(x for v in g['equipements'].values() for x in v if '|' not in x).lower()
    oui = [n for n, mot in [('wifi', 'wi-fi'), ('kitchen', 'cuisine'), ('ovenStove', 'four'), ('microwave', 'micro-ondes'), ('tv', 'smart tv'),
                            ('washerDryer', 'lave-linge et sèche-linge'), ('fireplace', 'feu de bois'), ('outdoorGrill', 'barbecue'),
                            ('patio', 'terrasse'), ('crib', 'lit bébé'), ('pool', 'piscine')] if mot in eq]
    spec = lambda n, v: {"@type": "LocationFeatureSpecification", "name": n, "value": v}
    return {"@context": "https://schema.org", "@type": "VacationRental", "additionalType": "Gite", "name": f"Les Remparts · {g['nom']}",
            "description": g['intro'], "url": S['url_base'] + '/' + gite_url(g),
            "identifier": f"lerempart-{g['slug']}", "image": rental_photos(g),
            "containsPlace": {"@type": "Accommodation", "additionalType": "EntirePlace",
                              "occupancy": {"@type": "QuantitativeValue", "value": g['personnes'], "maxValue": g['personnes']},
                              "bed": [{"@type": "BedDetails", "numberOfBeds": g['lits_doubles'], "typeOfBed": "Double"}],
                              "numberOfBedrooms": g['chambres'], "numberOfBathroomsTotal": g['sdb'],
                              "amenityFeature": [spec(n, True) for n in oui] + ([spec('poolType', 'Indoor')] if 'pool' in oui else [])
                                                + [spec('petsAllowed', False), spec('smokingAllowed', False)]},
            "address": {"@type": "PostalAddress", "streetAddress": S['rue'], "postalCode": S['cp'], "addressLocality": S['ville'], "addressRegion": "Namur", "addressCountry": S['pays']},
            "geo": {"@type": "GeoCoordinates", "latitude": S['lat'], "longitude": S['lon']},
            "checkinTime": "16:00", "checkoutTime": "11:00", "petsAllowed": False}

# =====================================================================
# ACCUEIL
# =====================================================================
BANDE = ['pro-72', 'pro-19', 'pro-20', 'pro-02', 'pro-05', 'pro-47', 'pro-23', 'pro-06', 'pro-61', 'pro-75']
def bande(p):
    """Accueil : bande de photos du gîte 1, à faire glisser au doigt ou avec les flèches."""
    vues = ''.join(f'<a class="vue" href="{p.rel("gites/gite-1/")}#piece-{next(r["slug"] for r in PH["1"] if any(x["k"] == k for x in r["photos"]))}"><span class="vue-ph">{img(p, k, "(max-width:700px) 82vw, 46vw")}</span><span class="vue-t">{E(next(r["nom"] for r in PH["1"] if any(x["k"] == k for x in r["photos"])))}</span></a>' for k in BANDE)
    return f'''<section class="sec visite" aria-labelledby="visite-t">
 <div class="wrap visite-h rv"><div class="stack"><span class="eyebrow">Gîte 1 · Visite</span><h2 class="h2" id="visite-t">Entrez, pièce par pièce.</h2></div><div class="visite-nav"><button type="button" data-vers="-1" aria-label="Photos précédentes">←</button><button type="button" data-vers="1" aria-label="Photos suivantes">→</button></div></div>
 <div class="bande" tabindex="0" role="region" aria-labelledby="visite-t">{vues}</div>
</section>'''

def maisons(p):
    """Accueil : les trois maisons en grandes photos. Le gîte 3, en travaux, n'a pas de photo."""
    out = ''
    for g in G:
        num = g['id']
        infos = f'<span class="mz-t"><b>{g["nom"]}</b><em>{E(g["signature"])}</em><small>{g["personnes"]} personnes · {g["chambres"]} chambres</small></span>'
        if num == '1': fond = img(p, 'pro-19', '(max-width:900px) 100vw, 58vw', alt='Gîte 1 : le séjour, sous les voûtains de brique')
        elif num == '2': fond = img(p, g['hero'], '(max-width:900px) 100vw, 40vw')
        else: fond = f'<span class="mz-d" aria-hidden="true">{dessin("ferme")}</span>'
        tag = '<span class="mz-tag">En travaux, bientôt disponible</span>' if num == '3' else ''
        out += f'<a class="mz mz-{num} rv" href="{p.rel(gite_url(g))}">{fond}{tag}{infos}</a>'
    return f'''<section class="sec maisons" aria-labelledby="maisons-t">
 <div class="wrap stack-l">
  <div class="rv stack"><span class="eyebrow">Nos gîtes</span><h2 class="h2" id="maisons-t">Choisissez votre maison.</h2></div>
  <div class="mzs">{out}</div>
 </div>
</section>'''

def equipements_accueil(p):
    """Accueil : ce qui attend les voyageurs. Photos du gîte 1 ; la liste vaut pour les trois gîtes (gites.json)."""
    T = [('pro-20', 'Une table pour douze'), ('pro-03', 'Un sauna de bois clair'), ('pro-05', 'Une salle de billard'), ('pro-06', 'Flipper et kicker'), ('pro-10', 'Un jardin privé')]
    tuiles = ''.join(f'<figure class="eq eq-{i} rv">{img(p, k, "(max-width:700px) 100vw, " + ("56vw" if i == 1 else "40vw" if i == 2 else "32vw"))}<figcaption><b>{t}</b><small>Gîte 1</small></figcaption></figure>' for i, (k, t) in enumerate(T, 1))
    tous = ['Feu de bois', 'Cuisine équipée', 'Jardin, terrasse et barbecue', 'Smart TV', 'Wi-Fi', 'Lave-linge et sèche-linge', 'Lit bébé et chaise enfant', '2 bornes de recharge sur le domaine']
    return f'''<section class="sec equip" aria-labelledby="equip-t">
 <div class="wrap stack-l">
  <div class="rv stack"><span class="eyebrow">Équipements</span><h2 class="h2" id="equip-t">Il ne reste qu'à poser les valises.</h2></div>
  <div class="eqs">{tuiles}</div>
  <div class="eq-tous rv"><h3>Dans chaque gîte</h3><ul>{''.join(f'<li>{x}</li>' for x in tous)}</ul></div>
 </div>
</section>'''

def resa_accueil(p):
    """Accueil : choix du gîte et des dates, puis la page Réservation déjà remplie (simple formulaire GET, rien n'est enregistré)."""
    opts = ''.join(f'<option value="{g["id"]}">{g["nom"]} · {g["personnes"]} personnes</option>' for g in G) + f'<option value="domaine">Le domaine · {TOT} personnes</option>'
    return f'''<section class="band resa" aria-labelledby="resa-t">
 {plein(p, '74', '')}
 <div class="wrap"><div class="resa-c rv">
  <span class="eyebrow">Réservation</span><h2 class="h2" id="resa-t">Votre séjour commence par une date.</h2>
  <form class="form" id="resa" action="{p.rel('reserver/')}" method="get">
   <div class="field"><label for="r-gite">Votre maison</label><select id="r-gite" name="gite">{opts}</select></div>
   <div class="row"><div class="field"><label for="r-a">Arrivée</label><input type="date" id="r-a" name="arrivee"></div><div class="field"><label for="r-d">Départ</label><input type="date" id="r-d" name="depart"></div></div>
   <button class="btn" type="submit">Demander un séjour</button>
  </form>
  <p class="small muted">Séjour minimum 2 nuits. Nous vous répondons personnellement.</p>
 </div></div>
</section>'''

def build_home():
    p = Page('')
    body = f'''<section class="hero">
 {plein(p, '01', ALT.get('pro-01', ''), eager=True)}
 <div class="hero-suite" data-diapo aria-hidden="true">{''.join(f'<img data-src="{p.rel(f'assets/img/hero-{n}-2400.webp')}" data-src-p="{p.rel(f'assets/img/hero-{n}-p-1450.webp')}" alt="" width="1375" height="917">' for n in ('02', '19', '20', '74'))}</div>
 <div class="wrap hero-in">
  <span class="eyebrow">Ciney · Province de Namur</span>
  <h1 class="display">Une ferme en carré, trois gîtes de caractère.</h1>
  <div class="hero-cta"><a class="btn light" href="{p.rel('gites/')}">Découvrir nos gîtes</a><a class="link" href="{p.rel('reserver/')}">Demander un séjour</a></div>
 </div>
 <button type="button" class="hero-pause" data-pause aria-pressed="false" aria-label="Mettre le diaporama en pause" hidden><span aria-hidden="true"></span></button>
 <span class="hero-scroll" aria-hidden="true">Défiler</span>
</section>

<section class="sec">
 <div class="wrap split">
  <div class="c-1-7 stack-l rv">
   <span class="eyebrow">Le domaine</span>
   <p class="manifesto">Derrière les murs de pierre de l'Avenue de Namur, une ancienne ferme du Condroz abrite <em>trois gîtes</em>, à quelques minutes à pied du centre de Ciney.</p>
  </div>
  <div class="c-9-4 stack rv" style="align-self:end">
   <p class="muted">Chaque gîte a son entrée, ses chambres, ses salles de bain, sa cuisine et ses propres équipements. On peut y venir à six, à huit, à douze, ou réunir les trois gîtes pour {TOT} personnes : une famille entière, des amis de toujours, un anniversaire qui compte.</p>
  </div>
  <div class="c-1-12 rv" style="margin-top:clamp(40px,6vh,80px)">
   <div class="figs"><div><b>3</b><span>Gîtes</span></div><div><b>{TOT}</b><span>Personnes au total</span></div><div><b>{CH}</b><span>Chambres</span></div><div><b>{SDB}</b><span>Salles de bain</span></div></div>
  </div>
 </div>
</section>

{maisons(p)}
<section class="band pool">
 {plein(p, '30', "Gîte 1 : la piscine intérieure")}
 <div class="wrap rv"><span class="eyebrow">Gîte 1 · Espace bien-être</span><blockquote>Une piscine intérieure et un sauna, rien que pour vous.</blockquote><a class="btn light" href="{p.rel('gites/gite-1/')}">Découvrir le gîte 1</a></div>
</section>
{bande(p)}

{equipements_accueil(p)}
<section class="sec tight" aria-labelledby="avis-t">
 <div class="wrap stack-l">
  <div class="split rv"><div class="c-1-6 stack"><span class="eyebrow" id="avis-t">Livre d'or</span><h2 class="h2">Vos mots, vos souvenirs.</h2><p class="muted small">Une sélection d'avis de 4 et 5 étoiles, non vérifiés. <a href="{p.rel('livre-dor/')}">Lire tous les avis</a></p></div><p class="c-8-5 muted small" style="align-self:end" id="avis-resume-acc" hidden></p></div>
  <div class="avis-accueil" id="avis-accueil" data-api="{API}" hidden></div>
  <div class="notice rv avis-invite"><p>Vous avez séjourné chez nous ? Votre avis compte : c'est ici que vous pouvez le laisser.</p><a class="btn" href="{p.rel('livre-dor/')}">Laisser mon avis</a></div>
 </div>
</section>
{resa_accueil(p)}'''
    page(p, 'Gîtes à Ciney, Wallonie · Les Remparts, jusqu\'à 26 personnes', f"Gîtes à Ciney, en Wallonie (province de Namur, Condroz) : trois gîtes de caractère dans une ancienne ferme en carré, de 6 à 12 personnes, ou les trois gîtes ensemble pour un groupe de {TOT} personnes. Piscine intérieure et sauna dans le gîte 1.", body, over=True, jsonld=[website_ld(), lodging_ld()], og='pro-01')

# =====================================================================
# LA DEMEURE
# =====================================================================
SOURCES = [
 ('avenir2012', "L'Avenir, « Martin Gray, second résident \"surprise\" à Ciney », Emmanuel Wilputte, 20 août 2012", 'https://www.lavenir.net/regions/namur/ciney/2012/08/20/martin-gray-second-resident-surprise-a-ciney-A3MUZ35X4RD73BBZTAUBUI3RNQ/'),
 ('rtbf2016', "RTBF (Belga), « L'écrivain Martin Gray retrouvé mort à son domicile de Ciney », 25 avril 2016", 'https://www.rtbf.be/article/l-ecrivain-martin-gray-retrouve-mort-a-son-domicile-de-ciney-9279285'),
 ('libre2025', "La Libre Belgique, « À la découverte du Rempart, à Ciney », Caroline Viatour, 30 mars 2025", 'https://www.lalibre.be/lifestyle/food/2025/03/30/a-la-decouverte-du-rempart-a-ciney-un-restaurant-unique-tenu-par-une-seule-personne-YDOZQXESUVDZZJVQTYBIDMP2QY/'),
 ('patrimoine', "Liste du patrimoine immobilier classé de Ciney (d'après l'Agence wallonne du patrimoine)", 'https://fr.wikipedia.org/wiki/Liste_du_patrimoine_immobilier_class%C3%A9_de_Ciney'),
]
def src(k):
    i = [s[0] for s in SOURCES].index(k) + 1
    return f'<a href="#source-{i}">[{i}]</a>'

def build_demeure():
    p = Page('la-demeure/')
    body = f'''<section class="pagehead">
 <div class="wrap">
  <nav class="crumbs" aria-label="Fil d'Ariane"><a href="{p.rel('')}">Accueil</a> · La demeure</nav>
  <span class="eyebrow">La demeure</span>
  <h1 class="display">Une ferme en carré, au cœur de Ciney.</h1>
  <p class="lead">Des murs de calcaire, des fenêtres cintrées de brique, des toits d'ardoise : l'ancienne ferme Delvaux, qui fut la maison de l'écrivain Martin Gray.</p>
 </div>
</section>

<section class="sec tight">
 <div class="wrap">
  <div class="ph r-219 rv">{img(p, 'pro-74', '100vw')}</div>
 </div>
</section>

<section class="sec">
 <div class="wrap split">
  <div class="c-1-4 stack rv"><span class="eyebrow">Architecture</span><h2 class="h3">Ce que racontent les pierres</h2></div>
  <div class="c-6-7 stack rv prose">
   <p>Le domaine des Remparts est une <b>ferme en carré</b> : des bâtiments disposés en carré, un plan que l'on retrouve dans de nombreuses fermes du Condroz. Les façades sont en moellons de pierre calcaire ; plusieurs baies sont encadrées d'arcs de brique ; les toitures sont couvertes d'ardoise.</p>
   <p>À l'intérieur, les voûtains de brique posés sur des poutres, visibles dans le gîte 1, témoignent des anciens usages agricoles du bâtiment.</p>
   <p>La maison se trouve à environ cent vingt mètres du seul vestige visible de l'enceinte médiévale de Ciney : la tour d'angle de la rue du Rempart de la Tour, classée en 1982 {src('patrimoine')}.</p>
  </div>
 </div>
</section>

<section class="sec stone">
 <div class="wrap split">
  <div class="c-1-5 stack-l rv">
   <span class="eyebrow">La ferme Delvaux</span>
   <h2 class="h3">Le lait, les œufs et le beurre</h2>
   <p class="muted">Avant de devenir une maison, la ferme vivait de ses bêtes et de ses produits. Un habitant de Ciney se souvient d'y être venu enfant chercher du lait, des œufs et du beurre : c'était alors « la ferme Delvaux » {src('libre2025')}.</p>
   <p class="muted">Vous avez connu la ferme, ou vous possédez une photographie ancienne ? <a href="{p.rel('contact/')}">Écrivez-nous</a> : nous serions heureux de compléter cette page.</p>
  </div>
  <div class="c-7-6 ph r-45 rv">{img(p, 'pro-69', '(max-width:860px) 100vw, 48vw')}</div>
 </div>
</section>

<section class="sec">
 <div class="wrap split">
  <div class="c-1-4 stack rv"><span class="eyebrow">Martin Gray</span><h2 class="h3">La maison d'un écrivain</h2></div>
  <div class="c-6-7 stack rv prose">
   <p>En 2012, l'écrivain Martin Gray, auteur d'<i>Au nom de tous les miens</i>, achète une ferme en carré au centre de Ciney et en fait sa maison {src('avenir2012')}. L'ancienne ferme Delvaux de l'Avenue de Namur est devenue la maison de Martin Gray {src('libre2025')}.</p>
   <p>Né à Varsovie en 1922, Martin Gray a raconté la perte des siens dans les camps nazis, puis dans l'incendie de sa maison du sud de la France. Il a créé la fondation Dina Gray, consacrée à la lutte contre les incendies de forêt et à la protection de l'Homme. Citoyen d'honneur de Ciney en 2013, il s'éteint dans sa maison de Ciney en 2016 {src('rtbf2016')}.</p>
  </div>
 </div>
</section>

<section class="sec tight">
 <div class="wrap">
  <h2 class="eyebrow" style="margin-bottom:18px">Sources</h2>
  <ol class="src" style="display:grid;gap:8px;padding-left:1.2em">{''.join(f'<li id="source-{i}"><a href="{u}" rel="noopener" target="_blank">{E(t)}</a></li>' for i, (_, t, u) in enumerate(SOURCES, 1))}</ol>
 </div>
</section>
{cta(p, "Séjourner dans l'histoire.", "Trois gîtes de six à douze personnes, dans l'ancienne ferme Delvaux.")}'''
    page(p, 'La demeure, une ferme en carré au cœur de Ciney', "L'histoire des Remparts à Ciney : une ferme en carré du Condroz, l'ancienne ferme Delvaux, devenue la maison de l'écrivain Martin Gray. Faits sourcés.", body, jsonld=[lodging_ld()], og='pro-74')

# =====================================================================
# NOS GÎTES
# =====================================================================
def build_gites():
    p = Page('gites/')
    blocks = ''
    for i, g in enumerate(G):
        pic = f'<a class="ph r-45" href="{p.rel(gite_url(g))}" tabindex="-1" aria-hidden="true">{img(p, g["hero"], "(max-width:860px) 100vw, 33vw")}</a>' if g['hero'] else f'<a href="{p.rel(gite_url(g))}" tabindex="-1" aria-hidden="true">{todo("En travaux · photographies à venir", "r-45")}</a>'
        blocks += f'<article class="stack rv" style="grid-column:span 4">{pic}<span class="roman num" style="font-size:2.6rem;line-height:1">{g["roman"]}</span><span class="eyebrow">{E(g["signature"])}</span><h2 class="h3">{g["nom"]}</h2><p class="muted">{E(g["intro"])}</p><a class="link" href="{p.rel(gite_url(g))}">Découvrir</a></article>'
    has = lambda g, word: any(word.lower() in x.lower() for v in g['equipements'].values() for x in v)
    yn = lambda b: 'Oui' if b else '—'
    rows = [('Personnes', [str(g['personnes']) for g in G]), ('Chambres', [str(g['chambres']) for g in G]), ('Salles de bain', [str(g['sdb']) for g in G]),
            ('Piscine intérieure', [yn(has(g, 'piscine')) for g in G]), ('Sauna', [yn(has(g, 'sauna')) for g in G]),
            ('Feu de bois', [yn(has(g, 'feu de bois')) for g in G]), ('Salle de jeux', [yn(has(g, 'flipper')) for g in G]),
            ('Billard', [yn(has(g, 'billard')) for g in G]), ('Lave-linge', [yn(has(g, 'lave-linge')) for g in G]),
            ('Extérieur', [{'1': 'Cour intérieure', '2': 'Arrière, à gauche', '3': 'Arrière, à droite'}[g['id']] for g in G])]
    table = '<thead><tr><td></td>' + ''.join(f'<th scope="col">{g["nom"]}</th>' for g in G) + '</tr></thead><tbody>' + ''.join(f'<tr><th scope="row">{k}</th>' + ''.join(f'<td>{v}</td>' for v in vs) + '</tr>' for k, vs in rows) + '</tbody>'
    body = f'''<section class="pagehead">
 <div class="wrap">
  <nav class="crumbs" aria-label="Fil d'Ariane"><a href="{p.rel('')}">Accueil</a> · Nos gîtes</nav>
  <span class="eyebrow">Nos gîtes</span>
  <h1 class="display">Trois gîtes, trois façons de recevoir.</h1>
  <p class="lead">Chaque gîte a son entrée, ses chambres, sa cuisine et ses propres équipements. Ensemble, ils accueillent {TOT} personnes.</p>
  <nav class="tabs" aria-label="Choisir un gîte">{''.join(f'<a href="{p.rel(gite_url(g))}">{g["nom"]}<small>{g["personnes"]} personnes</small></a>' for g in G)}</nav>
 </div>
</section>
<section class="sec tight"><div class="wrap split" style="row-gap:72px">{blocks}</div></section>
<section class="sec stone">
 <div class="wrap split">
  <div class="c-1-4 stack rv"><span class="eyebrow">Comparer</span><h2 class="h3">En un coup d'œil</h2></div>
  <div class="c-5-8 rv"><div class="compare-wrap"><table class="compare">{table}</table></div></div>
 </div>
</section>
<section class="sec" id="domaine">
 <div class="wrap split">
  <div class="c-1-6 ph r-32 rv">{img(p, 'pro-70', '(max-width:860px) 100vw, 50vw')}</div>
  <div class="c-8-5 stack-l rv" style="align-self:center">
   <span class="eyebrow">Le domaine entier</span>
   <h2 class="h3">{TOT} personnes, un seul séjour.</h2>
   <p class="muted">Les trois gîtes peuvent se louer ensemble : {CH} chambres et {SDB} salles de bain. Chaque groupe garde sa maison et ses équipements. Pour une réunion de famille, un anniversaire, un week-end entre amis.</p>
   <p class="muted">Les trois gîtes restent bien distincts : ils ne communiquent pas par l'intérieur. On passe d'un gîte à l'autre par l'extérieur. Chaque gîte a son propre espace extérieur : la cour intérieure centrale pour le gîte 1, l'arrière des garages pour les gîtes 2 (partie gauche) et 3 (partie droite).</p>
   <a class="link" href="{p.rel('reserver/')}?gite=domaine">Demander le domaine entier</a>
   <a class="link" href="{p.rel('groupes/')}">Organiser un séjour en groupe</a>
  </div>
 </div>
</section>
{cta(p)}'''
    page(p, 'Nos gîtes à Ciney : trois maisons de 6 à 12 personnes', f"Les trois gîtes des Remparts à Ciney : gîte 1 pour 12 personnes avec piscine intérieure et sauna, gîte 2 pour 8 personnes, gîte 3 pour 6 personnes. Jusqu'à {TOT} personnes ensemble.", body, jsonld=[lodging_ld()], og='pro-20')

def boutons_gite(p, g, style=''):
    """« Réserver en ligne » (Ardenne Étape, si le gîte y est publié) puis « Demander ce gîte »."""
    lien = S['liens_reservation'].get(g['id'])
    dem = f'<a class="btn{" ghost" if lien else ""}" href="{p.rel('reserver/')}?gite={g['id']}">Demander ce gîte</a>'
    if not lien:
        return f'<div style="justify-self:start;{style}">{dem}</div>'
    return f'<div style="justify-self:start;display:flex;flex-wrap:wrap;gap:12px;{style}"><a class="btn" href="{E(lien)}" target="_blank" rel="noopener">Réserver en ligne</a>{dem}</div>'

# Ligne sous le nom du gîte (dans le H1) et titre Google : les mots que les voyageurs cherchent.
SOUS_H1 = {'1': "Gîte de 12 personnes avec piscine intérieure et sauna, à Ciney", '2': "Gîte de 8 personnes avec feu de bois, à Ciney", '3': "Gîte de 6 personnes à Ciney"}
TITRES = {'1': "Gîte 12 personnes avec piscine et sauna à Ciney · Les Remparts", '2': "Gîte 8 personnes avec feu de bois à Ciney · Les Remparts", '3': "Gîte 6 personnes à Ciney, bientôt disponible · Les Remparts"}

def build_gite(g):
    p = Page(gite_url(g))
    others = [x for x in G if x is not g]
    if g['hero']:
        hero = f'<section class="ghero">{plein(p, "g2" if g["id"] == "2" else g["hero"][4:], ALT.get(g["hero"], ""), eager=True)}'
    else:
        hero = f'<section class="ghero todo-hero">{dessin("ferme", "hero-drawing")}'
    hero += f'''<div class="wrap"><nav class="crumbs" aria-label="Fil d'Ariane"><a href="{p.rel('')}">Accueil</a> · <a href="{p.rel('gites/')}">Nos gîtes</a> · {g['nom']}</nav><span class="eyebrow" style="color:rgba(255,255,255,.88)">{E(g['signature'])}</span><h1 class="display">{g['nom']}<span class="h1-sous">{E(SOUS_H1[g['id']])}</span></h1>{'' if g['hero'] else '<p style="max-width:30em;color:rgba(247,244,238,.8)">Le gîte 3 est en travaux. Ses photographies arriveront à son ouverture.</p>'}</div></section>'''
    # galerie : blocs de trois photos (une grande, deux petites), la grande à gauche puis à droite
    rooms = PH.get(g['id'], [])
    gal = ''
    cols = 12 if g['galerie'] else 0
    for i, k in enumerate(g['galerie']):
        cls = ('g-w', 'g-s', 'g-s', 'g-w g-d', 'g-s', 'g-s')[i % 6]
        gal += f'<button type="button" class="{cls} rv" data-full="{grande(p, k)}" aria-label="Agrandir : {E(ALT.get(k, ""))}">{img(p, k, "(max-width:700px) 100vw, 66vw" if "g-w" in cls else "(max-width:700px) 50vw, 33vw")}</button>'
    labels = ['Chambres · photographie à venir', 'Salles de bain · photographie à venir', 'Séjour · photographie à venir', 'Cuisine · photographie à venir', 'Façade · photographie à venir', 'Vidéo · à venir']
    i = 0
    while cols % 6 or cols < 12:
        gal += todo(labels[i % len(labels)], '')
        cols += 2; i += 1
    # pièce par pièce
    pieces = ''
    if rooms:
        nav = ''.join(f'<a class="chip" href="#piece-{r["slug"]}">{E(r["nom"])}</a>' for r in rooms)
        blocs = ''
        for r in rooms:
            vign = ''.join(f'<button type="button" data-full="{grande(p, x["k"])}" aria-label="Agrandir : {E(x["alt"])}">{img(p, x["k"], "(max-width:700px) 78vw, 25vw")}</button>' for x in r['photos'])
            n = len(r['photos'])
            blocs += f'<section class="piece rv" id="piece-{r["slug"]}"><div class="piece-h"><h3>{E(r["nom"])}</h3><span class="small muted">{n} photo{"s" if n > 1 else ""}</span></div><div class="pieces">{vign}</div></section>'
        pieces = f'''<section class="sec tight" aria-labelledby="pieces-t">
 <div class="wrap stack-l">
  <div class="split rv"><div class="c-1-6 stack"><span class="eyebrow" id="pieces-t">Visite</span><h2 class="h3">Pièce par pièce</h2></div><p class="c-8-5 muted small" style="align-self:end">Chaque chambre avec sa salle de bain, puis les pièces à vivre. Touchez une photo pour l'agrandir.</p></div>
  <nav class="chips rv" aria-label="Pièces du {g['nom'].lower()}">{nav}</nav>
  {blocs}
 </div>
</section>'''
    # équipements
    amen = ''
    for key, label, ico in CATS_EQ:
        items = g['equipements'].get(key)
        if not items: continue
        lis = ''.join((f'<li>{E(x.split("|")[0])}<span class="soon">Bientôt</span></li>' if '|' in x else f'<li>{E(x)}</li>') for x in items)
        amen += f'<section class="rv"><h3>{dessin(ico)}{label}</h3><ul>{lis}</ul></section>'
    pr = S['pratique']
    clean = lambda v: E(v.replace(' (PROVISOIRE)', ''))
    facts = ''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in [
        ('Capacité', f"{g['personnes']} personnes · {g['chambres']} chambres · {g['sdb']} salles de bain"),
        ('Durée du séjour', clean(pr['sejour_min'])),
        ('Arrivée', clean(pr['arrivee'])), ('Départ', clean(pr['depart'])), ('Compris dans le prix', clean(pr['inclus'])),
        ('Animaux', clean(pr['animaux'])), ('Stationnement', clean(pr['stationnement'])), ('Tabac', clean(pr['tabac'])),
        ('Domaine entier', clean(pr['domaine_entier'])), ('Tarifs', 'Sur demande, selon les dates et la durée du séjour')])
    surf = f'<div><b>{g["surface"]}</b><span>m²</span></div>' if g['surface'] else ''
    lead_pic = img(p, g['galerie'][1], '(max-width:860px) 100vw, 40vw') if len(g['galerie']) > 1 else ''
    tabs = ''.join(f'<a href="{p.rel(gite_url(x))}"' + (' aria-current="page"' if x is g else '') + f'>{x["nom"]}<small>{x["personnes"]} personnes</small></a>' for x in G)
    other = ''.join(f'<a class="link" href="{p.rel(gite_url(o))}">{o["nom"]} · {o["personnes"]} personnes</a>' for o in others)
    body = f'''{hero}
<nav class="tabs gtabs wrap" aria-label="Nos gîtes">{tabs}</nav>
<section class="sec tight" style="padding-top:0">
 <div class="wrap"><div class="keyfacts rv"><div><b>{g['personnes']}</b><span>Personnes</span></div><div><b>{g['chambres']}</b><span>Chambres</span></div><div><b>{g['sdb']}</b><span>Salles de bain</span></div>{surf}<div><b>16-18 h</b><span>Arrivée</span></div></div></div>
</section>
<section class="sec">
 <div class="wrap split">
  <div class="c-1-6 stack-l rv"><span class="eyebrow">L'atmosphère</span><p class="manifesto" style="font-size:clamp(1.6rem,1.1rem + 1.9vw,2.7rem)">{E(g['intro'])}</p></div>
  <div class="c-8-5 stack rv" style="align-self:end">{''.join(f'<p class="muted">{E(t)}</p>' for t in g['atmosphere'])}{boutons_gite(p, g, 'margin-top:12px')}</div>
 </div>
</section>
<section class="sec">
 <div class="wrap stack-l">
  <div class="split rv"><div class="c-1-6 stack"><span class="eyebrow">Équipements</span><h2 class="h3">Ce que vous trouverez</h2></div><p class="c-8-5 muted small" style="align-self:end">Ces équipements sont propres au {g['nom'].lower()} et réservés à ses hôtes. Rien n'est partagé avec les autres gîtes : chaque gîte est fermé, sans passage intérieur vers les autres.</p></div>
  <div class="amen">{amen}</div>
 </div>
</section>
<section class="sec stone">
 <div class="wrap split">
  <div class="c-1-4 stack rv"><span class="eyebrow">Informations pratiques</span><h2 class="h3">Avant de venir</h2></div>
  <dl class="facts c-5-8 rv">{facts}</dl>
 </div>
</section>
<section class="sec tight" aria-labelledby="galerie-t">
 <div class="wrap stack-l">
  <div class="split rv"><div class="c-1-6 stack"><span class="eyebrow" id="galerie-t">Galerie</span><h2 class="h3">En images</h2></div><p class="c-8-5 muted small" style="align-self:end">{'Reportage photographique du gîte 1 : © Ardennes-Étape. Touchez une photo pour l’agrandir.' if g['id'] == '1' else 'Photographies du gîte 2. Le reportage professionnel arrivera ici.' if g['hero'] else 'Le gîte 3 est en travaux : en attendant ses photographies, ces cadres restent vides plutôt que de montrer une autre maison.'}</p></div>
  <div class="gallery">{gal}</div>
 </div>
</section>
{pieces}
<section class="sec">
 <div class="wrap split">
  <div class="c-1-6 stack-l rv"><span class="eyebrow">Réserver le {g['nom'].lower()}</span><h2 class="h2">Vos dates, vos invités.</h2><p class="muted prose">Indiquez vos dates et le nombre de voyageurs. Nous vous répondons personnellement, avec la disponibilité et le tarif exacts.</p>{boutons_gite(p, g)}</div>
  <div class="c-8-5 stack rv" style="align-self:end"><span class="eyebrow">Les autres maisons</span>{other}<a class="link" href="{p.rel('reserver/')}?gite=domaine">Le domaine entier · {TOT} personnes</a></div>
 </div>
</section>
<div class="lightbox" id="lightbox" aria-hidden="true" role="dialog" aria-label="Galerie"><button class="lb-close" type="button">Fermer</button><button class="lb-prev" type="button" aria-label="Photo précédente">Préc.</button><figure class="lb-fig"><img alt=""><figcaption class="lb-leg"></figcaption></figure><button class="lb-next" type="button" aria-label="Photo suivante">Suiv.</button><span class="lb-count"></span></div>
<div class="resa-m"><span>{g['nom']}<small>{g['personnes']} personnes</small></span><a class="btn" href="{p.rel('reserver/')}?gite={g['id']}">Demander ce gîte</a></div>'''
    extra = ' Piscine intérieure et sauna.' if g['id'] == '1' else ' Feu de bois.'
    page(p, TITRES[g['id']], f"{g['nom']} aux Remparts, Ciney : {g['personnes']} personnes, {g['chambres']} chambres, {g['sdb']} salles de bain.{extra} Dans une ancienne ferme en carré, province de Namur.", body, over=True, jsonld=[rental_ld(g)] if g['galerie'] else None, og=g['hero'] or 'cour-7458')

# =====================================================================
# RÉGION
# =====================================================================
def build_decouvertes():
    p = Page('decouvertes/')
    lieux = sorted(R['lieux'], key=lambda l: (not l.get('premier'), l['min']))
    used = {c for l in lieux for c in l['cats']}
    cats = {k: v for k, v in R['categories'].items() if k in used}
    filt = '<button type="button" data-cat="all" aria-pressed="true">Tout</button>' + ''.join(f'<button type="button" data-cat="{k}" aria-pressed="false">{v}</button>' for k, v in cats.items())
    # carte schématique en SVG : rien n'est chargé de l'extérieur
    import math
    W, H = 1000, 640
    lat0, lon0 = S['lat'], S['lon']
    kx = 111.32 * math.cos(math.radians(lat0))
    scale = 10  # px par km : le cercle de 30 km touche le bord
    def xy(lat, lon): return W / 2 + (lon - lon0) * kx * scale, H / 2 - (lat - lat0) * 110.57 * scale
    rings = ''.join(f'<circle cx="{W/2}" cy="{H/2}" r="{r*scale}" fill="none" stroke="currentColor" stroke-width=".6" stroke-dasharray="2 5" opacity=".7"/><text x="{W/2 + r*scale*0.707 + 6}" y="{H/2 - r*scale*0.707 - 6}" font-size="12" fill="currentColor" font-family="Jost,sans-serif" letter-spacing="2">{r} KM</text>' for r in (10, 20, 30))
    towns = [('Namur', 50.4669, 4.8675), ('Dinant', 50.2606, 4.9122), ('Rochefort', 50.1631, 5.2219), ('Marche', 50.2270, 5.3420), ('Durbuy', 50.3526, 5.4560)]
    tl = ''.join(f'<text x="{xy(a, b)[0]}" y="{xy(a, b)[1] - 14}" font-size="15" text-anchor="middle" fill="currentColor" font-family="Cormorant Garamond,serif" font-style="italic">{t}</text>' for t, a, b in towns)
    pins = ''.join(f'<g class="pin" data-target="{l["id"]}" data-cats="{" ".join(l["cats"])}" tabindex="0" role="button" aria-label="{E(l["nom"])}" style="cursor:pointer;transition:opacity .4s"><circle cx="{xy(l["lat"], l["lon"])[0]:.1f}" cy="{xy(l["lat"], l["lon"])[1]:.1f}" r="5" fill="#C6AD83" stroke="var(--bg)" stroke-width="1.5"/><title>{E(l["nom"])} · {l["min"]} min</title></g>' for l in lieux if l['lat'] and l['km'] > 0.5)
    home = f'<circle cx="{W/2}" cy="{H/2}" r="7" fill="var(--forest)" stroke="var(--bg)" stroke-width="2"/><text x="{W/2 + 14}" y="{H/2 + 5}" font-size="13" fill="var(--ink)" font-family="Jost,sans-serif" letter-spacing="3">LES REMPARTS</text>'
    svgmap = f'<svg class="static" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice" role="img" aria-label="Carte schématique des lieux autour du domaine">{rings}{tl}{pins}{home}</svg>'
    items = ''
    for i, l in enumerate(lieux, 1):
        tags = ' · '.join(cats[c] for c in l['cats'])
        site = f'<dt>Site</dt><dd><a href="{l["site"]}" target="_blank" rel="noopener">{E(l["site"].replace("https://", "").replace("www.", ""))}</a></dd>' if l['site'] else ''
        # bouton vers le site officiel du lieu (seulement si l'adresse a été vérifiée, sinon rien)
        sitebtn = f'<p class="site-btn"><a class="btn ghost" href="{l["site"]}" target="_blank" rel="noopener">Site officiel</a></p>' if l['site'] else ''
        info = f'<dt>Pratique</dt><dd>{E(l["info"])}</dd>' if l['info'] else ''
        maps = f'https://www.openstreetmap.org/directions?engine=fossgis_osrm_car&route={S["lat"]}%2C{S["lon"]}%3B{l["lat"]}%2C{l["lon"]}' if l['lat'] else 'https://www.google.com/maps/search/?api=1&query=' + l['adresse'].replace(' ', '+').replace(',', '%2C')
        dist = f"{l['min']} min · {str(l['km']).replace('.', ',')} km" if l['km'] else f"{l['min']} min"
        trajet = f"Environ {l['min']} min en voiture, {str(l['km']).replace('.', ',')} km" if l['km'] else "Sur l'avenue de Namur, comme le domaine"
        items += f'''<li class="place" id="{l['id']}" data-cats="{' '.join(l['cats'])}"><button type="button" aria-expanded="false" aria-controls="{l['id']}-d"><span class="num">{i:02d}</span><span><h3>{E(l['nom'])}</h3><span class="tag">{tags}</span></span><span class="meta">{dist}</span></button>
<div class="more" id="{l['id']}-d"><p>{E(l['texte'])}</p><dl><dt>Commune</dt><dd>{E(l['commune'])}</dd><dt>Adresse</dt><dd>{E(l['adresse'])}</dd><dt>Trajet</dt><dd>{trajet} · <a href="{maps}" target="_blank" rel="noopener">Itinéraire</a></dd>{site}{info}</dl>{sitebtn}</div></li>'''
    data = {'home': {'lat': S['lat'], 'lon': S['lon']}, 'places': [{'id': l['id'], 'name': l['nom'], 'lat': l['lat'], 'lon': l['lon'], 'cats': l['cats'], 'time': f"{l['min']} min · {l['km']} km"} for l in lieux if l['lat']]}
    body = f'''<section class="pagehead">
 <div class="wrap">
  <nav class="crumbs" aria-label="Fil d'Ariane"><a href="{p.rel('')}">Accueil</a> · Nature et découvertes</nav>
  <span class="eyebrow">Nature et découvertes</span>
  <h1 class="display">À la découverte de la région.</h1>
  <p class="lead">Ciney est au cœur du Condroz, entre la Meuse et la Lesse. Pistes cyclables, promenades, châteaux, grottes et marchés de Noël : tout commence à la porte du domaine.</p>
 </div>
</section>
<section class="sec tight" style="padding-top:0">
 <div class="wrap stack">
  <div class="mapbox">{svgmap}<div class="map-consent" style="align-items:end;justify-items:end;pointer-events:none"><div style="pointer-events:auto"><button class="btn ghost" id="load-map" type="button" style="background:var(--bg)">Carte détaillée · RAVeL et promenades</button></div></div></div>
  <p class="small muted">Carte schématique : cercles à 10, 20 et 30 km. La carte détaillée affiche aussi les RAVeL, les itinéraires vélo et les sentiers de promenade balisés (OpenStreetMap et Waymarked Trails). Elle se charge seulement si vous la demandez.</p>
 </div>
</section>
<section class="sec stone">
 <div class="wrap split">
  <div class="c-1-5 stack-l rv">
   <span class="eyebrow">À vélo et à pied</span>
   <h2 class="h2">Le RAVeL et les promenades</h2>
   <p class="muted">Le RAVeL est le réseau wallon de voies lentes, réservé aux piétons, cyclistes et cavaliers. Il suit souvent d'anciennes voies de chemin de fer : peu de pentes, pas de voitures.</p>
  </div>
  <div class="c-7-6 stack rv">
   <div class="notice"><span class="eyebrow">RAVeL ligne 126 · Ciney – Huy</span><p class="muted">Environ 35 km asphaltés sur l'ancienne ligne de chemin de fer, au départ de Ciney (chemin d'Haljoux) jusqu'à Huy, où il rejoint le RAVeL de la Meuse.</p><a class="link" href="https://ravel.wallonie.be/fr/home/itineraires/local/ligne-126.html" target="_blank" rel="noopener">Voir l'itinéraire officiel</a></div>
   <div class="notice"><span class="eyebrow">Promenades balisées</span><p class="muted">Les sentiers balisés autour de Ciney et dans le Condroz sont visibles sur la carte détaillée ci-dessus. Le domaine provincial de Chevetogne, à 22 minutes, propose aussi de longues promenades en famille.</p></div>
   <p class="src">Source : portail RAVeL du Service public de Wallonie, vu le 29/11/2026.</p>
  </div>
 </div>
</section>
<section class="sec">
 <div class="wrap split">
  <div class="c-1-6 stack-l rv">
   <span class="eyebrow">En décembre</span>
   <h2 class="h2">Les Féeries de Ciney et le marché de Noël de Durbuy</h2>
  </div>
  <div class="c-8-5 stack rv" style="align-self:end">
   <div class="notice"><span class="eyebrow">À Ciney, à pied · Parc Saint-Roch</span><p class="muted">Les Féeries du Parc, au parc Saint-Roch, présentées comme le plus grand marché de Noël de Belgique, ont lieu sur trois longs week-ends : du 3 au 7, du 10 au 14 et du 17 au 21 décembre 2026. Les Féeries du Centre illuminent aussi la ville du 27 novembre 2026 au 3 janvier 2027.</p></div>
   <div class="notice"><span class="eyebrow">Activité d'hiver · Durbuy, environ 35 km</span><p class="muted">Le marché de Noël de Durbuy, dans les ruelles de celle qui se présente comme la plus petite ville du monde, ouvre les week-ends dès le 20 novembre, puis tous les jours en fin d'année jusqu'au 3 janvier 2027. Environ 33 minutes en voiture.</p></div>
   <p class="src">Dates relevées le 29/11/2026 (info-lux.com, visitwallonia.com). Elles peuvent changer : vérifiez avant de partir.</p>
  </div>
 </div>
</section>
<section class="sec">
 <div class="wrap stack-l">
  <div class="split rv"><div class="c-1-6 stack"><span class="eyebrow">Entre nature, patrimoine et art de vivre</span><h2 class="h2">Nos adresses à moins de 50 km</h2></div><p class="c-8-5 muted small" style="align-self:end">{len(lieux)} lieux, classés du plus proche au plus lointain. Le plus éloigné est à {max(l['km'] or 0 for l in lieux):.0f} km par la route. Touchez un lieu pour sa fiche. Pour le bien-être, la piscine intérieure et le sauna du gîte 1 sont sur place ; nos adresses de spas sont en cours de sélection.</p></div>
  <div class="filters rv" role="toolbar" aria-label="Filtrer par catégorie">{filt}</div>
  <ol class="places">{items}</ol>
  <p class="src">Lieux vérifiés le {date.fromisoformat(R['verifie_le']).strftime('%d/%m/%Y')}. Adresses et positions : OpenStreetMap. Durées en voiture sans trafic (OSRM), depuis l'entrée du domaine. Horaires, tarifs et périodes d'ouverture changent : consultez toujours le site du lieu. Tables gastronomiques : adresses du livret d'accueil du domaine.</p>
  <script type="application/json" id="places-data">{json.dumps(data, ensure_ascii=False)}</script>
 </div>
</section>
<section class="sec stone">
 <div class="wrap stack-l">
  <div class="rv stack"><span class="eyebrow">Des expériences à chaque saison</span><h2 class="h2">Quand venir ?</h2></div>
  <div class="seasons rv">
   <div><h3>Printemps</h3><p class="muted">Les jardins d'eau d'Annevoie et les terrasses de Freÿr reprennent vie. Les villages de pierre, Crupet et Celles, se visitent à pied.</p></div>
   <div><h3>Été</h3><p class="muted">La descente de la Lesse en kayak, le domaine de Chevetogne pour les enfants, les longues soirées d'été.</p></div>
   <div><h3>Automne</h3><p class="muted">Les forêts du Condroz et de la Famenne se colorent. C'est la saison des balades, des grottes et du feu de bois.</p></div>
   <div><h3>Hiver</h3><p class="muted">Les Féeries du Parc à Ciney, le marché de Noël de Durbuy, les abbayes et les grandes tables. Et à Ciney Expo, le Winter World, du 11 décembre 2026 au 3 janvier 2027 <span class="small">(cineyexpo.be, vu le 28/11/2026)</span>.</p></div>
  </div>
 </div>
</section>
{cta(p, 'Prolonger le séjour.', 'Une semaine ne suffit pas toujours. Demandez-nous les dates qui vous conviennent.')}'''
    page(p, 'Nature et découvertes autour de Ciney', f"Autour des Remparts à Ciney : RAVeL, promenades, Féeries de Ciney, marché de Noël de Durbuy, châteaux, abbayes, grottes de Han, kayak sur la Lesse, Dinant, Namur, Durbuy et tables gastronomiques : {len(R['lieux'])} adresses vérifiées à moins de 50 km.", body, jsonld=[lodging_ld()], og='cour-7459')


def build_localisation():
    p = Page('localisation/')
    gm = f"https://www.google.com/maps/dir/?api=1&destination={S['lat']},{S['lon']}"
    rows = ''.join(f'<tr><th scope="row">{a}</th><td>{b}</td></tr>' for a, b in [('Bruxelles', '1 h 15'), ('Luxembourg', '1 h 15'), ('Champagne', '2 h'), ('Côte belge', '2 h 30')])
    body = f'''<section class="pagehead">
 <div class="wrap">
  <nav class="crumbs" aria-label="Fil d'Ariane"><a href="{p.rel('')}">Accueil</a> · Localisation</nav>
  <span class="eyebrow">Localisation</span>
  <h1 class="display">Comment venir ?</h1>
  <p class="lead">Ciney est au centre de la Wallonie, entre Bruxelles et Luxembourg. Les Remparts sont en ville, à quelques minutes à pied du centre.</p>
 </div>
</section>
<section class="sec tight" style="padding-top:0">
 <div class="wrap split">
  <div class="c-1-5 stack-l rv">
   <span class="eyebrow">Adresse</span>
   <p class="lead" style="font-size:1.4rem">{E(S['rue'])}<br>{S['cp']} {S['ville']}, Belgique</p>
   <div class="notice"><span class="eyebrow">Important · GPS</span><p class="muted">Utilisez <b>Google Maps</b> plutôt que Waze : la position donnée par Waze pour cette adresse n'est pas correcte.</p><a class="btn" href="{gm}" target="_blank" rel="noopener">Itinéraire Google Maps</a></div>
  </div>
  <div class="c-7-6 stack rv">
   <span class="eyebrow">Une situation centrale</span>
   <div class="compare-wrap"><table class="compare"><thead><tr><th scope="col">Depuis</th><th scope="col">En voiture, environ</th></tr></thead><tbody>{rows}</tbody></table></div>
   <p class="small muted">Durées indicatives, sans trafic.</p>
  </div>
 </div>
</section>
<section class="sec tight" aria-labelledby="arrivee-t" style="padding-top:0">
 <div class="wrap stack-l">
  <div class="stack rv"><span class="eyebrow">Repères</span><h2 class="h3" id="arrivee-t">Ce que vous verrez en arrivant</h2></div>
  <div class="reperes">{''.join(f'<figure class="rv"><span class="ph r-32">{img(p, k, "(max-width:700px) 100vw, 33vw")}</span><figcaption class="small muted">{t}</figcaption></figure>' for k, t in [('pro-80', "Le portail d'entrée"), ('pro-76', 'Le parking'), ('pro-79', 'Une borne de recharge')])}</div>
 </div>
</section>
<section class="sec stone">
 <div class="wrap">
  <div class="seasons rv">
   <div><h3>En voiture</h3><p class="muted">Par l'autoroute E411 (Bruxelles – Namur – Luxembourg), puis suivez la direction de Ciney. Un parking est prévu pour chaque groupe. Le domaine compte 2 bornes de recharge pour voitures électriques.</p></div>
   <div><h3>En train</h3><p class="muted">La gare de Ciney est sur la ligne Bruxelles – Namur – Luxembourg, avec des trains InterCity directs. La gare est en ville, comme le domaine. Horaires : <a href="https://www.belgiantrain.be" target="_blank" rel="noopener">belgiantrain.be</a>.</p></div>
   <div><h3>En avion</h3><p class="muted">Les aéroports les plus proches sont ceux de Bruxelles, de Charleroi, de Liège et de Luxembourg. Depuis l'aéroport de Bruxelles, le train relie Ciney via Bruxelles ou Namur.</p></div>
   <div><h3>Sur place</h3><p class="muted">Le centre de Ciney, ses commerces et ses restaurants sont accessibles à pied. Pour visiter la région, une voiture reste le plus pratique.</p></div>
  </div>
 </div>
</section>
{cta(p)}'''
    page(p, 'Localisation : comment venir aux Remparts', "Les Remparts, Avenue de Namur 6 à Ciney : en voiture par l'E411, en train par la gare de Ciney (ligne Bruxelles – Namur – Luxembourg). Bruxelles et Luxembourg à environ 1 h 15.", body, jsonld=[lodging_ld()], og='cour-7458')

# =====================================================================
# RÉSERVATION
# =====================================================================
def booking_config():
    return {'whatsapp': S['whatsapp_num'], 'email': S['email'],
            'capacites': {g['id']: g['personnes'] for g in G} | {'domaine': sum(g['personnes'] for g in G)},
            'noms': {g['id']: f"{g['nom']} ({g['personnes']} personnes)" for g in G} | {'domaine': f'Le domaine entier ({TOT} personnes)'},
            'liens': {k: v for k, v in S['liens_reservation'].items() if v}}

def ardenne_bloc():
    """Encadré « Réserver en ligne » : liens des annonces Ardenne Étape (site.json, liens_reservation). Vide = bientôt.
    Le lien FR est remplacé par celui de la langue de la page dans main() (ardenne_partenaire)."""
    L = S['liens_reservation']
    noms = {g['id']: g['nom'] for g in G} | {'domaine': 'Le domaine entier'}
    on = [k for k in ['1', '2', '3', 'domaine'] if L.get(k)]
    off = [noms[k] for k in ['1', '2', '3'] if not L.get(k)]
    if on:
        btns = ''.join(f'<a class="btn" href="{E(L[k])}" target="_blank" rel="noopener" style="justify-self:start">Réserver le {noms[k].lower()} en ligne</a>' for k in on)
        bientot = f'<p class="small muted">{" et ".join(off).replace("Gîte 2 et Gîte 3", "Gîtes 2 et 3")} : bientôt en ligne. En attendant, envoyez-nous votre demande ici.</p>' if off else ''
        return f'<div class="notice stack" id="ardenne"><span class="eyebrow">Réserver en ligne</span><p class="small muted">Disponibilités et prix en direct sur Ardennes-Etape, notre partenaire de réservation.</p>{btns}<p class="small muted">La confirmation de réservation vous est envoyée par e-mail.</p>{bientot}</div>'
    return '<div class="notice" id="ardenne"><span class="eyebrow">Réserver en ligne</span><p class="muted small">Bientôt : la réservation en ligne de chaque gîte sur Ardenne Étape. En attendant, envoyez-nous votre demande ici.</p></div>'

def build_reserver():
    p = Page('reserver/')
    choices = ''.join(f'<label><input type="radio" name="gite" value="{g["id"]}"><b>{g["nom"]}</b><small>{g["personnes"]} personnes · {g["chambres"]} chambres</small></label>' for g in G)
    choices += f'<label><input type="radio" name="gite" value="domaine"><b>Le domaine</b><small>{TOT} personnes · les 3 gîtes</small></label>'
    body = f'''<section class="pagehead">
 <div class="wrap">
  <nav class="crumbs" aria-label="Fil d'Ariane"><a href="{p.rel('')}">Accueil</a> · Réservation</nav>
  <span class="eyebrow">Réservation</span>
  <h1 class="display">Demander un séjour.</h1>
  <p class="lead">Choisissez votre maison et vos dates. Nous vous répondons personnellement, avec la disponibilité et le tarif exacts.</p>
  <p class="lead"><strong>Séjour minimum 2 nuits.</strong> Nous ne louons jamais pour une seule nuit.</p>
 </div>
</section>
<section class="sec tight" style="padding-top:0">
 <div class="wrap split">
  <form class="form c-1-7 rv" id="booking" novalidate>
   <fieldset class="field"><legend>Votre maison</legend><div class="choice">{choices}</div><span class="small muted" id="cap-hint" aria-live="polite"></span></fieldset>
   <div class="row"><div class="field"><label for="arrivee">Arrivée (entre 16 h et 18 h)</label><input type="date" id="arrivee" name="arrivee" required></div><div class="field"><label for="depart">Départ (minimum 2 nuits)</label><input type="date" id="depart" name="depart" required></div></div>
   <div class="row"><div class="field"><label for="adultes">Adultes</label><select id="adultes" name="adultes">{''.join(f'<option{" selected" if n == 2 else ""}>{n}</option>' for n in range(1, TOT + 1))}</select></div><div class="field"><label for="enfants">Enfants</label><select id="enfants" name="enfants">{''.join(f'<option>{n}</option>' for n in range(0, 21))}</select></div></div>
   <fieldset class="field" id="ages" hidden><legend>Âge des enfants</legend><p class="small muted" style="margin:0">Pour préparer, si besoin, une chaise haute ou une table à langer.</p><div class="ages"></div></fieldset>
   <div class="field"><label for="message">Votre message (occasion, heure d'arrivée, questions)</label><textarea id="message" name="message"></textarea></div>
   <div class="row"><div class="field"><label for="nom">Nom</label><input id="nom" name="nom" autocomplete="name" required></div><div class="field"><label for="tel">Téléphone</label><input id="tel" name="tel" type="tel" autocomplete="tel"></div></div>
   <div class="field"><label for="email">E-mail</label><input id="email" name="email" type="email" autocomplete="email"></div>
   <div class="row"><div class="field"><label for="ville">Ville de provenance</label><input id="ville" name="ville" autocomplete="address-level2"></div><div class="field"><label for="pays">Pays de provenance</label><input id="pays" name="pays" autocomplete="country-name"></div></div>
   <p class="err" id="form-err" role="alert"></p>
   <div class="sendrow"><button class="btn" type="submit">Préparer ma demande</button><span id="ext-links"></span></div>
   <div class="summary" id="summary" aria-live="polite"><span class="eyebrow">Votre demande</span><pre></pre><div class="sendrow"><a class="btn" data-wa target="_blank" rel="noopener" href="#">Envoyer par WhatsApp</a><a class="btn ghost" data-mail href="#">Envoyer par e-mail</a></div><p class="small muted">Le message s'ouvre dans votre application : c'est vous qui l'envoyez. Ce site n'enregistre aucune donnée.</p></div>
   <p class="small muted">Vos données servent seulement à répondre à votre demande et à organiser votre séjour. <a href="{p.rel('confidentialite/')}">Confidentialité</a></p>
  </form>
  <aside class="c-9-4 stack-l rv">
   {ardenne_bloc()}
   <div class="notice"><span class="eyebrow">Comment ça se passe</span><ol class="muted small" style="margin:0;padding-left:1.2em;display:grid;gap:8px"><li>Vous préparez votre demande ici.</li><li>Vous l'envoyez par WhatsApp ou par e-mail.</li><li>Nous vous répondons avec la disponibilité et le tarif.</li><li>Votre réservation est confirmée par écrit.</li></ol></div>
   <div class="notice"><span class="eyebrow">Bon à savoir</span><p class="muted small"><strong>Séjour minimum 2 nuits, jamais pour une seule nuit.</strong> Arrivée entre 16 h et 18 h. Nettoyage inclus et charges comprises. Animaux non admis. Parking et 2 bornes de recharge sur le domaine. Les trois gîtes se louent aussi ensemble, mais restent séparés : on passe de l'un à l'autre par l'extérieur.</p></div>
   <div class="notice"><span class="eyebrow">Nous joindre</span><p class="small"><a href="https://wa.me/{S['whatsapp_num']}">WhatsApp {E(S['whatsapp'])}</a><br><a href="mailto:{S['email']}">{S['email']}</a></p></div>
  </aside>
 </div>
</section>
<script type="application/json" id="booking-config">{json.dumps(booking_config(), ensure_ascii=False)}</script>'''
    page(p, 'Réservation : demander un séjour', "Demandez votre séjour aux Remparts à Ciney : gîte 1 (12 personnes), gîte 2 (8 personnes), gîte 3 (6 personnes), ou le domaine entier pour 26 personnes. Réponse personnelle.", body, jsonld=[lodging_ld()], og='cour-7458')

# =====================================================================
# LIVRE D'OR (avis publics avec note, enregistrés dans Supabase « gites », table v_avis)
# =====================================================================

def build_livre():
    p = Page('livre-dor/')
    opts = ''.join(f'<option value="{g["id"]}">{g["nom"]}</option>' for g in G) + '<option value="domaine">Le domaine entier</option>'
    stars = ''.join(f'<input type="radio" id="n{n}" name="note" value="{n}"><label for="n{n}" title="{n} sur 5">★</label>' for n in range(5, 0, -1))
    body = f'''<section class="pagehead">
 <div class="wrap">
  <nav class="crumbs" aria-label="Fil d'Ariane"><a href="{p.rel('')}">Accueil</a> · Livre d'or</nav>
  <span class="eyebrow">Livre d'or</span>
  <h1 class="display">Vos mots, vos souvenirs.</h1>
  <p class="lead">Vous avez séjourné chez nous ? Laissez un avis et une note.</p>
  <p class="small muted">Tout visiteur du site peut publier un avis. Nous ne vérifions pas que son auteur a séjourné chez nous. Nous ne modifions aucun texte et nous ne masquons pas un avis parce qu'il est négatif.</p>
 </div>
</section>
<section class="sec tight" style="padding-top:0">
 <div class="wrap split">
  <div class="c-1-7 stack-l">
   <div class="avis-resume rv" id="avis-resume" hidden><span class="avis-moy" id="avis-moy"></span><span class="avis-etoiles" id="avis-et" aria-hidden="true"></span><span class="small muted" id="avis-nb"></span></div>
   <div class="avis-liste" id="avis-liste" aria-live="polite"><p class="muted" id="avis-vide">Chargement des avis…</p></div>
  </div>
  <aside class="c-9-4 stack-l">
   <form class="form notice rv" id="avis-form" novalidate>
    <span class="eyebrow">Laisser un avis</span>
    <fieldset class="field"><legend>Votre note</legend><div class="note-etoiles">{stars}</div></fieldset>
    <div class="field"><label for="a-nom">Prénom ou nom</label><input id="a-nom" name="nom" maxlength="40" autocomplete="given-name" required></div>
    <div class="field"><label for="a-gite">Votre gîte</label><select id="a-gite" name="gite"><option value="">—</option>{opts}</select></div>
    <div class="field"><label for="a-texte">Votre avis</label><textarea id="a-texte" name="texte" maxlength="1000" required></textarea></div>
    <div class="hp" aria-hidden="true"><label for="a-site">Site web</label><input id="a-site" name="site" tabindex="-1" autocomplete="off"></div>
    <p class="err" id="avis-err" role="alert"></p>
    <button class="btn" type="submit">Publier mon avis</button>
    <p class="small muted" id="avis-ok" role="status"></p>
    <p class="small muted">Votre prénom, votre note et votre avis sont visibles par tous. Pas de lien ni de donnée personnelle, s'il vous plaît. Pour faire retirer votre avis, écrivez-nous. <a href="{p.rel('confidentialite/')}">Confidentialité</a></p>
   </form>
  </aside>
 </div>
</section>
<script type="application/json" id="avis-config">{json.dumps({'api': API, 'gites': {g['id']: g['nom'] for g in G}}, ensure_ascii=False)}</script>'''
    page(p, "Livre d'or : vos avis", "Livre d'or des Remparts à Ciney : les avis et les notes laissés sur le site, et un formulaire pour laisser le vôtre.", body, jsonld=[lodging_ld()], og='cour-7458')

# =====================================================================
# SÉJOUR EN GROUPE et QUESTIONS FRÉQUENTES
# =====================================================================
def build_groupes():
    p = Page('groupes/')
    a, b, c = G
    lien = lambda *gs: ' + '.join(f'<a href="{p.rel(gite_url(g))}">{g["nom"]}</a>' for g in gs)
    somme = lambda k, *gs: sum(g[k] for g in gs)
    rows = ''.join(f'<tr><th scope="row">Jusqu\'à {somme("personnes", *gs)} personnes</th><td>{lien(*gs)}</td><td>{somme("chambres", *gs)}</td><td>{somme("sdb", *gs)}</td></tr>' for gs in [(c,), (b,), (a,), (a, b), (a, b, c)])
    L = {l['id']: l for l in R['lieux']}
    act = ''.join(f'<li><b>{E(L[k]["nom"])}</b> <span class="muted">{L[k]["min"]} min</span></li>' for k in ('padel', 'kayak', 'bocq', 'karting', 'trot', 'chevetogne', 'han'))
    body = f'''<section class="pagehead">
 <div class="wrap">
  <nav class="crumbs" aria-label="Fil d'Ariane"><a href="{p.rel('')}">Accueil</a> · Séjour en groupe</nav>
  <span class="eyebrow">Séjour en groupe</span>
  <h1 class="display">Un gîte pour grand groupe, à Ciney.</h1>
  <p class="lead">Une réunion de famille, un anniversaire, un week-end entre amis : trois gîtes voisins, de 6 à 12 personnes, à louer séparément ou ensemble.</p>
 </div>
</section>
<section class="sec tight" style="padding-top:0"><div class="wrap"><div class="ph r-219 rv">{img(p, 'pro-20', '100vw')}</div></div></section>
<section class="sec">
 <div class="wrap split">
  <div class="c-1-4 stack rv"><span class="eyebrow">Combien serez-vous ?</span><h2 class="h3">La bonne maison pour votre groupe</h2></div>
  <div class="c-5-8 stack rv"><div class="compare-wrap"><table class="compare"><thead><tr><th scope="col">Groupe</th><th scope="col">Maison</th><th scope="col">Chambres</th><th scope="col">Salles de bain</th></tr></thead><tbody>{rows}</tbody></table></div>
  <p class="small muted">Le gîte 3 est en travaux. Jusqu'à son ouverture, nous accueillons 20 personnes au maximum, dans les gîtes 1 et 2.</p></div>
 </div>
</section>
<section class="sec stone">
 <div class="wrap split">
  <div class="c-1-5 stack-l rv">
   <span class="eyebrow">Ensemble, sans se gêner</span>
   <h2 class="h3">Chacun sa maison</h2>
   <p class="muted">Chaque gîte a son entrée, sa cuisine et son jardin. Il y a autant de salles de bain que de chambres. On peut veiller dans une maison pendant que les enfants dorment dans une autre.</p>
   <p class="muted">Les gîtes ne communiquent pas par l'intérieur : on passe de l'un à l'autre par l'extérieur. La plus grande table, celle du gîte 1, compte 12 couverts.</p>
   <p class="muted">La piscine intérieure, le sauna, le billard, le flipper et le kicker sont dans le gîte 1 et réservés à ses hôtes.</p>
  </div>
  <div class="c-7-6 ph r-32 rv">{img(p, 'pro-05', '(max-width:860px) 100vw, 48vw')}</div>
 </div>
</section>
<section class="sec">
 <div class="wrap split">
  <div class="c-1-5 stack rv"><span class="eyebrow">À faire en groupe</span><h2 class="h3">Des idées pour la journée</h2><p class="muted">Durées en voiture depuis le domaine, sans trafic.</p><a class="link" href="{p.rel('decouvertes/')}">Toutes nos adresses dans la région</a></div>
  <ul class="c-7-6 stack rv" style="list-style:none;padding:0">{act}</ul>
 </div>
</section>
{cta(p, 'Parlez-nous de votre groupe.', 'Donnez-nous vos dates, le nombre de voyageurs et l’occasion. Nous vous répondons personnellement.')}'''
    page(p, 'Gîte pour grand groupe à Ciney, province de Namur', "Gîte de groupe à Ciney, en province de Namur, aux portes de l'Ardenne : 12, 20 ou 26 personnes dans trois gîtes voisins. Piscine intérieure et sauna dans le gîte 1.", body, jsonld=[lodging_ld()], og='pro-20')

def build_faq():
    p = Page('questions-frequentes/')
    r = p.rel
    ae = f' Les disponibilités et les prix du gîte 1 sont aussi en direct sur <a href="{E(S["liens_reservation"]["1"])}" target="_blank" rel="noopener">Ardennes-Etape</a>.' if S['liens_reservation'].get('1') else ''
    QR = [
     ('Les gîtes', [
      ("Quel gîte a une piscine et un sauna ?", f'Le <a href="{r("gites/gite-1/")}">gîte 1</a>. Sa piscine intérieure mesure 8 × 3 m. Elle est chauffée à 28 °C et ouverte toute l\'année. Le sauna accueille 4 personnes. Seuls les hôtes du gîte 1 y ont accès.'),
      ("Combien de personnes peuvent dormir aux Remparts ?", f'12 personnes dans le gîte 1, 8 dans le <a href="{r("gites/gite-2/")}">gîte 2</a> et 6 dans le <a href="{r("gites/gite-3/")}">gîte 3</a>, qui est encore en travaux.'),
      ("Peut-on louer plusieurs gîtes ensemble ?", f'Oui : 20 personnes dans les gîtes 1 et 2, et {TOT} avec le gîte 3 dès son ouverture. Les gîtes restent séparés : on passe de l\'un à l\'autre par l\'extérieur. <a href="{r("groupes/")}">Voir le séjour en groupe</a>.'),
      ("Partage-t-on des équipements avec d\'autres voyageurs ?", "Non. Chaque gîte a son entrée, sa cuisine, son jardin et ses équipements. Seules les 2 bornes de recharge sont communes au domaine."),
      ("Les gîtes conviennent-ils aux bébés ?", "Oui. Chaque gîte a un lit bébé et une chaise enfant."),
      ("Les animaux sont-ils admis ?", "Non, les animaux ne sont pas admis. Les gîtes sont aussi non-fumeurs à l\'intérieur.")]),
     ('La réservation', [
      ("Quelle est la durée minimum du séjour ?", "2 nuits. Nous ne louons jamais pour une seule nuit."),
      ("À quelle heure arrive-t-on et repart-on ?", "L\'arrivée se fait entre 16 h et 18 h. Le départ se fait avant 11 h."),
      ("Quel est le prix ?", 'Le prix dépend du gîte, des dates et de la durée. Le nettoyage et les charges sont compris.' + ae),
      ("Comment réserver ?", f'Envoyez votre demande avec le <a href="{r("reserver/")}">formulaire de réservation</a>, par WhatsApp ou par e-mail. Nous vous répondons avec la disponibilité et le tarif.')]),
     ('Sur place', [
      ("Où se trouvent Les Remparts ?", f'Avenue de Namur 6, à 5590 Ciney, dans le Condroz, en province de Namur. Le centre de Ciney est à quelques minutes à pied. Bruxelles et Luxembourg sont à environ 1 h 15 en voiture. <a href="{r("localisation/")}">Comment venir</a>.'),
      ("Peut-on venir en train ?", "Oui. La gare de Ciney est sur la ligne Bruxelles – Namur – Luxembourg, avec des trains InterCity directs."),
      ("Peut-on recharger une voiture électrique ?", "Oui. Le domaine a 2 bornes de recharge et un parking pour chaque groupe."),
      ("Que visiter autour de Ciney ?", f'Dinant est à 17 minutes en voiture, Namur à 26 minutes, les grottes de Han et Durbuy à 33 minutes. Le RAVeL de la ligne 126 part de Ciney vers Huy. <a href="{r("decouvertes/")}">Voir toutes nos adresses</a>.')]),
    ]
    blocs = ''.join(f'<section class="split rv faq"><h2 class="h3 c-1-4">{t}</h2><div class="c-5-8 stack-l">' + ''.join(f'<div class="stack"><h3>{E(q)}</h3><p class="muted">{a}</p></div>' for q, a in qs) + '</div></section>' for t, qs in QR)
    body = f'''<section class="pagehead">
 <div class="wrap">
  <nav class="crumbs" aria-label="Fil d'Ariane"><a href="{p.rel('')}">Accueil</a> · Questions fréquentes</nav>
  <span class="eyebrow">Avant de réserver</span>
  <h1 class="display">Questions fréquentes.</h1>
  <p class="lead">Piscine, capacité, heures d'arrivée, réservation : les réponses aux questions les plus utiles avant un séjour aux Remparts.</p>
 </div>
</section>
<section class="sec tight" style="padding-top:0"><div class="wrap stack-l" style="gap:clamp(48px,8vh,96px)">{blocs}</div></section>
{cta(p, 'Une autre question ?', 'Écrivez-nous par WhatsApp ou par e-mail. Nous vous répondons personnellement.')}'''
    page(p, 'Questions fréquentes sur nos gîtes à Ciney', "Piscine et sauna, nombre de personnes, durée minimum, heures d'arrivée, animaux, bornes de recharge : les réponses avant de réserver un gîte aux Remparts, à Ciney.", body, og='pro-01')

def build_contact():
    p = Page('contact/')
    body = f'''<section class="pagehead"><div class="wrap"><nav class="crumbs" aria-label="Fil d'Ariane"><a href="{p.rel('')}">Accueil</a> · Contact</nav><span class="eyebrow">Contact</span><h1 class="display">Nous écrire.</h1><p class="lead">Une question sur un gîte, un séjour à préparer, un souvenir de la ferme à partager : nous vous répondons personnellement.</p></div></section>
<section class="sec tight" style="padding-top:0"><div class="wrap split">
 <form class="form c-1-7" id="contact-form" novalidate>
  <div class="row"><div class="field"><label for="c-nom">Nom</label><input id="c-nom" name="nom" autocomplete="name"></div><div class="field"><label for="c-email">E-mail</label><input id="c-email" name="email" type="email" autocomplete="email"></div></div>
  <div class="field"><label for="c-msg">Message</label><textarea id="c-msg" name="message"></textarea></div>
  <p class="err" id="contact-err" role="alert"></p>
  <div class="sendrow"><button class="btn" type="submit" value="mail">Envoyer par e-mail</button><button class="btn ghost" type="submit" value="wa">Envoyer par WhatsApp</button></div>
  <p class="small muted">Le message s'ouvre dans votre application : ce site n'enregistre aucune donnée. Vos données servent seulement à vous répondre. <a href="{p.rel('confidentialite/')}">Confidentialité</a></p>
 </form>
 <aside class="c-9-4 stack-l"><div class="notice"><span class="eyebrow">Adresse</span><p>{E(S['rue'])}<br>{S['cp']} {S['ville']}, Belgique</p></div><div class="notice"><span class="eyebrow">WhatsApp</span><p><a href="https://wa.me/{S['whatsapp_num']}">{E(S['whatsapp'])}</a></p></div><div class="notice"><span class="eyebrow">E-mail</span><p><a href="mailto:{S['email']}">{S['email']}</a></p></div></aside>
</div></section>
<script type="application/json" id="booking-config">{json.dumps(booking_config(), ensure_ascii=False)}</script>'''
    page(p, 'Contact', "Contacter Les Remparts, trois gîtes à Ciney : WhatsApp, e-mail ou formulaire.", body)

def build_legal():
    p = Page('mentions-legales/')
    ex = S['exploitant']
    bce = ex['bce'] or 'à compléter'
    tva = f" · TVA : {E(ex['tva'])}" if ex.get('tva') else ''
    rpm = f"<br>{E(ex['forme'])} · {E(ex['rpm'])}" if ex.get('rpm') else ''
    enreg = f"<h2>Hébergement touristique</h2><p>Numéro d'enregistrement auprès de Tourisme Wallonie (Les Remparts) : {E(ex['enregistrement'])}</p>" if ex.get('enregistrement') else ''
    siege = f"<br>Siège social : {E(ex['siege'])}" if ex.get('siege') else ''
    body = f'''<section class="pagehead"><div class="wrap"><nav class="crumbs"><a href="{p.rel('')}">Accueil</a> · Mentions légales</nav><h1 class="h2">Mentions légales</h1></div></section>
<section class="sec tight legal" style="padding-top:0"><div class="wrap">
<h2>Éditeur du site</h2><p>Le domaine Les Remparts est exploité par {E(ex['nom'])}.{siege}<br>Numéro d'entreprise (BCE) : {E(bce)}{tva}{rpm}<br>Adresse des gîtes : {E(S['adresse'])}<br>E-mail : <a href="mailto:{S['email']}">{S['email']}</a> · Téléphone et WhatsApp : {E(S['whatsapp'])}</p>
{enreg}
<h2>Hébergement du site</h2><p>Cloudflare Pages, service de Cloudflare, Inc., 101 Townsend Street, San Francisco, CA 94107, États-Unis. Copie de secours : GitHub Pages, service de GitHub, Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, États-Unis.</p>
<h2>Propriété intellectuelle</h2><p>Les textes et photographies de ce site appartiennent aux Remparts, sauf mention contraire. Reportage photographique du gîte 1 et du domaine : © Ardennes-Étape. Toute reproduction demande une autorisation écrite.</p>
<h2>Sources et histoire</h2><p>Les informations historiques de la page « La demeure » citent leurs sources. Seuls les faits vérifiables sont présentés. Toute correction est la bienvenue.</p>
<h2>Informations pratiques</h2><p>Les informations sur les lieux de la région (adresses, durées de trajet) sont données à titre indicatif. Les horaires et tarifs des lieux cités ne sont pas reproduits : consultez leur site officiel.</p>
<h2>Réservations</h2><p>Les demandes de séjour sont confirmées par écrit par le domaine. Aucune réservation n'est conclue par ce site.</p>
</div></section>'''
    page(p, 'Mentions légales', "Mentions légales du site des Remparts, trois gîtes à Ciney.", body)
    p = Page('confidentialite/')
    body = f'''<section class="pagehead"><div class="wrap"><nav class="crumbs"><a href="{p.rel('')}">Accueil</a> · Confidentialité</nav><h1 class="h2">Confidentialité et cookies</h1></div></section>
<section class="sec tight legal" style="padding-top:0"><div class="wrap">
<h2>En bref</h2><p>Ce site ne dépose aucun cookie et n'utilise aucun outil de mesure d'audience. C'est pourquoi aucun bandeau de cookies ne s'affiche. Il n'enregistre aucune donnée personnelle, sauf les avis que vous publiez vous-même dans le livre d'or. Nous n'envoyons pas de publicité et nous ne vendons aucune donnée.</p>
<h2>Qui est responsable de vos données ?</h2><p>{E(S['exploitant']['nom'])}, {E(S['exploitant']['siege'])}, numéro d'entreprise {E(S['exploitant']['bce'])}. Pour toute question : <a href="mailto:{S['email']}">{S['email']}</a> ou {E(S['whatsapp'])}.</p>
<h2>Demandes de séjour et messages</h2><p>Les formulaires de demande de séjour et de contact préparent un message dans votre propre application (WhatsApp ou messagerie e-mail). Rien n'est envoyé ni stocké tant que vous n'avez pas vous-même envoyé ce message.</p>
<ul><li>Données : votre nom, vos coordonnées, vos dates, le nombre de voyageurs, l'âge des enfants et votre message.</li><li>But : répondre à votre demande et organiser votre séjour.</li><li>Base légale : les démarches faites à votre demande avant un contrat, puis le contrat de séjour (article 6.1.b du RGPD).</li><li>Durée : le temps de traiter la demande et le séjour. Les documents comptables sont gardés pendant la durée imposée par la loi.</li><li>Sans ces données, nous ne pouvons pas vous répondre ni confirmer un séjour.</li></ul>
<h2>Livre d'or</h2><p>Quand vous publiez un avis, nous enregistrons le prénom ou le nom que vous indiquez, votre note, votre texte, le gîte choisi, la langue et la date. Ces informations sont visibles par tous les visiteurs du site. Votre adresse IP n'est pas enregistrée avec l'avis. Base légale : votre consentement (article 6.1.a du RGPD), que vous pouvez retirer à tout moment. L'avis reste en ligne jusqu'à ce que vous demandiez son retrait : écrivez-nous et nous l'effaçons.</p>
<h2 id="guide">Guide du séjour (application des voyageurs)</h2><p>Si vous séjournez chez nous, vous recevez un lien personnel vers notre guide, sur sejour.lesremparts.be.</p>
<ul><li>Séjour : nom de la réservation, gîte, dates, heure d'arrivée, langue et codes d'accès. But : vous accueillir et vous donner les accès. Base légale : le contrat de séjour (article 6.1.b du RGPD).</li><li>Liste de courses et album photo : ce que votre groupe y ajoute. Seules les personnes qui ont votre lien les voient dans le guide. Demandez l'accord des personnes photographiées. Base légale : le service que vous demandez (article 6.1.b du RGPD).</li><li>Effacement automatique : le séjour, la liste et l'album sont effacés de notre serveur dans les 3 jours qui suivent le départ. Une copie de sauvegarde privée peut garder plus longtemps les données du séjour et la liste, mais jamais l'album. Nous effaçons aussi cette copie si vous le demandez.</li><li>Signalement de casse : votre description, votre photo, le nom de la réservation et les dates. But : réparer et suivre l'état des gîtes. Base légale : notre intérêt légitime à entretenir les gîtes (article 6.1.f du RGPD). Durée : le temps de régler et de suivre le dégât.</li><li>Mémoire de votre téléphone : le guide y garde votre langue, votre lien et vos réglages. Ces informations sont nécessaires à son fonctionnement et ne servent pas à vous suivre.</li></ul>
<h2>Qui reçoit vos données ?</h2><ul><li>Notre équipe, pour préparer et suivre votre séjour.</li><li>Supabase : base de données du livre d'or et du guide (serveurs à Francfort, dans l'Union européenne).</li><li>Cloudflare et GitHub : hébergement du site et du guide, et copie de sauvegarde privée. Ils peuvent enregistrer des journaux techniques (adresse IP) pour la sécurité du service. Cloudflare protège aussi notre adresse e-mail contre les robots avec un petit script, sans cookie.</li><li>WhatsApp (Meta) ou Microsoft Outlook, selon le moyen que vous choisissez pour nous écrire.</li><li>Ardennes-Etape, si vous réservez sur son site : sa propre politique de confidentialité s'applique.</li></ul><p>Certains de ces services sont des entreprises américaines et peuvent traiter des données hors de l'Union européenne. Ces transferts s'appuient sur les garanties prévues par le RGPD : le cadre de protection des données UE-États-Unis ou les clauses contractuelles types de la Commission européenne. Vous pouvez nous demander plus d'informations.</p>
<h2>Polices et carte</h2><p>Les polices de caractères sont hébergées sur notre site : votre navigateur ne contacte pas Google pour les afficher. La carte détaillée charge des images d'OpenStreetMap et de Waymarked Trails, seulement si vous cliquez sur « Carte détaillée ». Ces services reçoivent alors votre adresse IP.</p>
<h2>Vos droits</h2><p>Vous pouvez demander l'accès à vos données, leur correction, leur effacement, leur portabilité ou la limitation de leur utilisation. Vous pouvez aussi vous opposer à leur utilisation ou retirer votre consentement. Écrivez à <a href="mailto:{S['email']}">{S['email']}</a> : nous répondons dans un délai d'un mois. Nous ne prenons aucune décision automatisée.</p>
<p>Vous pouvez aussi introduire une plainte auprès de l'Autorité de protection des données, rue de la Presse 35, 1000 Bruxelles, <a href="https://www.autoriteprotectiondonnees.be" target="_blank" rel="noopener">autoriteprotectiondonnees.be</a>.</p>
<p class="muted small">Mis à jour le 28/12/2026.</p>
</div></section>'''
    page(p, 'Confidentialité et cookies', "Politique de confidentialité des Remparts : aucun cookie, aucune mesure d'audience, vos données et vos droits.", body)

def build_404():
    p = Page('404.html')
    p.depth = 0
    body = f'<section class="pagehead"><div class="wrap"><span class="eyebrow">Page introuvable</span><h1 class="display">Cette porte ne mène nulle part.</h1><p class="lead">La page demandée n\'existe pas ou a changé d\'adresse.</p><a class="link" href="{S["url_base"]}/">Revenir à l\'accueil</a></div></section>'
    page(p, 'Page introuvable', 'Page introuvable.', body)

# =====================================================================
def ardenne_langue(html, lang):
    """Lien partenaire Ardenne Étape dans la langue de la page (mail d'Ardenne Étape du 21/12/2026 ; pas d'ES -> EN)."""
    A = S.get('ardenne_partenaire', {})
    return html.replace(A['fr'], A.get(lang, A['en'])) if A.get('fr') else html

def empreintes():
    """{page: (date du plan de site, empreinte du titre et du contenu)} pour le site déjà généré."""
    from bs4 import BeautifulSoup
    f = os.path.join(OUT, 'sitemap.xml')
    dates = dict(re.findall(r'<loc>https?://[^/]+/([^<]*)</loc><lastmod>([^<]*)', open(f, encoding='utf-8').read())) if os.path.exists(f) else {}
    out = {}
    for u in dates or [l + q for q in PAGES if not q.endswith('.html') for l in ('', 'en/', 'nl/', 'de/', 'es/')]:
        h = os.path.join(OUT, u, 'index.html')
        if not os.path.exists(h): continue
        d = BeautifulSoup(open(h, encoding='utf-8').read(), 'lxml')
        txt = ' '.join([d.title.get_text()] + [m['content'] for m in d.find_all('meta', attrs={'name': 'description'})] + [d.main.get_text(' ')] + [i.get('src', '') for i in d.main.find_all('img')])
        out[u] = (dates.get(u), hashlib.sha1(' '.join(txt.split()).encode()).hexdigest())
    return out

def main():
    # Les photos optimisées vivent dans site/assets/img : on les garde.
    imgs = os.path.join(HERE, '..', 'site', 'assets', 'img')
    keep = os.path.join(HERE, '..', '.img-keep')
    if os.path.exists(imgs): shutil.copytree(imgs, keep, dirs_exist_ok=True)
    avant = empreintes()
    if os.path.exists(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copytree(os.path.join(HERE, 'assets'), os.path.join(OUT, 'assets'))
    if os.path.exists(keep):
        shutil.copytree(keep, os.path.join(OUT, 'assets', 'img'), dirs_exist_ok=True)
        shutil.rmtree(keep)
    build_home(); build_demeure(); build_gites()
    for g in G: build_gite(g)
    build_decouvertes(); build_localisation(); build_reserver(); build_livre(); build_groupes(); build_faq(); build_contact(); build_legal(); build_404()
    base = S['url_base'].rstrip('/')
    # Langues : la page française reçoit le sélecteur, puis chaque traduction est écrite dans <langue>/
    import i18n
    missing = {}
    for path, (doc, depth) in DOCS.items():
        dest = os.path.join(OUT, path, 'index.html') if (path.endswith('/') or path == '') else os.path.join(OUT, path)
        if path.endswith('.html'):
            open(dest, 'w', encoding='utf-8').write(doc.replace('<!--LANGS-->', ''))
            continue
        open(dest, 'w', encoding='utf-8').write(i18n.fr_page(doc, path, depth, base, PREVIEW))
        for lang in i18n.LANGS:
            d2 = os.path.join(OUT, lang, path, 'index.html')
            os.makedirs(os.path.dirname(d2), exist_ok=True)
            open(d2, 'w', encoding='utf-8').write(ardenne_langue(i18n.translate(doc, lang, path, depth, base, PREVIEW, missing), lang))
    for lang, ks in missing.items():
        print(f'  {lang} : {len(ks)} textes encore en français')
        if len(ks) < 20:
            for k in ks: print('     ', i18n.hid(k), k[:90])
    apres = empreintes()
    def modifie(u):  # la date ne change que si le contenu de la page a changé : sinon Google ignore ces dates
        d, e = avant.get(u, (None, None))
        return d if d and e == apres[u][1] else TODAY
    urls = ''.join(f'<url><loc>{base}/{l}{u}</loc><lastmod>{modifie(l + u)}</lastmod></url>' for u in PAGES if not u.endswith('.html') for l in [''] + [x + '/' for x in i18n.LANGS])
    open(os.path.join(OUT, 'sitemap.xml'), 'w').write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
    open(os.path.join(OUT, 'robots.txt'), 'w').write(('User-agent: *\nAllow: /\n' if S['indexable'] else 'User-agent: *\nDisallow: /\n') + f'Sitemap: {base}/sitemap.xml\n')
    print('OK', len(PAGES), 'pages ->', os.path.abspath(OUT))

if __name__ == '__main__':
    main()
