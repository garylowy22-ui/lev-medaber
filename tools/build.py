#!/usr/bin/env python3
"""Génère toutes les pages (HTML statique), sitemap.xml et robots.txt.
Usage: python3 tools/build.py   (sources : data/site.json, data/cartes.json, tools/contenu.py)"""
import json, pathlib, sys, html, datetime
from urllib.parse import quote
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT/"tools"))
from contenu import NOSIM
LOGO = (ROOT/'assets/logo.png').exists()
S = json.loads((ROOT/"data/site.json").read_text(encoding="utf-8"))
CARTES = json.loads((ROOT/"data/cartes.json").read_text(encoding="utf-8"))
BASE, NOM, CH = S["base_url"], S["nom"], S["cercle_hommes"]
E = html.escape

def wa(txt): return f"https://wa.me/{S['whatsapp']}?text={quote(txt)}"
WA_JOIN = wa("שלום, אשמח לשמוע על המעגל הקרוב")
WA_MEN = wa(f"שלום, אני רוצה להירשם למעגל הגברים ב{CH['ville']}, שמתחיל ב-6 בינואר")
WA_DECK = wa("שלום, אני מעוניין בחפיסת הקלפים למעגל הקשבה. אשמח לדעת מחיר ואיך מקבלים")
def jl(o): return '<script type="application/ld+json">'+json.dumps(o, ensure_ascii=False)+'</script>'

PAGES = []  # (path, html, priority)

def heure_adresse():
    h = f"בשעות {CH['heure']}" if CH["heure"] else "השעה נשלחת לנרשמים"
    if CH["adresse"]: h += f", ב{CH['adresse']}"
    elif not CH["heure"]: h = "השעה והכתובת המדויקת נשלחות לנרשמים"
    return h
def event_ld():
    return {"@context":"https://schema.org","@type":"Event","name":f"מעגל גברים ב{CH['ville']}: מחזור של {CH['rencontres']} מפגשים",
     "description":"מעגל הקשבה לגברים: מקום לדבר מהלב ולהקשיב מהלב, במחזור של שישה מפגשים.","startDate":CH.get("start_iso",CH["date_iso"]),"endDate":CH.get("end_iso",CH["date_iso"]),
     "eventStatus":"https://schema.org/EventScheduled","eventAttendanceMode":"https://schema.org/OfflineEventAttendanceMode",
     "location":{"@type":"Place","name":CH["adresse"] or CH["ville"],"address":{"@type":"PostalAddress","addressLocality":CH["ville"],"addressCountry":"IL"}},
     "organizer":{"@type":"Person","name":"גארי","url":BASE+"/"},"url":BASE+"/maagalim/"}
def biz_ld():
    return {"@context":"https://schema.org","@type":"LocalBusiness","name":NOM,"url":BASE+"/","telephone":"+"+S["whatsapp"],
     "description":"מעגלי הקשבה ודיבור בשרון ובעמק חפר.","logo":BASE+"/assets/logo.png","image":BASE+"/img/logo-og.jpg",
     "areaServed":[{"@type":"AdministrativeArea","name":"השרון"},{"@type":"AdministrativeArea","name":"עמק חפר"},
       {"@type":"City","name":"נתניה"},{"@type":"City","name":"רעננה"},{"@type":"City","name":"חדרה"},{"@type":"City","name":CH["ville"]}]}
def crumbs_ld(items):
    return {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
      {"@type":"ListItem","position":i+1,"name":n,"item":BASE+p} for i,(n,p) in enumerate(items)]}

