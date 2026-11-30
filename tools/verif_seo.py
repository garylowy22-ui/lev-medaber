#!/usr/bin/env python3
"""Contrôles SEO/RTL/liens locaux (0 token). Usage: python3 tools/verif_seo.py"""
import re, sys, json, pathlib, html as H
from html.parser import HTMLParser
ROOT = pathlib.Path(__file__).resolve().parent.parent
S = json.loads((ROOT/"data/site.json").read_text(encoding="utf-8")); BASE = S["base_url"]
errs, warns = [], []
class P(HTMLParser):
    def __init__(s): super().__init__(); s.h1=0; s.t=None; s.title=""; s.meta={}; s.canon=None; s.links=[]; s.imgs=[]; s.ids=set(); s.ld=[]; s._ld=False; s._t=False; s.ldbuf=""; s.hs=[]
    def handle_starttag(s,tag,a):
        a=dict(a)
        if tag=="h1": s.h1+=1
        if tag in("h1","h2","h3"): s.hs.append(int(tag[1]))
        if tag=="title": s._t=True
        if tag=="meta" and a.get("name"): s.meta[a["name"]]=a.get("content","")
        if tag=="meta" and a.get("property"): s.meta[a["property"]]=a.get("content","")
        if tag=="link" and a.get("rel")=="canonical": s.canon=a.get("href")
        if tag=="a" and a.get("href"): s.links.append(a["href"])
        if tag in("link",) and a.get("href"): s.links.append(a["href"])
        if tag=="script" and a.get("src"): s.links.append(a["src"])
        if tag=="img": s.imgs.append(a)
        if "id" in a: s.ids.add(a["id"])
        if tag=="script" and a.get("type")=="application/ld+json": s._ld=True; s.ldbuf=""
    def handle_endtag(s,tag):
        if tag=="title": s._t=False
        if tag=="script" and s._ld: s._ld=False; s.ld.append(s.ldbuf)
    def handle_data(s,d):
        if s._t: s.title+=d
        if s._ld: s.ldbuf+=d
pages = [p for p in ROOT.rglob("*.html") if ".git" not in p.parts and "node_modules" not in p.parts]
for f in sorted(pages):
    rel = f.relative_to(ROOT).as_posix(); raw = f.read_text(encoding="utf-8")
    p = P(); p.feed(raw); e = lambda m: errs.append(f"{rel}: {m}")
    if not re.search(r'<html lang="he" dir="rtl"', raw): e("lang=he dir=rtl manquant")
    if p.h1 != 1: e(f"{p.h1} balises h1 (attendu 1)")
    t = H.unescape(p.title.strip()); d = p.meta.get("description","")
    if not 30 <= len(t) <= 65: e(f"title {len(t)} car. (30-65): {t}")
    if not 70 <= len(d) <= 160: e(f"description {len(d)} car. (70-160)")
    if not p.canon: e("canonical manquant")
    for k in ("og:title","og:description","og:image","og:url"):
        if k not in p.meta: e(f"{k} manquant")
    for i in p.imgs:
        if "alt" not in i: e(f"img sans alt: {i.get('src')}")
        if "width" not in i or "height" not in i: warns.append(f"{rel}: img sans width/height ({i.get('src')})")
    for x in p.ld:
        try: json.loads(x)
        except Exception as ex: e(f"JSON-LD invalide: {ex}")
    if re.search(r"[A-Za-z]{4,}", re.sub(r"<(script|style)[\s\S]*?</\1>|<[^>]+>|&\w+;","",raw)): 
        txt=re.sub(r"<(script|style)[\s\S]*?</\1>|<[^>]+>|&\w+;","",raw); lat=set(re.findall(r"[A-Za-z]{4,}",txt)); lat-= {"Pexels","License"}
        if lat: warns.append(f"{rel}: mots latins dans le texte: {sorted(lat)[:5]}")
    if '<figcaption' in raw and 'נוצרה בבינה מלאכותית' not in raw: e('légende visible sous une photo')
    if 'להמחשה' in raw: e("étiquette « להמחשה » à retirer")
    if re.search(r'<img[^>]*alt=""[^>]*class="fit"', raw): e('photo sans alt')
    # sauts de niveaux de titre
    for a,b in zip(p.hs,p.hs[1:]):
        if b-a>1: warns.append(f"{rel}: saut de titre h{a}->h{b}")
    # liens internes
    for h in p.links:
        if h.startswith(("http","mailto:","tel:","data:")): continue
        path, _, frag = h.partition("#")
        tgt = f if not path else (f.parent/path)
        if path:
            tgt = tgt.resolve()
            if tgt.is_dir(): tgt = tgt/"index.html"
            if not tgt.exists(): e(f"lien cassé: {h}"); continue
        if frag:
            q = P(); q.feed(tgt.read_text(encoding="utf-8")) if tgt.suffix==".html" else None
            if frag not in q.ids: e(f"ancre introuvable: {h}")
    # wa.me
    for h in p.links:
        if "wa.me" in h and not h.startswith(f"https://wa.me/{S['whatsapp']}"): e(f"numéro WhatsApp inattendu: {h}")
# sitemap / robots
sm = (ROOT/"sitemap.xml").read_text(encoding="utf-8"); locs = re.findall(r"<loc>(.*?)</loc>", sm)
for l in locs:
    rp = l.replace(BASE+"/","");  tgt = ROOT/(rp+"index.html" if rp.endswith("/") or rp=="" else rp)
    if not tgt.exists(): errs.append(f"sitemap: {l} sans page")
exp = len([p for p in pages if p.name!="404.html"])
if len(locs)!=exp: errs.append(f"sitemap {len(locs)} URL pour {exp} pages")
if BASE+"/sitemap.xml" not in (ROOT/"robots.txt").read_text(encoding="utf-8"): errs.append("robots.txt sans sitemap")
# JSON-LD Event ne doit pas inventer
for f in pages:
    for m in re.findall(r'"@type": ?"Event"[\s\S]{0,900}', f.read_text(encoding="utf-8")):
        if '"startDate"' not in m: errs.append(f"{f.name}: Event sans startDate")
# nombre de mots des thèmes
for f in sorted((ROOT/"nosim").glob("*/index.html")):
    txt = re.sub(r"<[^>]+>"," ",re.search(r"<article[\s\S]*?</article>",f.read_text(encoding="utf-8")).group(0)); n=len(txt.split())
    if n>520: errs.append(f"{f.parent.name}: {n} mots (>400 visé)")
    else: print(f"  thème {f.parent.name}: {n} mots")
print("\n".join("⚠ "+w for w in warns))
if errs: print("\n".join("✗ "+x for x in errs)); print(f"\n{len(errs)} erreur(s)"); sys.exit(1)
print(f"✓ SEO/RTL/liens OK ({len(pages)} pages, {len(locs)} URL au sitemap)")
