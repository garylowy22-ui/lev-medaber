#!/usr/bin/env python3
"""Génère le site statique (accueil, /maagalim/, /kalafim/, 404), sitemap.xml et robots.txt.
Sources : data/site.json (faits), data/cartes.json (cartes), data/photos.json (photos), tools/textes.py (textes, voix de Gg).
Les pages « נושאים » (tools/contenu.py) sont gelées : plus générées, contenu conservé pour plus tard.
Usage : python3 tools/build.py"""
import json, pathlib, sys, html, datetime, shutil
from urllib.parse import quote
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT/"tools"))
import textes as T
S = json.loads((ROOT/"data/site.json").read_text(encoding="utf-8"))
CARTES = json.loads((ROOT/"data/cartes.json").read_text(encoding="utf-8"))
PHOTOS = {e["id"]: e for e in json.loads((ROOT/"data/photos.json").read_text(encoding="utf-8")).get("photos", [])}
BASE, NOM, CH, F = S["base_url"], S["nom"], S["cercle_hommes"], S.get("formulaire", {})
E = html.escape
LOGO = (ROOT/"assets/logo.png").exists()
WA_D = "M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z"

def wa(txt): return f"https://wa.me/{S['whatsapp']}?text={quote(txt)}"
WA_JOIN = wa("שלום, אשמח לשמוע על המעגלים")
WA_KIT = wa("שלום, אני רוצה את הערכה להדפסה ״מעגל הקשבה בבית״")
WA_DECK = wa("שלום, אני רוצה להזמין את חפיסת הקלפים למעגל הקשבה")
def jl(o): return '<script type="application/ld+json">'+json.dumps(o, ensure_ascii=False)+'</script>'
def icon_wa(sz=22): return f'<svg viewBox="0 0 24 24" width="{sz}" height="{sz}" aria-hidden="true" focusable="false"><path fill="currentColor" d="{WA_D}"/></svg>'
import re as _re
NEW_TAB = ' target="_blank" rel="noopener noreferrer"'
import hashlib as _h
VER=_h.md5(b''.join((ROOT/p).read_bytes() for p in ['assets/style.css','assets/site.js','img/dos-lev.jpg','img/dos-had.jpg','data/cartes.json','assets/coeur.png','assets/favicon.png'])).hexdigest()[:8]
def ext(href): return NEW_TAB if href.startswith("https://wa.me") else ""
def cta(label, href, cls=""): return f'<a class="btn {cls}" href="{href}"{ext(href)}>{label}</a>'
def md(s):
    """texte sûr + **gras** sur les ancres de sens"""
    return _re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", E(s))
def plain(s): return s.replace("**", "")
FAITS = dict(adresse=CH["adresse"], heure=CH["heure"].replace(" עד ", "–"), date=CH["date_he"].replace("יום רביעי, ", ""), n=CH["rencontres"], prix=S["jeu"]["prix"])
def fx(s): return s.format(**FAITS)

def photo(key, pre, cls="", lazy=True):
    e = PHOTOS.get(key); f = ROOT/f"img/ph-{key}.jpg"
    if not e or not f.exists(): return ""
    from PIL import Image
    w, h = Image.open(f).size
    leg = '<figcaption class="legende">נוצרה בבינה מלאכותית</figcaption>' if e.get("ai_generated") else ""
    return (f'<figure class="ph {cls}"><img src="{pre}img/ph-{key}.jpg" width="{w}" height="{h}" alt="{E(e["alt_he"])}"'
            f'{" loading=\"lazy\"" if lazy else ""} style="object-position:{e.get("pos","50% 50%")}">{leg}</figure>')

def event_ld():
    return {"@context":"https://schema.org","@type":"Event","name":f"מעגל גברים ב{CH['ville']}: מחזור של {CH['rencontres']} מפגשים",
     "description":"מעגל הקשבה לגברים: מקום לדבר מהלב ולהקשיב מהלב, במחזור של שישה מפגשים.","startDate":CH["start_iso"],"endDate":CH["end_iso"],
     "eventStatus":"https://schema.org/EventScheduled","eventAttendanceMode":"https://schema.org/OfflineEventAttendanceMode",
     "location":{"@type":"Place","name":CH["adresse"],"address":{"@type":"PostalAddress","addressLocality":CH["ville"],"addressCountry":"IL"}},
     "organizer":{"@type":"Person","name":"גרי לווי","url":BASE+"/"},"url":BASE+"/maagalim/"}