def page(path, title, desc, h1_html, body, ld=(), prio="0.7", og_img="/img/logo-og.jpg", nav=""):
    depth = path.count("/")
    up = BASE+"/" if path=="404.html" else "../"*depth
    url = BASE + "/" + path.replace("index.html","")
    def a(href,label,key):
        cur = ' aria-current="page"' if nav==key else ""
        return f'<a href="{up}{href}"{cur}>{label}</a>'
    t, d = E(title), E(desc)
    _items = [("maagalim/","המעגלים","m"),("nosim/","נושאים","n"),("kalafim/","הקלפים","k"),("#apropos","עליי",""),("#faq","שאלות","")]
    _cur = lambda k: ' aria-current="page"' if (k and nav==k) else ""
    NAVL = "".join(f'<a href="{up}{h}"{_cur(k)}>{l}</a>' for h,l,k in _items)
    DRAWER = "".join(f'<li><a href="{up}{h}"{_cur(k)}>{l}</a></li>' for h,l,k in _items) + f'<li><a class="btn" href="{WA_JOIN}" rel="noopener">הצטרפות</a></li>'
    out = f'''<!DOCTYPE html>
<html lang="he" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t}</title>
<meta name="description" content="{d}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:locale" content="he_IL"><meta property="og:site_name" content="{NOM}">
<meta property="og:title" content="{t}"><meta property="og:description" content="{d}"><meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}{og_img}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{t}"><meta name="twitter:description" content="{d}">
{'<meta name="robots" content="noindex">' if path=="404.html" else ''}<meta name="theme-color" content="#f6eee0">
<link rel="stylesheet" href="{up}assets/style.css">
{f'<link rel="icon" href="{up}assets/logo-embleme.png" type="image/png">' if LOGO else ''}
{''.join(jl(x) for x in ld)}
</head>
<body>
<a class="skip" href="#main">דלגו לתוכן</a>
<header class="top"><nav aria-label="תפריט ראשי">
<a class="logo" href="{up or './'}">{f'<img class="logo-img" src="{up}assets/logo-embleme.png" alt="" width="54" height="54"><span>{NOM}</span>' if LOGO else NOM}</a>
<div class="nav-links">{NAVL}</div>
<a class="btn nav-cta" href="{WA_JOIN}" rel="noopener">הצטרפות</a>
<button class="burger" type="button" id="burger" aria-expanded="false" aria-controls="drawer" aria-label="פתיחת התפריט"><span class="bars" aria-hidden="true"></span></button>
</nav></header>
<div class="backdrop" id="backdrop" hidden></div>
<aside class="drawer" id="drawer" role="dialog" aria-modal="true" aria-label="תפריט ניווט" hidden>
<button class="drawer-close" type="button" id="drawer-close" aria-label="סגירת התפריט">×</button>
<ul>{DRAWER}</ul></aside>
<main id="main">
<svg class="sentier" aria-hidden="true" focusable="false" viewBox="0 0 100 1000" preserveAspectRatio="none"><path class="sentier-ghost" pathLength="1" vector-effect="non-scaling-stroke" d="M50 0 C 92 70, 8 150, 50 230 S 92 390, 50 470 S 8 630, 50 710 S 92 870, 50 1000"/><path class="sentier-trace" pathLength="1" vector-effect="non-scaling-stroke" d="M50 0 C 92 70, 8 150, 50 230 S 92 390, 50 470 S 8 630, 50 710 S 92 870, 50 1000"/></svg>
{body}
</main>
<footer class="pied">
{f'<img src="{up}assets/logo.png" width="150" height="156" alt="לוגו לב מדבר: מדורה ולב מעשן בתוך מעגל" loading="lazy" style="width:150px;height:auto;margin-bottom:10px">' if LOGO else ''}
<p>אנו שואפים שהאתר יהיה נגיש לכולם. נתקלתם בקושי? <a href="{WA_JOIN}" rel="noopener">כתבו לנו</a></p>
<p>האתר אינו אוסף מידע אישי; פנייה בוואטסאפ מועברת ישירות אליי. המפגשים אינם טיפול ואינם תחליף לטיפול.</p>
<p>חלק מהצילומים: <bdi>Pexels (Pexels License)</bdi> · חלק מהמעגלים עצמם</p>
<p>© {S['annee']} {NOM}</p>
</footer>
<a class="wa" href="{WA_JOIN}" rel="noopener" aria-label="שליחת הודעה בוואטסאפ">וואטסאפ</a>
<script src="{up}assets/site.js" defer></script>
</body>
</html>
'''
    PAGES.append((path, out, prio))

