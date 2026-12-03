#!/usr/bin/env python3
"""data/source/cartes_he.tsv -> data/cartes.json (+ contrôles, 0 token).
Source : PDF « cartes-maagal-hakshava_neutre_A4_recto-verso » (Drive, 03/12), familles לב et הדהוד,
textes repris mot pour mot (pdftotext). Le site n'utilise que לב (seul) et הדהוד (duo ou plus).
Contrôles : familles, texte vide, texte à l'envers, formes genrées, longueur, doublons."""
import csv, json, re, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC, OUT = ROOT/"data/source/cartes_he.tsv", ROOT/"data/cartes.json"
FAM = {"lev": ("לב", "מהלב, בגוף ראשון"), "had": ("הדהוד", "הדהוד, בלי עצות")}
FINALES = "ךםןףץ"
GENRE = re.compile(r"(^|\s)(אתה|ספר|אמור|חזור|תן|קום)(\s|[?.,]|$)")
errs, cards = [], []
for r in csv.DictReader(SRC.open(encoding="utf-8"), delimiter="\t"):
    t = r["texte_site"].strip()
    if r["famille"] not in FAM: errs.append(f'{r["id"]}: famille inconnue')
    if not t: errs.append(f'{r["id"]}: texte vide')
    if not re.search(r"[֐-׿]", t): errs.append(f'{r["id"]}: pas d\'hébreu')
    if any(w[0] in FINALES for w in re.findall(r"[א-ת]+", t)): errs.append(f'{r["id"]}: lettre finale en début de mot (texte à l\'envers ?)')
    if GENRE.search(t): errs.append(f'{r["id"]}: forme genrée/impérative : {t}')
    if len(t) > 140: errs.append(f'{r["id"]}: trop long')
    cards.append({"id": r["id"], "famille": r["famille"], "label": FAM[r["famille"]][0], "texte": t})
ids = [c["texte"] for c in cards]
if len(set(ids)) != len(ids): errs.append("doublons")
if errs: print("\n".join("✗ "+e for e in errs)); sys.exit(1)
OUT.write_text(json.dumps(cards, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"✓ {len(cards)} cartes -> {OUT.relative_to(ROOT)}  (לב {sum(c['famille']=='lev' for c in cards)}, הדהוד {sum(c['famille']=='had' for c in cards)})")
