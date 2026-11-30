# Source du site officiel Les Remparts

Le site publié est dans `../site/` (généré, ne pas modifier à la main).

- Textes et données : `contenu/site.json`, `contenu/gites.json`, `contenu/region.json`.
- Générer : `python3 build.py` (Pillow requis pour les images).
- Le site reste en `noindex` tant que `indexable` vaut `false` dans `site.json`.
- Les valeurs marquées « PROVISOIRE » sont à confirmer par le propriétaire.

## Langues (FR, EN, NL, DE, ES)

Le site est écrit en français, puis traduit à la génération (`i18n.py`). Il faut `beautifulsoup4` et `lxml`.

- Traductions : `contenu/i18n/src/<langue>.txt`, une ligne « identifiant<TAB>texte » (`\n` = retour à la ligne).
- `contenu/i18n/src/same.txt` : identifiants qui gardent le texte français (noms propres, adresses).
- Après une modification d'un texte français :
  1. `python3 i18n.py --manquants` écrit `contenu/i18n/_fr.txt` (les textes et leurs identifiants) ;
  2. ajouter les lignes manquantes dans chaque `src/<langue>.txt` ;
  3. `python3 contenu/i18n/src/build_json.py`, puis `python3 build.py`.
- `build.py` affiche le nombre de « textes encore en français » par langue : il doit être 0.
- Les textes de l'interface (carte, formulaire) sont dans `assets/site.js` (dictionnaire `TX`).
