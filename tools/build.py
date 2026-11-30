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
WA_DECK = wa("שלום, אני רוצה להזמין את חפיסת הקלפים למעגל הקשבה")
def jl(o): return '<script type="application/ld+json">'+json.dumps(o, ensure_ascii=False)+'</script>'
def icon_wa(sz=22): return f'<svg viewBox="0 0 24 24" width="{sz}" height="{sz}" aria-hidden="true" focusable="false"><path fill="currentColor" d="{WA_D}"/></svg>'
def cta(label, href, cls=""): return f'<a class="btn {cls}" href="{href}" rel="noopener">{label}</a>'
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
     "organizer":{"@type":"Person","name":"גארי","url":BASE+"/"},"url":BASE+"/maagalim/"}
def biz_ld():
    return {"@context":"https://schema.org","@type":"LocalBusiness","name":NOM,"url":BASE+"/","telephone":"+"+S["whatsapp"],
     "description":"מעגלי הקשבה ודיבור בשרון ובעמק חפר.","logo":BASE+"/assets/logo.png","image":BASE+"/img/logo-og.jpg",
     "areaServed":[{"@type":"AdministrativeArea","name":n} for n in ("השרון","עמק חפר")]+[{"@type":"City","name":n} for n in ("נתניה","רעננה","חדרה",CH["ville"])]}
def crumbs_ld(items):
    return {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":BASE+p} for i,(n,p) in enumerate(items)]}
def faq_ld(items):
    return {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in items]}

PAGES = []
def page(path, title, desc, body, ld=(), prio="0.7", nav=""):
    up = BASE+"/" if path == "404.html" else "../"*path.count("/")
    home = up or "./"
    url = BASE + "/" + path.replace("index.html", "")
    t, d = E(title), E(desc)
    items = [(f"{home}#kavanot","איך זה עובד",""),("maagalim/","המעגלים","m"),("kalafim/","הקלפים","k"),(f"{home}#moi","מי מנחה",""),(f"{home}#faq","שאלות","")]
    cur = lambda k: ' aria-current="page"' if (k and nav == k) else ""
    href = lambda h: h if h.startswith(home) else up+h
    navl = "".join(f'<a href="{href(h)}"{cur(k)}>{l}</a>' for h,l,k in items)
    drawer = "".join(f'<li><a href="{href(h)}"{cur(k)}>{l}</a></li>' for h,l,k in items) + f'<li><a class="btn" href="{home}#harshama">הרשמה</a></li>'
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
<link rel="stylesheet" href="{up}assets/style.css">
{f'<link rel="icon" href="{up}assets/logo-embleme.png" type="image/png">' if LOGO else ''}
<script>document.documentElement.classList.add('js')</script>
{''.join(jl(x) for x in ld)}
</head>
<body>
<a class="skip" href="#main">דלגו לתוכן</a>
<header class="top"><nav aria-label="תפריט ראשי">
<a class="logo" href="{home}">{f'<img class="logo-img" src="{up}assets/logo-embleme.png" alt="" width="54" height="54"><span>{NOM}</span>' if LOGO else NOM}</a>
<div class="nav-links">{navl}</div>
<a class="btn nav-cta" href="{home}#harshama">הרשמה</a>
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
<p>נתקלתם בקושי באתר? <a href="{WA_JOIN}" rel="noopener">כתבו לי</a></p>
<p>תמונת הפתיחה: <bdi>Pexels (Pexels License)</bdi> · שאר הצילומים מהמעגלים עצמם</p>
<p>© {S['annee']} {NOM}</p>
</footer>
<a class="wa" href="{WA_JOIN}" rel="noopener" aria-label="שליחת הודעה בוואטסאפ" title="וואטסאפ">{icon_wa(28)}</a>
<script src="{up}assets/site.js" defer></script>
</body>
</html>
"""
    PAGES.append((path, out, prio))

def tirage(pre):
    data = json.dumps(CARTES, ensure_ascii=False).replace("</", "<\\/")
    return f"""<div class="tirage">
 <fieldset class="modes"><legend class="sr">בחירת סוג הקלפים</legend>
  <input type="radio" name="mode" id="m1" value="solo" checked><label for="m1">לבד: לב</label>
  <input type="radio" name="mode" id="m2" value="group"><label for="m2">בזוג: לב והד</label></fieldset>
 <p class="mode-help" id="mode-help"></p>
 <div class="stage">
  <button class="deck" id="deck" type="button" aria-label="לשלוף קלף מהחפיסה"><img src="{pre}img/dos-carte.jpg" alt="" width="260" height="354"><img src="{pre}img/dos-carte.jpg" alt="" width="260" height="354"><img src="{pre}img/dos-carte.jpg" alt="" width="260" height="354"><span class="hint">לגעת בחפיסה כדי לשלוף קלף</span></button>
  <div class="card" id="card"><div class="inner"><div class="back"><img src="{pre}img/dos-carte.jpg" alt="" width="260" height="354"></div>
   <div class="front"><div class="wash"></div><div class="fam" id="card-fam"></div><p class="txt" id="card-txt"></p><p class="sub" id="card-sub"></p></div></div></div>
  <div class="after" id="after"><button class="btn" id="again" type="button">עוד קלף</button>{cta(f"לחפיסה המלאה ({S['jeu']['prix']})", WA_DECK, "ghost")}</div>
  <p class="sr" id="live" role="status" aria-live="polite"></p>
 </div>
 <script type="application/json" id="cartes-data">{data}</script>
