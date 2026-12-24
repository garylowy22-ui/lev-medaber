# Lev Medaber (לב מדבר) : site en hébreu (RTL), statique, GitHub Pages

- **Ne pas éditer à la main les `.html`** : ils sont générés par `python3 tools/build.py`.
- **Textes** : `tools/textes.py`, écrits avec le skill `gg-voice` de l'usine (gg-usine : `.claude/skills/gg-voice` + `memoire/voix-gg.md`, source vécue : `livrables/cercles/cercle-1-les-noms.md`). Avant tout texte : rafraîchir gg-usine et relire ces fichiers. ⚠️ dans le fichier = formule à vérifier par Gg.
- **Faits** (dates, lieu, horaires, prix, WhatsApp, formulaire) : `data/site.json`. Cartes : `data/source/cartes_he.tsv` → `python3 tools/parse_cartes.py` → `data/cartes.json`. Photos : `data/photos.json` + `img/source/` → `python3 tools/photos.py`.
- **Pages publiées** : accueil, `/maagalim/`, `/kalafim/`, 404. Les pages « נושאים » sont **gelées** (décision de Gg, 01/12) : contenu gardé dans `tools/contenu_nosim_gele.py`, plus généré.
- **Accueil (ordre validé par Gg)** : hero (photo de nuit en fond, texte sur bloc clair) → למה מעגל → 4 kavanot (titre seul, la case s'ouvre au défilement) → la soirée → ce qu'on peut en prendre → doutes + FAQ → qui anime → tirage de cartes → inscription.
- **Mouvement** : bienvenu, tant qu'il est fin, beau et fluide (retour de Gg 04/12 : il n'a jamais dit « pas de mouvement »). Ce qu'il a rejeté : la pelote et le fil, lents et laids. Actuel : transitions de couleur, kavanot qui s'ouvrent, bandeau de mots qui défile sous le hero (CSS seul, pause au survol), retournement des cartes. Garde-fous : aucun calcul à chaque image au défilement (test de lenteur), mouvement réduit respecté.
- **Formulaire** : tant que `data/site.json > formulaire.action` est vide, il ouvre un message WhatsApp pré-rempli (rien n'est stocké). Avec l'URL `formResponse` du Google Form et les identifiants `entry.XXXX`, il envoie au Google Form (feuille Google = futur CRM).
- **Tout vérifier** : `tools/check.sh [dossier_captures]` (build, SEO, hébreu, navigateur, lenteur au défilement). Doit finir par ✓.
- **Hébreu** : relu par le relecteur (baba), puis par Gg en dernier. Zéro faux avis, faux chiffre, fausse page locale.
- **Déploiement** : le workflow Pages part sur `main`.

- **Témoignages** : `data/temoignages.json` : 3 VRAIS retours de participants, vrais noms tels que donnés par Gg (confirmé 12/2026), section visible. La section « מה שנשאר אחרי שהנר כבה » n'apparaît que s'il y a de vrais retours de participants avec `consentement:true`. Jamais de faux avis, ni de citation attribuée à un participant inventé.
- **Pour qui / pas pour qui** (« בואו נדבר תכל׳ס ») : accueil, entre « מי מנחה » et la FAQ ; âges et zones repris de `CONFIANCE`, rien d'inventé.
- **Barre fixe d'inscription** : bas d'écran, après le hero, masquée devant `#harshama` et quand le menu est ouvert. Date prise dans `data/site.json`. Aucun nombre de places affiché (pas de fausse rareté).
