"""Les Remparts · traduction des pages générées (FR -> EN, NL, DE, ES).

Principe : le site est d'abord généré en français. Ensuite, chaque page est
relue : chaque « unité » de texte (contenu d'un élément qui porte du texte,
balises en ligne comprises) est cherchée dans contenu/i18n/<langue>.json.
Une unité absente reste en français et apparaît dans le rapport.

    python3 i18n.py --manquants   -> liste les unités à traduire par langue
"""
import json, os, re, sys, hashlib
from urllib.parse import quote, unquote, urljoin
from bs4 import BeautifulSoup, NavigableString, Comment

HERE = os.path.dirname(os.path.abspath(__file__))
LANGS = ['en', 'nl', 'de', 'es']
NAMES = {'fr': 'Français', 'en': 'English', 'nl': 'Nederlands', 'de': 'Deutsch', 'es': 'Español'}
LOCALE = {'fr': 'fr_BE', 'en': 'en_GB', 'nl': 'nl_BE', 'de': 'de_DE', 'es': 'es_ES'}
SKIP = {'script', 'style', 'svg', 'noscript'}
ATTRS = ['alt', 'aria-label', 'title', 'placeholder']
LETTER = re.compile(r'[A-Za-zÀ-ÿ]{2}')

def norm(s):
    return re.sub(r'\s+', ' ', s).strip()

def hid(k):
    return hashlib.sha1(k.encode('utf-8')).hexdigest()[:8]

_cache = {}
def load(lang):
    """Fichier contenu/i18n/<langue>.json : {identifiant: traduction}. « = » garde le texte français."""
    if lang not in _cache:
        f = os.path.join(HERE, 'contenu', 'i18n', f'{lang}.json')
        _cache[lang] = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}
    return _cache[lang]

def has_text(el):
    return any(isinstance(c, NavigableString) and not isinstance(c, Comment) and LETTER.search(str(c)) for c in el.children)

HREF = re.compile(r'href="([^"]*)"')

def mask(k):
    """Remplace les adresses des liens par #1, #2... pour que la clé ne dépende pas de la profondeur."""
    hrefs = []
    def rep(m):
        hrefs.append(m.group(1)); return f'href="#{len(hrefs)}"'
    return HREF.sub(rep, k), hrefs

def unmask(v, hrefs):
    return re.sub(r'href="#(\d+)"', lambda m: f'href="{hrefs[int(m.group(1)) - 1]}"' if int(m.group(1)) <= len(hrefs) else m.group(0), v)

def units(soup):
    """(élément ou texte, clé masquée, adresses) pour chaque unité de texte du corps de page."""
    out = []
    def walk(el):
        for c in el.children:
            if isinstance(c, Comment):
                continue
            if isinstance(c, NavigableString):
                if LETTER.search(str(c)) and el.name != 'title':
                    out.append((c, norm(str(c)), []))
                continue
            if c.name in SKIP or 'langs' in (c.get('class') or []):
                continue
            if has_text(c) and not c.find(['svg', 'div', 'p', 'ul', 'ol', 'section', 'h1', 'h2', 'h3', 'select', 'input', 'textarea', 'button']):
                k, h = mask(norm(c.decode_contents()))
                out.append((c, k, h))
            else:
                walk(c)
    walk(soup.body)
    if soup.title and soup.title.string:
        out.append((soup.title, norm(soup.title.string), []))
    return out

def attr_units(soup):
    out = []
    for el in soup.find_all(True):
        if el.name in ('svg',) or el.find_parent('svg'):
            continue
        for a in ATTRS:
            v = el.get(a)
            if v and LETTER.search(v):
                out.append((el, a, norm(v)))
    for m in soup.find_all('meta'):
        if m.get('name') == 'description' or m.get('property') in ('og:title', 'og:description'):
            out.append((m, 'content', norm(m['content'])))
    return out

def json_strings(soup):
    """Chaînes traduisibles dans les blocs JSON (noms des formulaires, JSON-LD)."""
    out = []
    for sc in soup.find_all('script'):
        t = sc.get('type', '')
        if sc.get('id') == 'booking-config':
            d = json.loads(sc.string)
            out += list(d['noms'].values())
        elif t == 'application/ld+json':
            d = json.loads(sc.string)
            for k in ('description',):
                if isinstance(d.get(k), str): out.append(d[k])
    return [norm(x) for x in out]

def wa_text(href):
    m = re.match(r'(https://wa\.me/\d+\?text=)(.*)$', href or '')
    return (m.group(1), unquote(m.group(2))) if m else (None, None)

def catalog(html):
    soup = BeautifulSoup(html, 'lxml')
    keys = [k for _, k, _ in units(soup)] + [k for _, _, k in attr_units(soup)] + json_strings(soup)
    for a in soup.find_all('a', href=True):
        pre, txt = wa_text(a['href'])
        if pre: keys.append(txt)
    return keys