PH = {"cercle-large":(1500,642,"אנשים יושבים במעגל סביב אש בשעת שקיעה, בין עצים וגבעות"),
      "cercle-detail":(1000,526,"אנשים יושבים זה לצד זה במעגל וקשובים זה לזה"),
      "ciel-arbres":(1500,388,"שמיים בשקיעה וענפי עצים חשופים מעל מקום המפגש"),
      "feu":(816,684,"מדורה על החוף בלילה, ובה צללית של אנשים יושבים סביבה"),
      "etoiles":(1200,540,"שמיים זרועי כוכבים בלילה מעל החוף"),
      "silhouettes":(744,432,"צללים של אנשים יושבים יחד סביב אש בלילה")}
from PIL import Image as _Im
PHX = {e["id"]: e for e in json.loads((ROOT/"data/photos.json").read_text(encoding="utf-8")).get("photos", [])} if (ROOT/"data/photos.json").exists() else {}
def _leg(txt, ai=False):
    txt = "נוצרה בבינה מלאכותית" if ai else txt
    return f'<figcaption class="legende">{E(txt)}</figcaption>' if txt else ""
def phx(key, pre="", cls="", lazy=True):
    """photo du cercle déclarée dans data/photos.json (rien si le fichier est absent)"""
    e = PHX.get(key); f = ROOT/f"img/ph-{key}.jpg"
    if not e or not f.exists(): return ""
    w, h = _Im.open(f).size
    return (f'<figure class="ph {cls}"><img class="fit" src="{pre}img/ph-{key}.jpg" width="{w}" height="{h}" alt="{E(e["alt_he"])}"'
            f'{" loading=\"lazy\"" if lazy else ""} style="object-position:{e.get("pos","50% 50%")}">{_leg(e.get("caption_he",""), e.get("ai_generated"))}</figure>')
def extra_ph(page, pre=""):
    return "".join(f'<div class="wrap band" style="padding-block:16px">{phx(k, pre, "ph-band")}</div>\n' for k,e in PHX.items() if e.get("page")==page)
ARTICLE_PHOTOS = {"hakshava":"circle-thread-hands","dibur-mitaem":"cercle-detail","had":"circle-thread-center","yomyom":"altar-candle","maavar":"feu"}
def ph(key, pre="", cls="", lazy=True):
    if key in PHX: return phx(key, pre, cls, lazy)
    w,h,alt = PH[key]
    return (f'<figure class="ph {cls}"><img src="{pre}img/ph-{key}.jpg" width="{w}" height="{h}" alt="{alt}"'
            f'{" loading=\"lazy\"" if lazy else ""}></figure>')

def cta(label, href, cls=""): return f'<a class="btn {cls}" href="{href}" rel="noopener">{label}</a>'
def faq_items():
    return [
     ("חייבים לדבר?","אין חובה לדבר: תמיד אפשר לומר ״אני עובר״."),
     ("מה קורה במעגל?","יושבים במעגל. במרכז נר וחפץ דיבור. מי שמחזיק את החפץ מדבר, וכולם מקשיבים. אין עצות ואין שיפוטים."),
     ("איפה המעגלים?",f"המעגל הקרוב הוא ב{CH['ville']}. מי שמגיע מנתניה, מרעננה, מחדרה, מעמק חפר או מהיישובים שבסביבה מוזמן להצטרף."),
     ("כמה זה עולה?","המעגלים הראשונים בתרומה חופשית (דאנה), כי אנחנו לומדים יחד."),
     ("זה טיפול?","המפגשים אינם טיפול ואינם תחליף לטיפול."),
     ("אפשר אונליין?","המפגשים הראשונים הם פנים אל פנים, בקבוצות קטנות. אונליין יתאפשר בהמשך."),
     ("איך מזמינים את חפיסת הקלפים?",f"בהודעת וואטסאפ. מחיר החפיסה {S['jeu']['prix']}, ואחזור אליכם עם דרך המסירה. אפשר גם לנסות כמה קלפים בחינם בעמוד הקלפים."),
    ]