def biz_ld():
    return {"@context":"https://schema.org","@type":"LocalBusiness","name":NOM,"url":BASE+"/","telephone":"+"+S["whatsapp"],
     "description":"מעגלי הקשבה ודיבור בשרון ובעמק חפר.","logo":BASE+"/assets/logo.png","image":BASE+"/img/logo-og.jpg",
     "areaServed":[{"@type":"AdministrativeArea","name":n} for n in ("השרון","עמק חפר")]+[{"@type":"City","name":n} for n in ("נתניה","רעננה","חדרה",CH["ville"])]}
def crumbs_ld(items):
    return {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":BASE+p} for i,(n,p) in enumerate(items)]}
def faq_ld(items):
    return {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":plain(q),"acceptedAnswer":{"@type":"Answer","text":plain(a)}} for q,a in items]}

PAGES = []
def page(path, title, desc, body, ld=(), prio="0.7", nav=""):
    up = BASE+"/" if path == "404.html" else "../"*path.count("/")
    home = up or "./"
    url = BASE + "/" + path.replace("index.html", "")
    t, d = E(title), E(desc)
    items = [(f"{home}#why-circle","למה מעגל",""),(f"{home}#kavanot","ארבע הכוונות",""),("maagalim/","המעגלים","m"),("kalafim/","הקלפים","k"),(f"{home}#moi","מי מנחה",""),(f"{home}#confiance","שאלות","")]
    cur = lambda k: ' aria-current="page"' if (k and nav == k) else ""
    href = lambda h: h if h.startswith(home) else up+h
    navl = "".join(f'<a href="{href(h)}"{cur(k)}>{l}</a>' for h,l,k in items)
    drawer = "".join(f'<li><a href="{href(h)}"{cur(k)}>{l}</a></li>' for h,l,k in items) + f'<li><a class="btn" href="{home}#harshama">להצטרפות למעגל</a></li>'
    prive = T.PIED_PRIVE_FORM if F.get("action") else T.PIED_PRIVE_WA
    out = f"""<!DOCTYPE html>
<html lang="he" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t}</title>
<meta name="description" content="{d}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:locale" content="he_IL"><meta property="og:site_name" content="{NOM}">
<meta property="og:title" content="{t}"><meta property="og:description" content="{d}"><meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}/img/logo-og.jpg">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{t}"><meta name="twitter:description" content="{d}">
{'<meta name="robots" content="noindex">' if path=="404.html" else ''}<meta name="theme-color" content="#F6F1E6">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Amatic+SC:wght@700&family=Assistant:wght@600&family=Frank+Ruhl+Libre:wght@400;500;700&family=Heebo:wght@400;500;600&display=swap">
<link rel="stylesheet" href="{up}assets/style.css?v={VER}">
<link rel="icon" href="{up}assets/favicon.png?v={VER}" type="image/png">
<script>document.documentElement.classList.add('js')</script>
{''.join(jl(x) for x in ld)}
</head>
<body>
<a class="skip" href="#main">דלגו לתוכן</a>
<header class="top"><nav aria-label="תפריט ראשי">
<a class="logo" href="{home}">{f'<img class="logo-img" src="{up}assets/logo-embleme.png" alt="" width="54" height="54"><span>{NOM}</span>' if LOGO else NOM}</a>
<div class="nav-links">{navl}</div>
<a class="btn nav-cta" href="{home}#harshama">להצטרפות למעגל</a>
<button class="burger" type="button" id="burger" aria-expanded="false" aria-controls="drawer" aria-label="פתיחת התפריט"><span class="bars" aria-hidden="true"></span></button>
</nav></header>
<div class="backdrop" id="backdrop" hidden></div>
<aside class="drawer" id="drawer" role="dialog" aria-modal="true" aria-label="תפריט ניווט" hidden>
<button class="drawer-close" type="button" id="drawer-close" aria-label="סגירת התפריט">×</button>
<ul>{drawer}</ul></aside>
<main id="main">
{body}
</main>
<footer class="pied">
{f'<img src="{up}assets/logo.png" width="150" height="156" alt="לוגו לב מדבר: מדורה ולב בתוך מעגל" loading="lazy" class="pied-logo">' if LOGO else ''}
<p>{prive} המפגשים אינם טיפול ואינם תחליף לטיפול.</p>
<p>נתקלתם בקושי באתר? <a href="{WA_JOIN}"{NEW_TAB}>כתבו לי</a></p>
<p>חלק מהתמונות: <bdi>Pexels (Pexels License)</bdi> · שאר הצילומים מהמעגלים עצמם</p>
<p><img src="{up}assets/coeur.png?v={VER}" width="22" height="22" alt="" class="pied-coeur" loading="lazy"> © {S['annee']} {NOM}</p>
</footer>
<a class="wa" href="{WA_JOIN}"{NEW_TAB} aria-label="לשאול שאלה בוואטסאפ" title="לשאול שאלה בוואטסאפ">{icon_wa(28)}</a>
<script src="{up}assets/site.js?v={VER}" defer></script>
</body>
</html>
"""
    PAGES.append((path, out, prio))

def carte(i, pre):
    """une carte (dos + face) ; i = '' pour la carte לב, '2' pour la carte הדהוד (face = nouveau PDF 03/12)"""
    return (f'<div class="card" id="card{i}"><div class="inner"><div class="back"><img src="{pre}img/{'dos-had' if i else 'dos-lev'}.jpg?v={VER}" alt="" width="260" height="363"></div>'
            f'<div class="front"><img class="coeur" src="{pre}img/coeur-carte.png" alt="" width="48" height="47"><div class="fam"></div><span class="trois" aria-hidden="true">•••</span>'
            f'<p class="txt"></p><p class="sub"></p><span class="pts" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></span></div></div></div>')

def tirage(pre):
    data = json.dumps(CARTES, ensure_ascii=False).replace("</", "<\\/")
    C = T.CARTES
    return f"""<div class="tirage">
 <fieldset class="modes"><legend class="sr">בחירת סוג הקלפים</legend>
  <input type="radio" name="mode" id="m1" value="solo" checked><label for="m1">{E(C['mode_solo'])}</label>
  <input type="radio" name="mode" id="m2" value="group"><label for="m2">{E(C['mode_duo'])}</label></fieldset>
 <p class="mode-help" id="mode-help"></p>
 <div class="stage">
  <button class="deck" id="deck" type="button" aria-label="לשלוף קלף לב מהחפיסה"><img src="{pre}img/dos-lev.jpg?v={VER}" alt="" width="260" height="363"><img src="{pre}img/dos-lev.jpg?v={VER}" alt="" width="260" height="363"><img src="{pre}img/dos-lev.jpg?v={VER}" alt="" width="260" height="363"><span class="hint">{E(C['cta'])}</span></button>
  <div class="cards">{carte("", pre)}{carte("2", pre)}</div>
  <div class="after" id="after"><button class="btn" id="echo" type="button" hidden>{E(C['tirer_echo'])}</button><button class="btn" id="again" type="button" data-solo="עוד קלף" data-duo="{E(C['nouveau'])}">עוד קלף</button>{cta(f"לחפיסה המלאה ({S['jeu']['prix']})", WA_DECK, "ghost")}</div>
  <p class="sr" id="live" role="status" aria-live="polite"></p>
 </div>
 <script type="application/json" id="cartes-data">{data}</script>
</div>"""

def formulaire():
    I = T.INSCRIPTION
    champs = json.dumps(F.get("champs", {}), ensure_ascii=False)
    msgs = json.dumps({"debut": I["msg_debut"], "vide": I["msg_question_vide"],
                       "msg": {k: {d: fx(m) for d, m in v.items()} for k, v in I["msg"].items()}}, ensure_ascii=False)
    radios = "".join(f'<label class="choix"><input type="radio" name="cercle" value="{v}" data-label="{E(fx(l))}"{" checked" if i==0 else ""}><span>{E(fx(l))}</span></label>' for i,(v,l) in enumerate(I["choix"]))
    dem = "".join(f'<label class="choix"><input type="radio" name="demande" value="{v}" data-label="{E(l)}"{" checked" if i==0 else ""}><span>{E(l)}</span></label>' for i,(v,l) in enumerate(I["demandes"]))
    return f"""<form class="inscr" id="inscr" data-action="{E(F.get('action',''))}" data-champs='{E(champs)}' data-msgs='{E(msgs)}' data-wa="{S['whatsapp']}" novalidate>
 <label class="champ">שם<input name="nom" required autocomplete="name"></label>
 <label class="champ">טלפון<input name="tel" type="tel" required autocomplete="tel" inputmode="tel" dir="ltr"></label>
 <fieldset class="champ"><legend>מה מעניין אתכם?</legend>{radios}</fieldset>
 <fieldset class="champ" id="demande"><legend>{E(I['demande_titre'])}</legend><div class="choix-ligne">{dem}</div></fieldset>
 <label class="champ">הודעה (לא חובה)<textarea name="message" rows="3"></textarea></label>
 <p class="err" id="inscr-err" role="alert" hidden>חסר שם או טלפון.</p>
 <button class="btn" type="submit">שליחה</button>
 <p class="merci" id="inscr-merci" role="status" hidden>{E(I['merci'])}</p>
</form>"""

ILLU = {'coeur': '<path d="M32 51C19 42 11 34.5 11 25.5 11 18.5 16.2 13.5 22.5 13.5c4.2 0 7.6 2.3 9.5 5.8 1.9-3.5 5.3-5.8 9.5-5.8 6.3 0 11.5 5 11.5 12 0 9-8 16.5-21 25.5Z"/>', 'oreille': '<path d="M26 22.5C26 15.6 31.4 11 38 11s12 4.9 12 12c0 5.4-2.7 8.2-5.4 10.6-2.6 2.3-4.4 4-4.9 7.4-.6 4.6-3.4 8-7.9 8-4 0-6.6-2.6-7.3-6"/><path d="M32 24c0-3.6 2.7-6.3 6-6.3s6 2.6 6 6c0 2.7-1.5 4.1-3.2 5.3-1.6 1.1-2.3 2.6-2.3 4.6"/><path d="M35.5 29.5c1.4-.4 2.3-1.4 2.3-2.8"/>', 'feuille': '<path d="M14 50C14 30.5 28.5 15.5 50 14c0 20.5-15 36-36 36Z"/><path d="M14 50 44 20"/><path d="M24 40l-1.5-8.5M30 34l-1-9M24 40l8.5 1.5M30 34l9 1"/>', 'cible': '<circle cx="30" cy="34" r="17"/><circle cx="30" cy="34" r="10.5"/><circle cx="30" cy="34" r="4" fill="currentColor" stroke="none"/><path d="M30 34 49 15"/><path d="M49 15h-6.5M49 15v6.5"/>'}
WASH = {'coeur': '#EFD3C2', 'oreille': '#D9E0CC', 'feuille': '#E8DCB8', 'cible': '#EAD9BF'}
def illu(k):
    """icône line-art : un trait ocre net sur une tache de lavis très douce (sauge, ocre, or)"""
    return (f'<svg class="illu" viewBox="0 0 64 64" aria-hidden="true" focusable="false"><path class="lavis" fill="{WASH[k]}" d="M10 30C8 17 21 7 34 9c13 1 22 11 20 24-1 13-12 22-25 21C16 53 11 43 10 30Z"/>'
            f'<g fill="none" stroke="#7A5A2E" color="#7A5A2E" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{ILLU[k]}</g></svg>')

# ---------- ACCUEIL ----------
TEMO = [x for x in json.loads((ROOT/'data/temoignages.json').read_text(encoding='utf-8')).get('items', []) if x.get('consentement') is True and x.get('texte') and x.get('auteur')]
H, P, MT, K, C, CF, M, I = T.HERO, T.POURQUOI, T.MEETING, T.KAVANOT, T.CARTES, T.CONFIANCE, T.MOI, T.INSCRIPTION
faq = [(q, fx(a)) for q, a in T.FAQ]
_JOURS = ["שני","שלישי","רביעי","חמישי","שישי","שבת","ראשון"]; _MOIS = ["","ינואר","פברואר","מרץ","אפריל","מאי","יוני","יולי","אוגוסט","ספטמבר","אוקטובר","נובמבר","דצמבר"]
import datetime as _dt
_d = _dt.date.fromisoformat(CH["date_iso"])
_IC = {"clock":'<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',"pin":'<path d="M12 21s7-6.2 7-11.5A7 7 0 0 0 5 9.5C5 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',"gift":'<path d="M20 12v9H4v-9M2 7h20v5H2zM12 21V7M12 7S10 2 7.5 3.5 8 7 12 7zm0 0s2-5 4.5-3.5S16 7 12 7z"/>'}
def ico(k): return f'<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{_IC[k]}</svg>'
def prochain(pre=""):
    X = I["prochain"]; reserve = "#inscr" if not pre else pre+"#inscr"
    return f"""<article class="prochain" id="january-mens-circle">
 <div class="pr-date" aria-label="{E(CH['date_he'])}"><span>יום {_JOURS[_d.weekday()]}</span><strong>{_d.day:02d}</strong><span>{_MOIS[_d.month]} {_d.year}</span></div>
 <div class="pr-body"><p class="pr-badge">{E(X['badge'])}</p><h3>{E(fx(X['titre']))}</h3><p class="pr-desc">{E(X['desc'])}</p>
  <ul class="pr-meta"><li>{ico('clock')}<span>{E(FAITS['heure'])}</span></li><li>{ico('pin')}<span>{E(CH['adresse'])}</span></li><li>{ico('gift')}<span>{E(X['dana'])}</span></li></ul>
  <div class="actions">{cta(E(X['reserver']) + " ←", reserve)}<a class="btn ghost" href="{WA_JOIN}"{NEW_TAB}>{E(X['question'])}</a></div>
  <p class="mini pr-suite">{E(X['suite'])}</p></div></article>"""
def cercles_html(pre=""):
    return prochain(pre) + '<div class="cercles">' + "".join(f"""<article class="cercle" id="{c['id']}"><h3>{E(fx(c['titre']))}</h3>
 <ul><li>{E(fx(c['quand']))}</li><li>{E(fx(c['ou']))}</li></ul><p class="cercle-note">{E(fx(c['note']))}</p></article>""" for c in I["cercles"][1:]) + '</div>'
cercles = cercles_html(); cercles_sub = cercles_html("../")
bande = '<div class="bande" aria-hidden="true"><div class="bande-piste">' + ''.join('<ul>' + ''.join(f'<li>{E(w)}</li>' for w in T.BANDE) + '</ul>' for _ in range(2)) + '</div></div>'

_ROT = ["-1.1deg", ".8deg", "-.5deg", "1deg", "-.9deg", ".6deg"]
voix_html = "" if not TEMO else '<section id="voix" class="wrap" data-tone="parchemin">\n <h2>' + E(T.VOIX['h2']) + '</h2><p class="lead">' + E(T.VOIX['sub']) + '</p>\n <div class="voix">' + "".join(f'<figure class="mot{" mot-fonce" if i == 0 else ""}" style="--rot:{_ROT[i % 6]}"><span class="mot-bande" aria-hidden="true"></span><blockquote>{E(x["texte"])}</blockquote><cite class="mot-auteur">{E(x["auteur"])}</cite></figure>' for i, x in enumerate(TEMO)) + '</div>\n</section>'
import random as _rnd
_r = _rnd.Random(11)
_l1,_l2=[x.strip() for x in H['h1'].split('. ',1)]
h1_html=f'<span class="h1-l">{E(_l1+".")}</span> <img class="h1-coeur" src="assets/coeur.png?v={VER}" width="40" height="40" alt="" aria-hidden="true"> <span class="h1-l">{E(_l2)}</span>'
embers = "".join(f'<i style="left:{_r.uniform(43,62):.1f}%;--x:{_r.randint(-34,34)}px;--d:{_r.uniform(5,9):.1f}s;--delay:-{_r.uniform(0,9):.1f}s"></i>' for _ in range(16))
home = f"""
<section class="hero" data-tone="nuit">
 <div class="hero-photo"><img class="hero-bg" src="img/hero.jpg" width="1200" height="1800" alt="{E(H['alt'])}" fetchpriority="high">
 <div class="hero-fx" aria-hidden="true">{embers}</div></div>
 <div class="hero-veil">
  <p class="eyebrow">{E(H['eyebrow'])}</p>
  <h1>{h1_html}</h1>
  <p class="lead">{md(H['p1'])}</p>
  <a class="event-card" href="#january-mens-circle" aria-label="{E(fx(H['lead_in']))} {E(H['carte_hint'])}">
   <span class="ev"><strong>מעגל גברים</strong><span>מ-{E(FAITS['date'])}</span></span>
   <span class="ev"><strong>{E(CH['adresse'])}</strong><span>{E(FAITS['heure'])}</span></span>
   <span class="ev-hint">{E(H['carte_hint'])}</span>
  </a>
  <div class="actions">{cta("להרשמה", "#harshama")}<a class="btn ghost" href="{WA_JOIN}"{NEW_TAB}>{icon_wa(20)}<span>לשאול בוואטסאפ</span></a></div>
  <p class="dana">המעגלים הראשונים בתרומה חופשית (דאנה) · <a href="#why-circle">{E(H['decouvrir'])} ↓</a></p>
 </div>
</section>

{bande}

<section id="why-circle" class="wrap why" data-tone="parchemin">
 <img class="why-deco" src="img/deco-chaises.jpg" width="900" height="672" alt="" aria-hidden="true" loading="lazy">
 <div class="why-txt">
 <h2>{E(P['h2'])}</h2>
 <div class="why-sub">{E(P["sub"])}</div>
 <p class="lead">{md(P['lead'])}</p>
 <ol class="temps">{''.join(f'<li class="temps-i"><h3>{E(x)}</h3><p>{md(y)}</p></li>' for x,y in P['temps'])}</ol>
 <blockquote class="citation">{E(P['citation'])}</blockquote>
 </div>
</section>

<section id="meeting" class="wrap" data-tone="teinte">
 <div class="split"><div><h2>{E(MT['h2'])}</h2><p>{md(MT['p'])}</p></div>{photo(MT['photo'], "", "meeting-ph")}</div>
</section>

<section id="kavanot" class="wrap narrow" data-tone="parchemin">
 <h2>{E(K['h2'])}</h2>
 <p class="lead">{md(K['intro'])}</p>
 <div class="kav-wrap"><ul class="kavanot">{''.join(f"""<li class="kav"><h3 class="kav-h"><button class="kav-btn" type="button" aria-expanded="false" aria-controls="kav-{i}">{illu(k)}<span class="kav-t"><span class="kav-title">{E(t1)}</span><span class="kav-prev">{E(pv)}</span></span></button></h3>
  <div class="kav-body" id="kav-{i}"><p>{md(dt)}</p></div></li>""" for i,(k,t1,pv,dt) in enumerate(K['items']))}</ul>
 <div class="anneau" aria-hidden="true"><svg class="bougie" viewBox="0 0 60 110"><ellipse class="halo-b" cx="30" cy="30" rx="26" ry="28" fill="#F4D9A0" opacity=".55"/><path class="flamme" d="M30 8c7 9 9 15 9 21a9 9 0 0 1-18 0c0-6 2-12 9-21z" fill="#F2A73B"/><path d="M30 20c3 4 4 7 4 10a4 4 0 0 1-8 0c0-3 1-6 4-10z" fill="#FFE2A3"/><rect x="21" y="40" width="18" height="52" rx="4" fill="#FBF3E4" stroke="#C9A878" stroke-width="1.4"/><ellipse cx="30" cy="95" rx="22" ry="5" fill="#E8D5B0"/></svg>
  {''.join(f'<span class="noeud n{i}" data-k="{i}">{illu(k)}</span>' for i,(k,_a,_b,_c) in enumerate(K['items']))}</div></div>
</section>

<section class="wrap phrase-wrap" data-tone="teinte"><blockquote class="phrase"><p>{E(T.PHRASE['txt'])} <em>{E(T.PHRASE['fin'])}</em></p></blockquote></section>

<section id="cartes" class="wrap" data-tone="parchemin">
 <a class="rappel" href="kalafim/#cartes"><img src="img/dos-lev.jpg?v={VER}" alt="" width="260" height="363" loading="lazy"><span class="rappel-t"><strong>{E(T.TEASER['h'])}</strong><span>{E(T.TEASER['p'])}</span></span><span class="btn">{E(T.TEASER['cta'])}</span></a>
</section>

<section id="moi" class="wrap" data-tone="teinte">
 <div class="about"><figure><img src="photo-animateur.jpg" width="900" height="1200" loading="lazy" alt="{E(M['alt'])}"></figure>
 <div><h2>{E(M['h2'])}</h2>{''.join(f'<p>{md(x)}</p>' for x in M['ps'])}<blockquote class="citation citation-moi">{E(M['citation'])}</blockquote></div></div>
</section>

{voix_html}
<section id="pour-qui" class="wrap" data-tone="teinte">
 <h2>{E(T.POUR_QUI['h2'])}</h2><p class="lead">{E(T.POUR_QUI['lead'])}</p>
 <div class="pq">
  <article class="pq-col pq-oui"><h3>{E(T.POUR_QUI['oui_h'])}</h3><ul>{''.join(f'<li><span class="pq-i" aria-hidden="true">✓</span>{E(x)}</li>' for x in T.POUR_QUI['oui'])}</ul></article>
  <article class="pq-col pq-non"><h3>{E(T.POUR_QUI['non_h'])}</h3><ul>{''.join(f'<li><span class="pq-i" aria-hidden="true">×</span>{E(x)}</li>' for x in T.POUR_QUI['non'])}</ul>
   <p class="pq-fin"><strong>{E(T.POUR_QUI['fin'])}</strong></p>{cta(E(T.POUR_QUI['cta']) + " ←", "#harshama")}</article>
 </div>
</section>

<section id="confiance" class="wrap" data-tone="parchemin">
 <h2>{E(CF['h2'])}</h2>
 <div class="doutes">{''.join(f'<article class="doute"><h3>{E(q)}</h3><p>{md(a)}</p></article>' for q,a in CF['items'])}</div>
 <div id="faq" class="faq">{''.join(f'<details><summary>{E(q)}</summary><p>{md(a)}</p></details>' for q,a in faq)}</div>
</section>

<section id="harshama" class="wrap" data-tone="cannelle">
 <p class="eyebrow">{E(I['eyebrow'])}</p>
 <h2>{E(I['h2'])}</h2>
 {cercles}
 <div class="split inscr-wrap"><div>
  <h3>{E(I['form_titre'])}</h3>
  {formulaire()}
 </div>
 <aside class="fiche"><p>אפשר גם לכתוב לי ישר, בלי טופס.</p><a class="btn ghost" href="{WA_JOIN}"{NEW_TAB}>{icon_wa(20)}<span>{E(I['wa'])}</span></a><p class="mini" dir="ltr" style="text-align:right">{S['tel_affiche']}</p></aside></div>
</section>
"""
page("index.html", "לב מדבר | מעגלי הקשבה ודיבור בשרון ובעמק חפר",
     "לעצור את המרוץ. מעגלי הקשבה ודיבור מהלב בשרון ובעמק חפר. מעגל גברים בקדימה-צורן מ-6 בינואר 2027, ורשימת המתנה למעגל מעורב.",
     home, [biz_ld(), faq_ld(CF['items']+faq), event_ld()], "1.0")

# ---------- /maagalim/ (mêmes composants que l'accueil) ----------
MG, KA = T.MAAGALIM, T.KALAFIM
def tete(X, crumb):
    """en-tête de page secondaire : fil d'Ariane, surtitre, H1, lead (même style que les sections de l'accueil)"""
    return (f'<p class="crumbs"><a href="../">{NOM}</a> › {E(crumb)}</p><p class="eyebrow">{E(X["eyebrow"])}</p>'
            f'<h1 class="page-h1">{E(X["h1"])}</h1><p class="lead">{md(X["lead"])}</p>')
mg = f"""
<section class="wrap" data-tone="parchemin">
 <div class="split"><div>{tete(MG, "המעגלים")}<p>{md(MG['p'])}</p>
  <div class="actions">{cta("להרשמה", "../#harshama")}<a class="btn ghost" href="{WA_JOIN}"{NEW_TAB}>{icon_wa(20)}<span>לשאול בוואטסאפ</span></a></div></div>
 <figure class="ph meeting-ph"><img src="../img/ph-cercle-large.jpg" width="1500" height="642" alt="אנשים יושבים במעגל על הדשא בשעת שקיעה, בין עצים וגבעות" fetchpriority="high"></figure></div>
</section>
<section class="wrap" data-tone="parchemin">
 <div class="split"><div><h2>{E(MG['h2_hommes'])}</h2><p>{md(MG['hommes'])}</p></div>{photo("circle-thread-center", "../", "meeting-ph")}</div>
</section>
<section id="offres" class="wrap" data-tone="parchemin">
 <h2>{E(MG['h2_offres'])}</h2>
 {cercles_sub}
 <div class="actions">{cta("להרשמה", "../#harshama")}<a class="btn ghost" href="{WA_JOIN}"{NEW_TAB}>{icon_wa(20)}<span>לשאול בוואטסאפ</span></a></div>
 <p class="mini" style="margin-top:26px">{E(MG['liens'])} <a href="../#kavanot">ארבע הכוונות</a> · <a href="../#confiance">שאלות שעולות לפני שמגיעים</a> · <a href="../#moi">מי מנחה</a></p>
</section>
"""
page("maagalim/index.html", "מעגל גברים בקדימה-צורן ומעגלי הקשבה בשרון | לב מדבר",
     "מעגל גברים בקדימה-צורן: מחזור של 6 מפגשים מ-6 בינואר 2027, 20:30–22:30. מעגל מעורב: רשימת המתנה. מעגלי הקשבה בשרון ובעמק חפר.",
     mg, [event_ld(), crumbs_ld([(NOM,"/"),("המעגלים","/maagalim/")])], "0.9", nav="m")

# ---------- /kalafim/ (mêmes composants que l'accueil) ----------
kal = f"""
<section class="wrap narrow" data-tone="parchemin">{tete(KA, "הקלפים")}</section>
<section id="cartes" class="wrap" data-tone="parchemin" style="padding-top:0">
 <div class="cartes-grid"><div class="cartes-jeu">
  <div class="cartes-intro"><h2>{E(C['h2'])}</h2><p>{E(C['p'])}</p></div>
  {tirage("../")}
  <p class="note">{E(C['note'])}</p>
  <p class="jeu-prix">החפיסה המלאה: <strong>{E(S['jeu']['prix'])}</strong> · <a href="{WA_DECK}"{NEW_TAB}>להזמנה בוואטסאפ</a></p>
 </div>{photo("cartes-jeu", "../", "cartes-ph jeu") or photo("mains-tronc", "../", "cartes-ph")}</div>
</section>
<section class="wrap" data-tone="parchemin">
 <h2>{E(KA['h2_jeu'])}</h2>
 <div class="doutes">{''.join(f'<article class="doute"><h3>{E(q)}</h3><p>{md(a)}</p></article>' for q,a in KA['modes'])}</div>
 <div class="split"><div><h2>{E(KA['h2_jeu_physique'])}</h2><p>{md(KA['physique'])}</p>
  <p class="jeu-prix" style="text-align:start;margin-inline:0">מחיר החפיסה: <strong>{E(S['jeu']['prix'])}</strong></p>
  <div class="actions">{cta(f"להזמנת החפיסה ({S['jeu']['prix']})", WA_DECK)}{cta("למעגלים", "../maagalim/", "ghost")}</div></div>
 {photo("circle-cards-altar", "../", "meeting-ph")}</div>
</section>
<section id="erka" class="wrap" data-tone="parchemin">
 <div class="split"><div><h2>{E(T.KIT['h2'])}</h2><p>{md(T.KIT['p'])}</p>
  <ul>{''.join(f'<li>{E(x)}</li>' for x in T.KIT['items'])}</ul>
  <p class="jeu-prix" style="text-align:start;margin-inline:0">מחיר הערכה: <strong>{E(S['kit']['prix'])}</strong> · {E(T.KIT['note'])}</p>
  <div class="actions">{cta(f"להזמנת הערכה ({S['kit']['prix']})", WA_KIT)}</div></div>
 <img class="kit-ph" src="../img/kit-maagal-babait.jpg?v={VER}" alt="הערכה מודפסת: חוברת מעגל הקשבה בבית וקלפים בגודל אמיתי על שולחן" width="1000" height="667" loading="lazy"></div>
</section>
"""
prod = {"@context":"https://schema.org","@type":"Product","name":"קלפי לב מדבר: קלפי שיח למעגל הקשבה","description":"חפיסת קלפי שיח להתנסות בבית, לבד או בזוג, ולטעימה מהשאלות של מעגל הקשבה.","image":BASE+"/img/dos-lev.jpg","brand":{"@type":"Brand","name":NOM},"url":BASE+"/kalafim/"}
page("kalafim/index.html", "קלפי לב מדבר: קלפי שיח למעגל הקשבה | לב מדבר",
     "קלפי שיח להתנסות בבית: נסו כמה קלפי לב והדהוד בחינם, לבד או בזוג, והזמינו את החפיסה הפיזית בוואטסאפ.",
     kal, [prod, crumbs_ld([(NOM,"/"),("הקלפים","/kalafim/")])], "0.8", nav="k")

page("404.html", "העמוד לא נמצא | לב מדבר, מעגלי הקשבה", "העמוד שחיפשתם לא נמצא. אפשר לחזור לעמוד הראשי של לב מדבר ולמצוא מעגלי הקשבה בשרון ובעמק חפר.",
     f'<section class="wrap narrow"><h1>העמוד לא נמצא</h1><p class="lead">אולי הכתובת השתנתה. אפשר לחזור לדף הבית.</p><a class="btn" href="{BASE}/">לדף הבית</a></section>')

# ---------- écriture ----------
for vieux in ("nosim",):   # pages gelées : retirées du site publié
    if (ROOT/vieux).is_dir(): shutil.rmtree(ROOT/vieux)
today = datetime.date.today().isoformat(); urls = []
for path, out, prio in PAGES:
    f = ROOT/path; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(out, encoding="utf-8")
    if path != "404.html": urls.append((BASE+"/"+path.replace("index.html",""), prio))
(ROOT/"sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+
  "".join(f"  <url><loc>{u}</loc><lastmod>{today}</lastmod><priority>{p}</priority></url>\n" for u,p in urls)+"</urlset>\n", encoding="utf-8")
(ROOT/"robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n", encoding="utf-8")
(ROOT/"CNAME").write_text(BASE.split("//",1)[1] + "\n", encoding="utf-8")
print(f"✓ {len(PAGES)} pages, sitemap ({len(urls)} URL), robots.txt")
