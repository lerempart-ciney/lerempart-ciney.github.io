"""Convertit src/same.txt + src/<langue>.txt en contenu/i18n/<langue>.json.
Usage : python3 contenu/i18n/src/build_json.py"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
same = open(os.path.join(HERE, 'same.txt'), encoding='utf-8').read().split()
for lang in ['en', 'nl', 'de', 'es']:
    f = os.path.join(HERE, f'{lang}.txt')
    if not os.path.exists(f): continue
    d = {i: '=' for i in same}; p = {}
    for line in open(f, encoding='utf-8'):
        line = line.rstrip('\n')
        if not line.strip() or line.startswith('#'): continue
        k, v = line.split('\t', 1)
        v = v.replace('\\n', '\n')
        if k.startswith('_p.'): p[k[3:]] = v
        else: d[k] = v
    d['_p'] = p
    json.dump(d, open(os.path.join(OUT, f'{lang}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0, sort_keys=True)
    print(lang, len(d) - 1, 'textes')