def faq_html(items): return '<div class="faq">'+"".join(f"<details><summary>{E(q)}</summary><p>{E(a)}</p></details>" for q,a in items)+"</div>"
def faq_ld(items): return {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in items]}

men_meta = f'''<ul class="meta"><li>מתחיל ב{CH['date_he']}</li><li>מחזור של {CH['rencontres']} מפגשים, באותה קבוצה</li><li>{E(heure_adresse())}</li><li>{E(CH['prix'])}</li></ul>'''

# ---------- HOME ----------
fa = faq_items()
home = f'''
<section class="wrap hero">
 <div>
  <p class="eyebrow">{NOM}</p>
  <h1>מעגלי הקשבה ודיבור בשרון ובעמק חפר</h1>
  <p class="lead">מקום לדבר מהלב ולהקשיב מהלב. יושבים במעגל, אחד מדבר וכולם מקשיבים, בקבוצות קטנות.</p>
  <p class="pill">המעגלים הראשונים בתרומה חופשית (דאנה)</p>
  <div class="actions">{cta("אני רוצה להצטרף", WA_JOIN)}{cta("לנסות את הקלפים", "kalafim/", "ghost")}</div>
 </div>
 <figure><img src="img/hero.jpg" width="1200" height="1800" fetchpriority="high" alt="אנשים יושבים במעגל סביב מדורה על החוף בשעת ערב"></figure>
</section>

<section id="principes" class="wrap rev">
 <h2>איך זה עובד</h2>
 <p class="lead">יושבים במעגל. במרכז נר וחפץ דיבור. מי שמחזיק את החפץ מדבר, וכולם מקשיבים. אין עצות ואין שיפוטים, ואין חובה לדבר: תמיד אפשר לומר ״אני עובר״.</p>
 <div class="grid">
  <div class="panel"><span class="num" aria-hidden="true">1</span><h3>לדבר מהלב</h3><p>לספר מה חי בתוכי, בגוף ראשון, בלי להסביר ובלי להתגונן.</p></div>
  <div class="panel"><span class="num" aria-hidden="true">2</span><h3>להקשיב מהלב</h3><p>להקשיב עד הסוף, בלי להכין תשובה בזמן שהאחר מדבר.</p></div>
  <div class="panel"><span class="num" aria-hidden="true">3</span><h3>לדבר בקצרה ובאמת</h3><p>מעט מילים, ונכונות. מה שחשוב באמת.</p></div>
  <div class="panel"><span class="num" aria-hidden="true">4</span><h3>לדבר באופן ספונטני</h3><p>מה שעולה כאן ועכשיו, לא מה שהכנתי מראש.</p></div>
 </div>
 <div class="hesder"><h3>ההסכם שלנו</h3><ul><li>מה שנאמר במעגל נשאר במעגל.</li><li>מדברים על עצמנו, בגוף ראשון.</li><li>בלי עצות ובלי שיפוט.</li><li>מקשיבים עד הסוף.</li></ul></div>
 <p style="margin-top:22px"><a href="nosim/">לקרוא עוד על ההקשבה, ההד והדיבור במעגל</a></p>
</section>

<div class="wrap band">{ph("cercle-large","", "ph-band")}</div>

<section class="sec-alt"><div class="wrap rev" id="services">
 <h2>המעגלים</h2>
 <p class="lead">המפגשים הראשונים הם פנים אל פנים, בקבוצות קטנות. אונליין יתאפשר בהמשך.</p>
 <div class="feature">
  <div><p class="eyebrow">המעגל הקרוב</p><h3>מעגל גברים ב{E(CH['ville'])}</h3>
   <p>מרחב בין גברים: כנות, שקט ואחווה. מחזור של {CH['rencontres']} מפגשים, כדי שיהיה זמן להכיר ולהתקרב.</p>
   <div class="actions">{cta("להרשמה בוואטסאפ", WA_MEN)}{cta("כל הפרטים", "maagalim/", "ghost")}</div></div>
  {men_meta}
 </div>
 <div class="grid" style="margin-top:22px">
  <div class="panel"><h3>מעגל פתוח</h3><p>ערב של דיבור והקשבה, לכל מי שרוצה להיות חלק.</p></div>
  <div class="panel"><h3>סדנאות</h3><p>מפגש ממוקד סביב נושא אחד, עם תרגילים מהמסורת של מעגל ההקשבה.</p></div>
  <div class="panel"><h3>ליווי אישי</h3><p>שיחה אחד על אחד, בקצב שלך.</p></div>
 </div>
</div></section>

<section class="wrap rev">
 <div class="split"><div><h2>איפה, ולמי</h2>
 <p class="lead">אנחנו מתחילים ב{E(CH['ville'])}, בלב השרון. מי שמגיע מנתניה, מרעננה, מחדרה, מעמק חפר או מהקיבוצים והמושבים שבסביבה מוזמן להצטרף. אם יהיו מעגלים נוספים, נעדכן כאן.</p></div>
 {ph("cercle-detail","","ph-arch")}</div>
</section>

<section class="sec-alt"><div class="wrap rev">
 <div class="grid" style="grid-template-columns:1fr 1fr">
  <div><h2>קלפי מעגל הקשבה</h2><p>חפיסת קלפים עם שאלות והזמנות לדבר ולהקשיב מהלב. אפשר לנסות כמה קלפים בחינם, ולהזמין את החפיסה בוואטסאפ.</p><div class="actions">{cta("לנסות קלף", "kalafim/")}{cta("להזמין חפיסה", WA_DECK, "ghost")}</div></div>
  <div style="text-align:center"><img src="img/dos-carte.jpg" width="260" height="354" loading="lazy" alt="גב הקלף: אגודת עשבי תיבול מיובשים וגבישים בצבעי מים" style="border-radius:14px;border:1px solid var(--line);max-width:260px;width:100%;height:auto"></div>
 </div>
</div></section>

<section id="apropos" class="wrap rev"><div class="about">
 <figure><img src="photo-animateur.jpg" width="900" height="1200" loading="lazy" alt="גארי, מנחה המעגלים"></figure>
 <div><h2>עליי</h2>
 <p>שמי גארי. אני לומד הנחיית מעגלי הקשבה בהכשרת ״הלב השומע״, ומנחה מעגלי תפילה ושירה קדושה סביב האש. המעגלים הראשונים שלי הם בתרומה חופשית (דאנה), כי אנחנו לומדים יחד. אני לא מומחה שיושב מול שולחן: אני יושב איתכם במעגל.</p></div>
</div></section>

<section id="faq" class="wrap narrow rev"><h2>שאלות נפוצות</h2>{faq_html(fa)}</section>

<div class="wrap band">{ph("ciel-arbres","","ph-band")}</div>
{extra_ph("home")}
<section id="contact" class="wrap cta-band rev"><h2>הצטרפות</h2>
 <p>שלחו לי הודעה עם השם והמעגל שמעניין אתכם, ואחזור אליכם עם התאריך הקרוב. אני לא שולח שום דבר אחר.</p>{cta("אני רוצה להצטרף", WA_JOIN)}</section>
'''
page("index.html", "לב מדבר | מעגלי הקשבה ודיבור בשרון ובעמק חפר",
     "מעגלי הקשבה ודיבור בשרון ובעמק חפר: מקום לדבר מהלב ולהקשיב מהלב, בקבוצות קטנות. מעגל גברים בקדימה-צורן מ-6 בינואר.",
     "", home, [biz_ld(), faq_ld(fa), event_ld()], "1.0")