</div>"""

def formulaire():
    I = T.INSCRIPTION
    champs = json.dumps(F.get("champs", {}), ensure_ascii=False)
    radios = "".join(f'<label class="choix"><input type="radio" name="cercle" value="{E(fx(l))}"{" checked" if i==0 else ""}><span>{E(fx(l))}</span></label>' for i,(v,l) in enumerate(I["choix"]))
    return f"""<form class="inscr" id="inscr" data-action="{E(F.get('action',''))}" data-champs='{E(champs)}' data-wa="{S['whatsapp']}" novalidate>
 <label class="champ">שם<input name="nom" required autocomplete="name"></label>
 <label class="champ">טלפון<input name="tel" type="tel" required autocomplete="tel" inputmode="tel" dir="ltr"></label>
 <fieldset class="champ"><legend>מה מעניין אתכם?</legend>{radios}</fieldset>
 <label class="champ">הודעה (לא חובה)<textarea name="message" rows="3"></textarea></label>
 <p class="err" id="inscr-err" role="alert" hidden>חסר שם או טלפון.</p>
 <button class="btn" type="submit">שליחה</button>
 <p class="merci" id="inscr-merci" role="status" hidden>{E(I['merci'])}</p>
</form>"""

# ---------- ACCUEIL ----------
H, P, K, SO, A, D, M, C, I = T.HERO, T.POURQUOI, T.KAVANOT, T.SOIREE, T.APPORT, T.DOUTES, T.MOI, T.CARTES, T.INSCRIPTION
faq = [(q, fx(a)) for q, a in T.FAQ]
mosaique = "".join(photo(k, "", "mos") for k in ("circle-thread-hands", "circle-cards-altar", "circle-thread-center"))
home = f"""
<section class="hero" data-tone="nuit">
 <img class="hero-bg" src="img/hero.jpg" width="1200" height="1800" alt="{E(H['alt'])}" fetchpriority="high">
 <div class="hero-card">
  <p class="eyebrow">{NOM}</p>
  <h1>{E(H['h1'])}</h1>
  <p class="lead">{E(H['p1'])}</p>
  <p>{E(H['p2'])}</p>
  <ul class="reperes">
   <li><strong>מעגל גברים</strong><span>מ-{E(FAITS['date'])}</span></li>
   <li><strong>{E(CH['adresse'])}</strong><span>{E(FAITS['heure'])}</span></li>
   <li><strong>מעגל מעורב</strong><span>רשימת המתנה</span></li>
  </ul>
  <div class="actions">{cta("להרשמה", "#harshama")}<a class="btn ghost" href="{WA_JOIN}" rel="noopener">{icon_wa(20)}<span>לשאול בוואטסאפ</span></a></div>
  <p class="dana">המעגלים הראשונים בתרומה חופשית (דאנה)</p>
 </div>
</section>

<section id="pourquoi" class="wrap narrow" data-tone="parchemin">
 <h2>{E(P['h2'])}</h2>
 <ol class="temps">{''.join(f'<li><h3>{E(t)}</h3><p>{E(x)}</p></li>' for t,x in P['temps'])}</ol>
</section>