def fix_url(u, extra):
    """Ajoute ../ aux adresses relatives des fichiers communs (assets)."""
    if not u or u.startswith(('http', '#', 'mailto:', 'tel:', 'data:', '/')):
        return u
    return extra + u if 'assets/' in u else u

def switcher(path, lang, depth_fr, preview):
    """Liens vers la même page dans les autres langues."""
    page = path + ('index.html' if preview and (path == '' or path.endswith('/')) else '')
    up = '../' * (depth_fr + (0 if lang == 'fr' else 1))
    links = []
    for l in ['fr'] + LANGS:
        href = up + ('' if l == 'fr' else l + '/') + page
        if not href: href = './'
        cur = ' aria-current="true"' if l == lang else ''
        links.append(f'<a href="{href}" hreflang="{l}" lang="{l}"{cur}>{l.upper()}</a>')
    lab = {'fr': 'Langue', 'en': 'Language', 'nl': 'Taal', 'de': 'Sprache', 'es': 'Idioma'}[lang]
    return f'<nav class="langs" aria-label="{lab}">' + ''.join(links) + '</nav>'


# Règles pour les légendes de photos, très nombreuses et construites sur le même modèle
R_ENL = re.compile(r'^Agrandir : (.+)$')
R_ROOM = re.compile(r'^(Gîte \d) · (.+?) : (.+)$')
R_PH = re.compile(r'^(\d+) photos?$')
R_CH = re.compile(r'^Chambre (\d+)$')
R_MK = re.compile(r'^(\d+) min · ([\d,]+) km$')
R_DRIVE = re.compile(r'^Environ (\d+) min en voiture, ([\d,]+) km · <a href="#1" rel="noopener" target="_blank">Itinéraire</a>$')

def parts(k):
    """Sous-textes à traduire quand une règle s'applique (sinon None)."""
    m = R_ENL.match(k)
    if m: return parts(m.group(1)) or [m.group(1)]
    m = R_ROOM.match(k)
    if m: return (parts(m.group(2)) or [m.group(2)]) + [m.group(3)]
    if R_PH.match(k) or R_CH.match(k) or R_MK.match(k) or R_DRIVE.match(k): return []
    return None

def by_rule(k, lang, T):
    P = load(lang).get('_p', {})
    sep = ' : ' if lang == 'fr' else ': '
    m = R_ENL.match(k)
    if m:
        inner = by_rule(m.group(1), lang, T) or T(m.group(1))
        return P['enlarge'] + inner if inner and 'enlarge' in P else None
    m = R_ROOM.match(k)
    if m:
        room = by_rule(m.group(2), lang, T) or T(m.group(2)); view = T(m.group(3))
        return f'{m.group(1)} · {room}{sep}{view}' if room and view else None
    m = R_PH.match(k)
    if m and 'photo' in P:
        n = int(m.group(1)); return f"{n} {P['photo'] if n == 1 else P['photos']}"
    dec = (lambda x: x.replace(',', '.')) if lang == 'en' else (lambda x: x)
    m = R_MK.match(k)
    if m:
        return f'{m.group(1)} min · {dec(m.group(2))} km'
    m = R_DRIVE.match(k)
    if m and 'drive' in P:
        return P['drive'].replace('{m}', m.group(1)).replace('{k}', dec(m.group(2)))
    m = R_CH.match(k)
    if m and 'room' in P:
        return P['room'].replace('{n}', m.group(1))
    return None

