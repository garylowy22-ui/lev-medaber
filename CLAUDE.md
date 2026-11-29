# Lev Medaber (לב מדבר) : site en hébreu (RTL), statique, GitHub Pages
- Ne pas éditer à la main les `index.html` : ils sont générés. Sources : `data/site.json` (infos du cercle, WhatsApp, prix du jeu), `tools/contenu.py` (5 thèmes), `tools/build.py` (pages), `assets/`.
- Cartes : `data/source/cartes_he.tsv` -> `python3 tools/parse_cartes.py` -> `data/cartes.json`. Le PDF d'origine (gg-usine/archive/cartes-cercle) est en images : transcrit à la lecture, corrigé, neutre en genre. Seules les familles לב et הד sont en ligne.
- Tout vérifier : `tools/check.sh [dossier_captures]` (build + SEO + liens + RTL + tirage). Doit finir par ✓.
- À compléter dans `data/site.json` quand Gg répond : heure, adresse, prix du jeu. Vides = le site écrit « envoyés aux inscrits » / « sur demande », sans rien inventer.
- Hébreu : à relire par Gg en dernier. Zéro faux avis, faux chiffre, fausse page locale.
- Déploiement : le workflow Pages ne part que sur `main`. Ne pas fusionner sans accord de Gg.