<section id="kavanot" class="wrap narrow" data-tone="teinte">
 <h2>{E(K['h2'])}</h2>
 <p class="lead">{E(K['intro'])}</p>
 <ol class="kavanot">{''.join(f'<li class="kav"><span class="num" aria-hidden="true">{i+1}</span><h3>{E(t)}</h3><div class="kav-body"><p>{E(x)}</p></div></li>' for i,(t,x) in enumerate(K['items']))}</ol>
</section>

<section id="soiree" class="wrap" data-tone="parchemin">
 <div class="split"><div>
  <h2>{E(SO['h2'])}</h2>
  <p>{E(SO['p'])}</p>
  <ul class="accord">{''.join(f'<li>{E(x)}</li>' for x in SO['accord'])}</ul>
 </div>
 <div class="mosaique">{mosaique}</div></div>
</section>

<section id="apport" class="wrap narrow" data-tone="cannelle">
 <h2>{E(A['h2'])}</h2>
 <p class="lead">{E(A['intro'])}</p>
 <ul class="apport">{''.join(f'<li>{E(x)}</li>' for x in A['items'])}</ul>
</section>

<section id="doutes" class="wrap" data-tone="parchemin">
 <h2>{E(D['h2'])}</h2>
 <div class="doutes">{''.join(f'<article class="doute"><h3>{E(q)}</h3><p>{E(fx(a))}</p></article>' for q,a in D['items'])}</div>
 <div id="faq" class="faq">{''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q,a in faq)}</div>
</section>

<section id="moi" class="wrap" data-tone="teinte">
 <div class="about"><figure><img src="photo-animateur.jpg" width="900" height="1200" loading="lazy" alt="{E(M['alt'])}"></figure>
 <div><h2>{E(M['h2'])}</h2>{''.join(f'<p>{E(x)}</p>' for x in M['ps'])}</div></div>
</section>

<section id="cartes" class="wrap" data-tone="cannelle">
 <div class="cartes-intro"><h2>{E(C['h2'])}</h2><p>{E(C['p'])}</p><p class="mini">{E(C['essai'])}</p></div>
 {tirage("")}
 <p class="note">{E(C['note'])} <a href="kalafim/">עוד על החפיסה</a></p>
</section>

<section id="harshama" class="wrap" data-tone="parchemin">
 <div class="split inscr-wrap"><div>
  <h2>{E(I['h2'])}</h2><p>{E(I['p'])}</p>
  {formulaire()}
 </div>
 <aside class="fiche"><h3>מעגל גברים</h3>
  <ul><li>{E(CH['adresse'])}</li><li>{E(FAITS['heure'])}</li><li>מ-{E(FAITS['date'])}, מחזור של {CH['rencontres']} מפגשים</li><li>מועדי המפגשים הבאים {E(CH.get('dates_suite',''))}</li><li>{E(CH['prix'])}</li></ul>
  <h3>מעגל מעורב</h3><p>עוד אין תאריך. אפשר להירשם לרשימת ההמתנה, ואעדכן כשייפתח.</p>
  <p class="ou">{E(I['ou'])}</p><a class="btn ghost" href="{WA_JOIN}" rel="noopener">{icon_wa(20)}<span>{S['tel_affiche']}</span></a>
 </aside></div>
</section>
"""
page("index.html", "לב מדבר | מעגלי הקשבה ודיבור בשרון ובעמק חפר",
     "מעגלי הקשבה ודיבור בשרון ובעמק חפר: יושבים במעגל, אחד מדבר וכולם מקשיבים. מעגל גברים בקדימה-צורן מ-6 בינואר, ורשימת המתנה למעגל מעורב.",
     home, [biz_ld(), faq_ld(faq), event_ld()], "1.0")

# ---------- /maagalim/ ----------
mg = f"""
<section class="wrap narrow" data-tone="parchemin"><p class="crumbs"><a href="../">לב מדבר</a> › המעגלים</p>
 <h1>מעגלי הקשבה ב{E(CH['ville'])} ובשרון</h1>
 <p class="lead">מעגל הקשבה זה דבר פשוט: כיסאות במעגל, נר באמצע, וחפץ דיבור שעובר מיד ליד. מי שמחזיק אותו מדבר. כל השאר מקשיבים.</p>
 <p>יש שני סוגים של מעגלים: מעגל גברים, ומעגל מעורב. מגיעים מנתניה, מרעננה, מחדרה, מעמק חפר ומהיישובים שבסביבה.</p></section>