# ---------- MAAGALIM ----------
mg = f'''
<section class="wrap narrow"><p class="crumbs"><a href="../">לב מדבר</a> › המעגלים</p>
 <h1>מעגלי הקשבה ב{E(CH['ville'])} ובשרון</h1>
 <p class="lead">קבוצות קטנות, פנים אל פנים. יושבים במעגל, אחד מדבר וכולם מקשיבים. מי שמגיע מנתניה, רעננה, חדרה, עמק חפר או היישובים שבסביבה מוזמן.</p></section>
<div class="wrap band" style="padding-top:0;padding-bottom:36px">{ph("ciel-arbres","../","ph-band",False)}</div>
<section class="wrap narrow" style="padding-top:0"><div class="feature" style="grid-template-columns:1fr">
 <div><p class="eyebrow">המעגל הקרוב</p><h2>מעגל גברים ב{E(CH['ville'])}: מחזור של {CH['rencontres']} מפגשים</h2>
 <p>מרחב בין גברים: כנות, שקט ואחווה. אנחנו נפגשים באותה קבוצה {CH['rencontres']} פעמים, כדי שיהיה זמן להכיר, להאט, ולאט לאט לדבר ביותר אמת.</p></div>
 {men_meta}
 <div class="actions">{cta("להרשמה בוואטסאפ", WA_MEN)}</div>
 <p style="color:var(--soft);font-size:16px;margin:8px 0 0">מועדי חמשת המפגשים הבאים {CH.get('dates_suite','יימסרו בהרשמה')}. ההרשמה בהודעה אחת, בלי טפסים.</p></div></section>
<div class="wrap band" style="padding-top:0;padding-bottom:36px">{ph("cercle-large","../","ph-band")}</div>
<section class="wrap narrow" style="padding-top:0"><h2>סוגי המפגשים</h2><div class="grid">
 <div class="panel"><h3>מעגל פתוח</h3><p>ערב של דיבור והקשבה, לכל מי שרוצה להיות חלק.</p></div>
 <div class="panel"><h3>סדנאות</h3><p>מפגש ממוקד סביב נושא אחד, עם תרגילים מהמסורת של מעגל ההקשבה.</p></div>
 <div class="panel"><h3>ליווי אישי</h3><p>שיחה אחד על אחד, בקצב שלך.</p></div></div>
{extra_ph("maagalim","../")}
 <div style="margin-top:30px">{ph("silhouettes","../","ph-band")}</div>
 <p style="margin-top:26px">רוצים להבין מה קורה במעגל? <a href="../nosim/">קראו על הקשבה, הד ודיבור</a>, או <a href="../kalafim/">נסו כמה קלפים</a>.</p></section>
'''
page("maagalim/index.html", "מעגלי הקשבה בקדימה-צורן והשרון | מעגל גברים | לב מדבר",
     "מעגל גברים בקדימה-צורן: מחזור של 6 מפגשים מ-6 בינואר 2027. מעגלי הקשבה ודיבור בשרון ובעמק חפר, בקבוצות קטנות ובדאנה.",
     "", mg, [event_ld(), crumbs_ld([(NOM,"/"),("המעגלים","/maagalim/")])], "0.9", nav="m")

