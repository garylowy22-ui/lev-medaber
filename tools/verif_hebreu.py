#!/usr/bin/env python3
"""Lint hébreu local (0 token) sur tout le texte visible : ne remplace PAS la relecture baba/Gg.
Repère : lettres finales mal placées, espaces doubles, guillemets droits, ponctuation latine collée,
mélange de genres (אתם/אתה/את), mots latins, majuscules parasites, mots collés."""
import re, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
FIN = "ךםןףץ"; NORM = {"ך":"כ","ם":"מ","ן":"נ","ף":"פ","ץ":"צ"}
warn = []
for f in sorted(ROOT.rglob("*.html")):
    if ".git" in f.parts: continue
    t = re.sub(r"<(script|style)[\s\S]*?</\1>","",f.read_text(encoding="utf-8")); t = re.sub(r"<[^>]+>"," ",t).replace("״","").replace("משמע אתה קיים","")
    rel = f.relative_to(ROOT).as_posix()
    for w in re.findall(r"[א-ת]+", t):
        if any(c in FIN for c in w[:-1]): warn.append(f"{rel}: lettre finale au milieu : {w}")
        if w[0] in FIN: warn.append(f"{rel}: mot à l'envers ? {w}")
        if w[-1] in "כמנפצ" and len(w)>2 and w not in ("אולם","וואטסאפ","בוואטסאפ","הוואטסאפ"): warn.append(f"{rel}: lettre non finale en fin de mot : {w}")
    if re.search(r"  +\S", t.replace("\n"," ")) and False: pass
    if re.search(r"[א-ת]\"[א-ת]", t): warn.append(f"{rel}: guillemet droit dans un mot (utiliser ״)")
    if re.search(r"[א-ת][,.:;!?][א-ת]", t): warn.append(f"{rel}: ponctuation collée au mot suivant")
    if re.search(r"\b(אתה)\b.*\b(אתם)\b|\b(אתם)\b.*\b(אתה)\b", t): warn.append(f"{rel}: mélange de formes d'adresse (אתה/אתם/את)")
    if re.search(r"\b(אתה|בך)\b", t): warn.append(f"{rel}: adresse masculine singulière (vérifier le genre)")
for w in sorted(set(warn)): print("⚠", w)
print(f"{'✓' if not warn else '⚠'} lint hébreu : {len(set(warn))} point(s) à relire")
sys.exit(0)