<section class="wrap narrow" data-tone="teinte">
 <h2>מעגל גברים ב{E(CH['ville'])}: מחזור של {CH['rencontres']} מפגשים</h2>
 <p>רבים מאיתנו רגילים להחזיק, להסתדר ולפתור לבד, עד שזה נהיה כבד בשקט. מעגל גברים מציע מקום אחר: שיחה פשוטה, כנה ובלי תחרות, שבה אפשר להניח לרגע את העמדות ולהקשיב לקולות של גברים אחרים.</p>
 <ul class="accord"><li>{E(CH['adresse'])}, {E(FAITS['heure'])}</li><li>מ-{E(FAITS['date'])}, באותה קבוצה</li><li>מועדי המפגשים הבאים {E(CH.get('dates_suite',''))}</li><li>{E(CH['prix'])}</li></ul>
 {cta("להרשמה", "../#harshama")}
</section>
<section class="wrap narrow" data-tone="parchemin">
 <h2>מעגל מעורב</h2>
 <p>לגברים ולנשים, מכל גיל. עוד אין תאריך. אפשר להירשם לרשימת ההמתנה, ואעדכן כשייפתח.</p>
 {cta("לרשימת ההמתנה", "../#harshama", "ghost")}
 <p class="mini" style="margin-top:28px"><a href="../#kavanot">ארבע הכוונות של המעגל</a> · <a href="../#doutes">שאלות שאולי עולות לכם</a></p>
</section>
"""
page("maagalim/index.html", "מעגל גברים בקדימה-צורן ומעגלי הקשבה בשרון | לב מדבר",
     "מעגל גברים בקדימה-צורן: מחזור של 6 מפגשים מ-6 בינואר 2027, 20:30–22:30. מעגל מעורב: רשימת המתנה. מעגלי הקשבה בשרון ובעמק חפר.",
     mg, [event_ld(), crumbs_ld([(NOM,"/"),("המעגלים","/maagalim/")])], "0.9", nav="m")

# ---------- /kalafim/ ----------
kal = f"""
<section class="wrap narrow" data-tone="parchemin"><p class="crumbs"><a href="../">לב מדבר</a> › הקלפים</p>
 <h1>קלפי לב והד: קלפי שיח למעגל הקשבה</h1>
 <p class="lead">{E(C['p'])}</p></section>
<section class="wrap" data-tone="cannelle" style="padding-top:0">
 <p class="mini" style="text-align:center">{E(C['essai'])}</p>
 {tirage("../")}
 <p class="note">{E(C['note'])}</p>
</section>
<section class="wrap narrow" data-tone="teinte">
 <h2>איך משחקים</h2>
 <div class="doutes">
  <article class="doute"><h3>לבד</h3><p>שולפים קלף לב, נושמים, וכותבים במחברת מה עולה.</p></article>
  <article class="doute"><h3>בזוג</h3><p>אחד שולף קלף לב ומדבר. השני מקשיב, ואז מחזיר הד מקלף הד. מתחלפים.</p></article>
  <article class="doute"><h3>במעגל</h3><p>נר באמצע, חפץ דיבור ביד מי שמדבר, וכולם מקשיבים.</p></article>
 </div>
 <p>החפיסה הפיזית כוללת עוד קלפים: פתיחה, צ׳ק-אין וסיום, והסבר קצר איך משחקים. מחיר החפיסה: {E(S['jeu']['prix'])}. ההזמנה בהודעת וואטסאפ.</p>
 {photo("circle-cards-altar", "../", "ph-band")}
 <div class="actions">{cta(f"להזמנת החפיסה ({S['jeu']['prix']})", WA_DECK)}{cta("למעגלים", "../maagalim/", "ghost")}</div>
</section>
"""
prod = {"@context":"https://schema.org","@type":"Product","name":"קלפי לב והד: קלפי שיח למעגל הקשבה","description":"חפיסת קלפי שיח להתנסות בבית, לבד או בזוג, ולטעימה מהשאלות של מעגל הקשבה.","image":BASE+"/img/dos-carte.jpg","brand":{"@type":"Brand","name":NOM},"url":BASE+"/kalafim/"}
page("kalafim/index.html", "קלפי לב והד: קלפי שיח למעגל הקשבה | לב מדבר",
     "קלפי שיח להתנסות בבית: נסו כמה קלפי לב והד בחינם, לבד או בזוג, והזמינו את החפיסה הפיזית בוואטסאפ.",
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
print(f"✓ {len(PAGES)} pages, sitemap ({len(urls)} URL), robots.txt")