# ---------- NOSIM ----------
hub_links = "".join(f'<li><a href="{n["slug"]}/"><strong>{E(n["titre"])}</strong>{E(n["intro"])}</a></li>' for n in NOSIM)
hub = f'''<section class="wrap narrow"><p class="crumbs"><a href="../">לב מדבר</a> › נושאים</p>
 <h1>נושאים במעגל הקשבה: דיבור והקשבה מהלב</h1>
 <p class="lead">חמישה רעיונות קצרים שמלווים את המעגלים שלנו בשרון ובעמק חפר. קריאה של דקה או שתיים, ואפשר לנסות כבר היום.</p>
 {ph("feu","../","ph-band ph-short",False)}
 <ul class="links" style="margin-top:28px">{hub_links}</ul>
{extra_ph("nosim","../")}
 <p style="margin-top:28px">רוצים לחוות את זה? <a href="../maagalim/">המעגלים הקרובים</a> · <a href="../kalafim/">הקלפים</a></p></section>'''
page("nosim/index.html","נושאי מעגל הקשבה: דיבור והקשבה מהלב | לב מדבר",
     "חמישה נושאים קצרים ממעגל ההקשבה: הקשבה, דיבור ספונטני, הד בלי עצות, טקסי יומיום וטקסי מעבר. מעגלים בשרון ובעמק חפר.",
     "", hub, [crumbs_ld([(NOM,"/"),("נושאים","/nosim/")])], "0.8", nav="n")