def translate(html, lang, path, depth_fr, url_base, preview, missing):
    tr = load(lang)
    def T(k):
        if parts(k) is not None:
            return by_rule(k, lang, T0) or miss(k)
        return T0(k)
    def miss(k):
        missing.setdefault(lang, set()).add(k)
        return None
    def T0(k):
        v = tr.get(hid(k))
        if v == '=':
            return k
        if v:
            return v
        missing.setdefault(lang, set()).add(k)
        return None
    soup = BeautifulSoup(html, 'lxml')
    for el, k, h in units(soup):
        v = T(k)
        if v is None:
            continue
        v = unmask(v, h)
        if isinstance(el, NavigableString):
            lead = ' ' if str(el)[:1].isspace() else ''
            trail = ' ' if str(el)[-1:].isspace() else ''
            el.replace_with(lead + v + trail)
        else:
            el.clear()
            el.append(BeautifulSoup(v, 'html.parser'))
    for el, a, k in attr_units(soup):
        v = T(k)
        if v is not None: el[a] = v
    # Carte schématique (SVG) et carte détaillée : noms des lieux traduits quand une traduction existe (16/12/2026).
    def Tq(k):
        v = tr.get(hid(norm(k)))
        return k if (not v or v == '=') else v
    for svg in soup.find_all('svg'):
        if svg.get('aria-label') and LETTER.search(svg['aria-label']):
            svg['aria-label'] = T(norm(svg['aria-label'])) or svg['aria-label']
        for el in svg.find_all(attrs={'aria-label': True}):
            el['aria-label'] = Tq(el['aria-label'])
        for t in svg.find_all('title'):
            if t.string:
                n, sep, rest = t.string.rpartition(' · ')
                t.string = (Tq(n) + sep + rest) if sep else Tq(t.string)
    for sc in soup.find_all('script', id='places-data'):
        d = json.loads(sc.string)
        for pl in d.get('places', []):
            if isinstance(pl.get('name'), str): pl['name'] = Tq(pl['name'])
        sc.string = json.dumps(d, ensure_ascii=False)
    for sc in soup.find_all('script'):
        if sc.get('id') == 'booking-config':
            d = json.loads(sc.string)
            d['noms'] = {g: (T(norm(v)) or v) for g, v in d['noms'].items()}
            sc.string = json.dumps(d, ensure_ascii=False)
        elif sc.get('type') == 'application/ld+json':
            d = json.loads(sc.string)
            if isinstance(d.get('description'), str): d['description'] = T(norm(d['description'])) or d['description']
            if isinstance(d.get('url'), str): d['url'] = d['url'].replace(url_base + '/', f'{url_base}/{lang}/', 1)
            sc.string = json.dumps(d, ensure_ascii=False)
    for a in soup.find_all('a', href=True):
        pre, txt = wa_text(a['href'])
        if pre:
            v = T(txt)
            if v: a['href'] = pre + quote(v)
    # adresses des fichiers communs : un dossier plus haut
    for el in soup.find_all(True):
        for at in ('href', 'src', 'data-full', 'data-src', 'data-src-p'):
            if el.get(at): el[at] = fix_url(el[at], '../')
        if el.get('srcset'):
            el['srcset'] = ', '.join(fix_url(p.strip(), '../') for p in el['srcset'].split(','))
    soup.html['lang'] = lang
    og = soup.find('meta', property='og:locale')
    if og: og['content'] = LOCALE[lang]
    can = soup.find('link', rel='canonical')
    if can: can['href'] = can['href'].replace(url_base + '/', f'{url_base}/{lang}/', 1)
    ogu = soup.find('meta', property='og:url')
    if ogu: ogu['content'] = ogu['content'].replace(url_base + '/', f'{url_base}/{lang}/', 1)
    return finish(soup, lang, path, depth_fr, url_base, preview)

def finish(soup, lang, path, depth_fr, url_base, preview):
    for ph in soup.find_all(string=lambda s: isinstance(s, Comment) and s.strip() == 'LANGS'):
        ph.replace_with(BeautifulSoup(switcher(path, lang, depth_fr, preview), 'html.parser'))
    head = soup.head
    for l in ['fr'] + LANGS:
        link = soup.new_tag('link', rel='alternate', hreflang=l, href=f"{url_base}/{'' if l == 'fr' else l + '/'}{path}")
        head.append(link)
    head.append(soup.new_tag('link', rel='alternate', hreflang='x-default', href=f'{url_base}/{path}'))
    # Fil d'Ariane pour Google, construit depuis celui de la page (donc déjà traduit)
    nav = soup.find('nav', class_='crumbs')
    if nav and not preview:
        ici = f"{url_base}/{'' if lang == 'fr' else lang + '/'}{path}"
        pas = [(norm(a.get_text()), urljoin(ici, a['href'])) for a in nav.find_all('a')]
        pas.append((norm(nav.get_text()).split(' · ')[-1], ici))
        sc = soup.new_tag('script', type='application/ld+json')
        sc.string = json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i, "name": n, "item": u} for i, (n, u) in enumerate(pas, 1)]}, ensure_ascii=False)
        head.append(sc)
    return '<!doctype html>\n' + str(soup.html)

def fr_page(html, path, depth_fr, url_base, preview):
    soup = BeautifulSoup(html, 'lxml')
    return finish(soup, 'fr', path, depth_fr, url_base, preview)

if __name__ == '__main__' and '--manquants' in sys.argv:
    out = os.path.join(HERE, '..', 'site')
    seen = []
    for root, _, files in os.walk(out):
        rel = os.path.relpath(root, out)
        if rel.split(os.sep)[0] in LANGS: continue
        for f in files:
            if f == 'index.html':
                for k in catalog(open(os.path.join(root, f), encoding='utf-8').read()):
                    if k not in seen: seen.append(k)
    flat = []
    for k in seen:
        ps = parts(k)
        for x in ([k] if ps is None else ps):
            if x not in flat: flat.append(x)
    seen = flat
    for lang in LANGS:
        tr = load(lang)
        miss = [k for k in seen if hid(k) not in tr]
        print(lang, len(seen), 'unités,', len(miss), 'à traduire')
    with open(os.path.join(HERE, 'contenu', 'i18n', '_fr.txt'), 'w', encoding='utf-8') as f:
        for k in seen: f.write(hid(k) + '\t' + k + '\n')