for i,n in enumerate(NOSIM):
    others = "".join(f'<li><a href="../{o["slug"]}/"><strong>{E(o["titre"])}</strong></a></li>' for o in NOSIM if o["slug"]!=n["slug"])
    words = len(" ".join(n["corps"]).split())
    body = f'''<article class="wrap narrow article"><p class="crumbs"><a href="../../">לב מדבר</a> › <a href="../">נושאים</a> › {E(n["titre"])}</p>
 <h1>{E(n["h1"])}</h1><p class="lead">{E(n["intro"])}</p>
 {ph(ARTICLE_PHOTOS[n["slug"]],"../../","ph-band ph-short",False)}
 {"".join(f"<p>{E(p)}</p>" for p in n["corps"])}
 <p>{E(n["local"].replace("{ville}",CH["ville"]))}</p>
 <p class="tip">{E(n["tip"])}</p>
 <div class="actions" style="margin-top:30px">{cta("להצטרף למעגל", WA_JOIN)}{cta("לנסות קלף", "../../kalafim/", "ghost")}</div>
 <h2 style="margin-top:56px;font-size:26px">עוד נושאים</h2><ul class="links">{others}</ul></article>'''
    page(f"nosim/{n['slug']}/index.html", n["seo_title"], n["desc"], "", body,
         [crumbs_ld([(NOM,"/"),("נושאים","/nosim/"),(n["titre"],f"/nosim/{n['slug']}/")])], "0.7", nav="n")

# ---------- KALAFIM ----------
data = json.dumps(CARTES, ensure_ascii=False).replace("</","<\\/")
kal = f'''<section class="wrap narrow"><p class="crumbs"><a href="../">לב מדבר</a> › הקלפים</p>
 <h1>קלפי מעגל הקשבה: לנסות בחינם, ולהזמין את החפיסה</h1>
 <p class="lead">יש חפיסת קלפים פיזית לשאלות ולהזמנות במעגל. כאן אפשר לנסות כמה מהקלפים, לבד או עם מישהו, ואם זה מדבר אליכם, להזמין את החפיסה בוואטסאפ.</p></section>
<div class="wrap band" style="padding-top:0;padding-bottom:20px">{ph("etoiles","../","ph-band ph-short",False)}</div>
<section class="wrap" style="padding-top:0;text-align:center">
 <fieldset style="border:0;padding:0;margin:0"><legend class="sr">בחירת סוג הקלפים</legend>
 <div class="modes"><input type="radio" name="mode" id="m1" value="solo" checked><label for="m1">לבד: לב</label><input type="radio" name="mode" id="m2" value="group"><label for="m2">שניים או קבוצה: לב והד</label></div></fieldset>
 <p class="mode-help" id="mode-help"></p>
 <div class="stage">
  <button class="deck" id="deck" type="button" aria-label="לשלוף קלף מהחפיסה"><img src="../img/dos-carte.jpg" alt="" width="260" height="354"><img src="../img/dos-carte.jpg" alt="" width="260" height="354"><img src="../img/dos-carte.jpg" alt="" width="260" height="354"><span class="hint">לגעת בחפיסה כדי לשלוף קלף</span></button>
  <div class="card" id="card"><div class="inner"><div class="back"><img src="../img/dos-carte.jpg" alt="" width="260" height="354"></div>
   <div class="front"><div class="wash"></div><div class="fam" id="card-fam"></div><p class="txt" id="card-txt"></p><p class="sub" id="card-sub"></p></div></div></div>
  <div class="after" id="after"><button class="btn" id="again" type="button">עוד קלף</button>{cta("להזמין את החפיסה", WA_DECK, "ghost")}</div>
  <p class="sr" id="live" role="status" aria-live="polite"></p>
 </div>
 <p class="note" style="margin:36px auto 0">לא כל הקלפים נמצאים כאן. חלק מהם שמורים למעגלים עצמם, ולמפגשים פנים אל פנים.</p>
</section>
{extra_ph("kalafim","../")}
<section class="sec-alt"><div class="wrap narrow">
 <div class="split"><div><h2>על החפיסה</h2>
 <p>החפיסה נועדה ללוות מעגל: פותחים בנר ובשקט, שולפים קלף, מי שמחזיק את חפץ הדיבור מדבר, וכולם מקשיבים. קלפי <strong>לב</strong> מזמינים לדבר מהלב, בגוף ראשון. קלפי <strong>הד</strong> מזמינים להחזיר למי שדיבר מה ששמענו, בלי עצות.</p>
 <p>אפשר לשחק גם לבד: קלף אחד, כמה נשימות, ומחברת. החפיסה הפיזית כוללת קלפים נוספים, כולל קלפי פתיחה, צ׳ק-אין וסיום, והסבר קצר איך משחקים. {('מחיר החפיסה: '+S['jeu']['prix']+'. ההזמנה בהודעה בוואטסאפ, ואחזור אליכם עם דרך המסירה.') if S['jeu']['prix'] else 'את המחיר ודרך המסירה אשלח בהודעה.'}</p>
 <div class="actions">{cta("להזמין את החפיסה בוואטסאפ", WA_DECK)}{cta("על המעגלים", "../maagalim/", "ghost")}</div></div>
 {ph("cercle-detail","../","ph-arch")}</div></div></section>
<script type="application/json" id="cartes-data">{data}</script>
'''
prod = {"@context":"https://schema.org","@type":"Product","name":"קלפי מעגל הקשבה","description":"חפיסת קלפים עם שאלות והזמנות לדבר מהלב ולהקשיב מהלב, ללוות מעגל הקשבה או התבוננות אישית.","image":BASE+"/img/dos-carte.jpg","brand":{"@type":"Brand","name":NOM},"url":BASE+"/kalafim/"}
page("kalafim/index.html","קלפי מעגל הקשבה: לנסות בחינם ולהזמין | לב מדבר",
     "חפיסת קלפים למעגלי הקשבה: נסו כמה קלפי לב והד בחינם, לבד או בקבוצה, והזמינו את החפיסה הפיזית בוואטסאפ.",
     "", kal, [prod, crumbs_ld([(NOM,"/"),("הקלפים","/kalafim/")])], "0.8", og_img="/img/dos-carte.jpg", nav="k")

# ---------- 404 + écriture ----------
page("404.html","העמוד לא נמצא | לב מדבר, מעגלי הקשבה","העמוד שחיפשתם לא נמצא. אפשר לחזור לעמוד הראשי של לב מדבר ולמצוא מעגלי הקשבה בשרון ובעמק חפר.","",
     f'<section class="wrap narrow"><h1>העמוד לא נמצא</h1><p class="lead">אולי הכתובת השתנתה. אפשר לחזור לדף הבית.</p><a class="btn" href="{BASE}/">לדף הבית</a></section>')

today = datetime.date.today().isoformat()
urls = []
for path, out, prio in PAGES:
    f = ROOT/path; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(out, encoding="utf-8")
    if path != "404.html": urls.append((BASE+"/"+path.replace("index.html",""), prio))
(ROOT/"sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+
  "".join(f"  <url><loc>{u}</loc><lastmod>{today}</lastmod><priority>{p}</priority></url>\n" for u,p in urls)+"</urlset>\n", encoding="utf-8")
(ROOT/"robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n", encoding="utf-8")
print(f"✓ {len(PAGES)} pages, sitemap ({len(urls)} URL), robots.txt")
