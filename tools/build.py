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
<svg class="sentier" aria-hidden="true" focusable="false" viewBox="0 0 100 1000" preserveAspectRatio="none"><path class="sentier-ghost" vector-effect="non-scaling-stroke" d="M50 0 C 92 70, 8 150, 50 230 S 92 390, 50 470 S 8 630, 50 710 S 92 870, 50 1000"/><path class="fil fil-a" pathLength="1" vector-effect="non-scaling-stroke" d="M50 0 C 92 70, 8 150, 50 230 S 92 390, 50 470 S 8 630, 50 710 S 92 870, 50 1000"/><path class="fil fil-b" pathLength="1" vector-effect="non-scaling-stroke" d="M50 0 C 8 70, 92 150, 50 230 S 8 390, 50 470 S 92 630, 50 710 S 8 870, 50 1000"/></svg>
{body}
</main>
<footer class="pied">
{f'<img src="{up}assets/logo.png" width="150" height="156" alt="לוגו לב מדבר: מדורה ולב מעשן בתוך מעגל" loading="lazy" style="width:150px;height:auto;margin-bottom:10px">' if LOGO else ''}
<p>אנו שואפים שהאתר יהיה נגיש לכולם. נתקלתם בקושי? <a href="{WA_JOIN}" rel="noopener">כתבו לנו</a></p>
<p>האתר אינו אוסף מידע אישי; פנייה בוואטסאפ מועברת ישירות אליי. המפגשים אינם טיפול ואינם תחליף לטיפול.</p>
<p>חלק מהצילומים: <bdi>Pexels (Pexels License)</bdi> · חלק מהמעגלים עצמם</p>
<p>© {S['annee']} {NOM}</p>
</footer>
<a class="wa" href="{WA_JOIN}" rel="noopener" aria-label="שליחת הודעה בוואטסאפ" title="וואטסאפ"><svg viewBox="0 0 24 24" width="30" height="30" aria-hidden="true" focusable="false"><path fill="currentColor" d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z"/></svg></a>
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
def _leg(ai=False):
    """aucune légende visible ; seule la mention IA, et seulement si ai_generated est vrai"""
    return '<figcaption class="legende">נוצרה בבינה מלאכותית</figcaption>' if ai else ""
def phx(key, pre="", cls="", lazy=True):
    """photo du cercle déclarée dans data/photos.json (rien si le fichier est absent)"""
    e = PHX.get(key); f = ROOT/f"img/ph-{key}.jpg"
    if not e or not f.exists(): return ""
    w, h = _Im.open(f).size
    return (f'<figure class="ph {cls}"><img class="fit" src="{pre}img/ph-{key}.jpg" width="{w}" height="{h}" alt="{E(e["alt_he"])}"'
            f'{" loading=\"lazy\"" if lazy else ""} style="object-position:{e.get("pos","50% 50%")}">{_leg(e.get("ai_generated"))}</figure>')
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
     ("חייבים לדבר?","אין חובה לדבר. תמיד אפשר לומר ״אני עובר״, בלי להסביר. גם מי שרק מקשיב נמצא במעגל במלואו, ולפעמים ההקשבה היא התרומה הגדולה ביותר."),
     ("מה קורה במעגל הקשבה?","יושבים במעגל. במרכז נר וחפץ דיבור שעובר מיד ליד. מי שמחזיק את החפץ מדבר בגוף ראשון, בקצרה ובאמת, וכל השאר מקשיבים בלי לייעץ, לתקן או לקטוע. יש מקום גם לשתיקה."),
     ("מה זה הקשבה נרטיבית?","הקשבה נרטיבית היא הקשבה לסיפורי חיים אישיים, בלי פרשנות, עצה או ויכוח. מי שמדבר מספר מה חי בתוכו, ואחרים מקשיבים עד הסוף. כשסיפור נשמע באמת הוא מהדהד: מישהו אחר מזהה בו משהו משלו, וכך נוצר חיבור בין אנשים."),
     ("מה זה חפץ דיבור ולמה צריך אותו?","חפץ הדיבור הוא חפץ פשוט שעובר מיד ליד. מי שמחזיק אותו מדבר, וכל השאר מקשיבים. הוא עוזר לא לקטוע, לא להתחרות על המילה, ולתת לכל אחד את הזמן שלו."),
     ("מה אם אני לא יודע מה להגיד?","זה בסדר גמור. אפשר להתחיל במשפט אחד פשוט, למשל איך אני מגיע הערב, אפשר לשתוק, ואפשר לעבור. הדיבור במעגל לא צריך להיות מושלם או מעניין. הוא רק צריך להיות שלי."),
     ("זה טיפול? ומה ההבדל מקבוצת תמיכה?","המפגשים אינם טיפול ואינם תחליף לטיפול. במעגל לא מאבחנים, לא מנתחים ולא נותנים עצות. זה מרחב להקשיב ולהישמע כמו שאנחנו. מי שזקוק לליווי מקצועי מוזמן לפנות לאיש מקצוע."),
     ("מה לגבי סודיות?","זה אחד מעקרונות ההסכם שלנו: מה שנאמר במעגל נשאר במעגל. אפשר לספר על החוויה שלי, ולא על מה שמישהו אחר אמר."),
     ("איפה המעגלים?",f"המעגל הקרוב הוא ב{CH['ville']}. מי שמגיע מנתניה, מרעננה, מחדרה, מעמק חפר או מהיישובים שבסביבה מוזמן להצטרף."),
     ("מה זה מעגל גברים ולמי הוא מתאים?",f"מעגל גברים הוא מרחב בין גברים, בלי תחרות ובלי תפקידים: כנות, שקט ואחווה. הוא מתאים לכל גבר שרוצה להאט, להקשיב ולהישמע, גם בלי ניסיון קודם. המעגל הקרוב ב{CH['ville']} הוא מחזור של {CH['rencontres']} מפגשים, {heure_adresse()}."),
     ("כמה זה עולה?","המעגלים הראשונים בתרומה חופשית (דאנה), כי אנחנו לומדים יחד."),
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
  <p class="lead">מפגשים אינטימיים בקבוצות קטנות, מול מדורה, בחצר או בחדר שקט. מדברים בגוף ראשון מהלב ומקשיבים באמת: בלי ויכוחים, בלי עצות ובלי מסכות.</p>
  <p class="pill">המעגלים הראשונים בתרומה חופשית (דאנה)</p>
  <div class="actions">{cta("אני רוצה להצטרף", WA_JOIN)}{cta("לנסות את הקלפים", "kalafim/", "ghost")}</div>
 </div>
 <figure><img src="img/hero.jpg" width="1200" height="1800" fetchpriority="high" alt="מדורה בלילה זרוע כוכבים, ואנשים יושבים סביבה בשקט על החוף"></figure>
</section>

<section id="manifest" class="wrap narrow rev">
 <p class="eyebrow">לב מדבר</p>
 <h2>מרחב להאט, להקשיב ולדבר אמת</h2>
 <p>יש מקומות שבהם לא צריך להוכיח, לשכנע או למצוא מיד את התשובה הנכונה. מעגל הוא קודם כל צורה פשוטה: אין מי שעומד בראש ואין מי שנשאר מאחור, אין פינות להתחבא בהן. כל אחד מגיע עם מה שהוא נושא איתו באותו יום: התרגשות, עייפות, שאלה פתוחה או פיסת סיפור. כשמפסיקים לתכנן את התגובה הבאה ופשוט מקשיבים, משהו בפנים נרגע ונפתח.</p>
 <p>זה לא שיעור, לא הרצאה ולא קבוצת טיפול. אף אחד לא מתקן אף אחד, ואין צורך להיות מרשימים, מעניינים או מובנים. מספיק להגיע כמו שאתם, לשבת, ולתת לסיפורים לעבור מאחד לשני. לפעמים ההקשבה לסיפור של מישהו אחר היא בדיוק מה שמאפשר לנו לשמוע את הסיפור שלנו.</p>
 <p>ב״לב מדבר״ אנחנו מקיימים מעגלי הקשבה פנים אל פנים, בקבוצות קטנות, ב{E(CH['ville'])} ובאזור השרון. במרכז נר, ומי שמחזיק את חפץ הדיבור הוא מי שמדבר.</p>
</section>

<section id="principes" class="wrap rev">
 <h2>איך זה עובד? פשטות של מעגל</h2>
 <p class="lead">במעגל הקשבה יושבים יחד, בקצב אחר מזה של היומיום. אחד מדבר בתורו מתוך החוויה האישית שלו, והשאר מקשיבים בנוכחות מלאה, בלי לקטוע, לתקן או למהר לפתור. גם לשתיקה יש מקום: היא נותנת למילים לשקוע.</p>
 <p>במרכז נר וחפץ דיבור שעובר מיד ליד. אנחנו מתחילים בהנחת כוונה: לא נושא לוויכוח, אלא איכות של תשומת לב שמזמינים לחדר. אין חובה לדבר, ותמיד אפשר לומר ״אני עובר״. מה שנאמר במעגל נשאר בתוכו.</p>
 <h3 style="margin-top:34px">ארבע כוונות פשוטות מחזיקות את המרחב</h3>
 <div class="grid">
  <div class="panel"><span class="num" aria-hidden="true">1</span><h3>דיבור מהלב</h3><p>לדבר על מה שחי אצלי עכשיו, מתוך אמת אישית ולא מתוך ויכוח. בלי להסביר, בלי להתגונן ובלי לנסות להיות מובן.</p></div>
  <div class="panel"><span class="num" aria-hidden="true">2</span><h3>הקשבה מהלב</h3><p>להקשיב בלי שיפוט, ולשמוע גם מעבר למילים. עד הסוף, בלי להכין תשובה בזמן שהאחר מדבר.</p></div>
  <div class="panel"><span class="num" aria-hidden="true">3</span><h3>התאמה: דיבור רזה</h3><p>לומר את המדויק והחיוני, ולהשאיר מקום לנשימה ולשאר הקולות.</p></div>
  <div class="panel"><span class="num" aria-hidden="true">4</span><h3>ספונטניות</h3><p>לא להכין נאום מראש, אלא לתת למה שנוכח ברגע לעלות. הדיבור נולד מההקשבה למה שנאמר לפניי.</p></div>
 </div>
 <div class="hesder"><h3>ההסכם שלנו</h3><ul><li>מה שנאמר במעגל נשאר במעגל.</li><li>מדברים על עצמנו, בגוף ראשון.</li><li>בלי עצות ובלי שיפוט.</li><li>מקשיבים עד הסוף.</li><li>שתיקה היא חלק מהמעגל.</li><li>אפשר לומר ״אני עובר״, בלי להסביר.</li></ul></div>
 <p style="margin-top:22px">זו הקשבה נרטיבית: סיפורי חיים אישיים שנאמרים בקול ונשמעים בלי פרשנות. כל סיפור הוא גשר, ״אני מקשיב, משמע אתה קיים״. <a href="nosim/">לקרוא עוד על ההקשבה, ההד והדיבור במעגל</a></p>
</section>

<section id="when" class="wrap narrow rev">
 <h2>מתי זה מתאים? ברגעי שינוי, עומס או חיפוש שקט</h2>
 <p>יש תקופות שבהן הראש עמוס, דברים משתנים או שהשגרה שוחקת, ולא תמיד צריך עוד ייעוץ או פתרון מהיר. לפעמים מה שמשחרר באמת הוא לשבת עם עוד אנשים, לשמוע סיפור שפוגש את הסיפור שלנו, ולהרגיש שאנחנו לא לבד בתוך התנועה.</p>
 <p>כמו בטבע, גם אצלנו יש עונות, שתיקות וזמנים של התחדשות. לא צריך סיבה גדולה כדי להגיע: מספיק לרצות לעצור, ולשבת רגע בין אנשים שמקשיבים.</p>
</section>

<div class="wrap band">{ph("cercle-large","", "ph-band")}</div>

<section class="sec-alt"><div class="wrap rev" id="services">
 <h2>מעגלי הקשבה ומעגל גברים</h2>
 <p class="lead">המפגשים הראשונים הם פנים אל פנים, בקבוצות קטנות. אונליין יתאפשר בהמשך.</p>
 <div class="feature">
  <div><p class="eyebrow">המעגל הקרוב</p><h3>מעגל גברים: מרחב בלי הצגות</h3>
   <p>רבים מאיתנו רגילים להחזיק, להסתדר ולפתור לבד, עד שזה נהיה כבד בשקט. מעגל גברים מציע מקום אחר: שיחה פשוטה, כנה ונטולת תחרות, שבה אפשר להניח לרגע את העמדות ולהקשיב לקולות של גברים אחרים באזור השרון ועמק חפר. מחזור של {CH['rencontres']} מפגשים ב{E(CH['ville'])}, כדי שיהיה זמן להכיר ולהתקרב.</p>
   <div class="actions">{cta("להרשמה בוואטסאפ", WA_MEN)}{cta("כל הפרטים", "maagalim/", "ghost")}</div></div>
  {men_meta}
 </div>
 <div class="grid" style="margin-top:22px">
  <div class="panel"><h3>מעגל פתוח</h3><p>ערב של דיבור והקשבה, לכל מי שרוצה להיות חלק. אפשר להגיע בלי הכנה ובלי ניסיון קודם: מספיק רצון לשבת ולהקשיב.</p></div>
  <div class="panel"><h3>סדנאות</h3><p>מפגש ממוקד סביב נושא אחד, עם תרגילים מהמסורת של מעגל ההקשבה: הקשבה, הד, דיבור קצר ואמיתי, ושתיקה.</p></div>
  <div class="panel"><h3>ליווי אישי</h3><p>שיחה אחד על אחד, בקצב שלך. מקום להקשיב לסיפור שלך, ולסמן יחד צומת או מעבר בחיים.</p></div>
 </div>
</div></section>

<section class="wrap rev">
 <div class="split"><div><h2>איפה, ולמי</h2>
 <p class="lead">אנחנו מתחילים ב{E(CH['ville'])}, בלב השרון. מי שמגיע מנתניה, מרעננה, מחדרה, מעמק חפר או מהקיבוצים והמושבים שבסביבה מוזמן להצטרף.</p>
 <p>מעגל הקשבה לא דורש ידע או ניסיון קודם, ואין צורך להאמין בשום דבר מסוים. המעגל הפתוח מתאים לכל מי שרוצה להיות חלק, ומעגל הגברים מיועד לגברים. אם יהיו מעגלים נוספים, נעדכן כאן.</p></div>
 {ph("cercle-detail","","ph-arch")}</div>
</section>

<section class="sec-alt"><div class="wrap rev">
 <div class="grid" style="grid-template-columns:1fr 1fr">
  <div><h2>קלפי לב והד: לפתוח דלת למילה הראשונה</h2><p>לא תמיד יודעים מאיפה להתחיל כשרוצים לדבר על מה שבאמת חשוב. הקלפים משמשים כפתח עדין: דימוי, תחושה או שאלה שמעוררים הדהוד פנימי ומזמינים שיחה עמוקה יותר, במעגל, בזוג או לבד. אפשר לנסות כאן כמה קלפים בחינם, ולהזמין את החפיסה בוואטסאפ.</p><div class="actions">{cta("לנסות קלף", "kalafim/")}{cta("להזמין חפיסה", WA_DECK, "ghost")}</div></div>
  <div style="text-align:center"><img src="img/dos-carte.jpg" width="260" height="354" loading="lazy" alt="גב הקלף: אגודת עשבי תיבול מיובשים וגבישים בצבעי מים" style="border-radius:14px;border:1px solid var(--line);max-width:260px;width:100%;height:auto"></div>
 </div>
</div></section>

<section id="apropos" class="wrap rev"><div class="about">
 <figure><img src="photo-animateur.jpg" width="900" height="1200" loading="lazy" alt="גארי, מנחה המעגלים"></figure>
 <div><h2>עליי: הנחיית מעגלי הקשבה</h2>
 <p>שמי גארי. אני לומד הנחיית מעגלי הקשבה בהכשרת ״הלב השומע״, ומנחה מעגלי תפילה ושירה קדושה סביב האש.</p>
 <p>להנחות מעגל זה לא לדעת במקום אחרים ולא לנהל הצגה. זה לשמור על המסגרת, על הביטחון ועל איכות הנוכחות, כדי שלקול של כל משתתף יהיה מקום. אני נשען על מסורת הקאונסיל וההקשבה הנרטיבית, מתוך חיבור עמוק לטבע, לגוף, לפשטות של המפגש האנושי ולאמונה שלכל סיפור חיים יש כוח לבנות גשר.</p>
 <p>המעגלים הראשונים שלי הם בתרומה חופשית (דאנה), כי אנחנו לומדים יחד. אני לא מומחה שיושב מול שולחן: אני יושב איתכם במעגל.</p></div>
</div></section>

<section id="faq" class="wrap narrow rev"><h2>שאלות נפוצות</h2>{faq_html(fa)}</section>

<div class="wrap band">{ph("ciel-arbres","","ph-band")}</div>
{extra_ph("home")}
<section id="contact" class="wrap cta-band rev"><h2>הצטרפות</h2>
 <p>שלחו לי הודעה עם השם והמעגל שמעניין אתכם, ואחזור אליכם עם התאריך הקרוב ועם כל הפרטים. אפשר גם לשאול הכול לפני שמחליטים. אני לא שולח שום דבר אחר.</p>{cta("אני רוצה להצטרף", WA_JOIN)}</section>
'''
page("index.html", "לב מדבר | מעגלי הקשבה ודיבור בשרון ובעמק חפר",
     "מעגלי הקשבה ודיבור בשרון ובעמק חפר: מפגשים אינטימיים בקבוצות קטנות, מדברים מהלב ומקשיבים באמת. מעגל גברים בקדימה-צורן מ-6 בינואר.",
     "", home, [biz_ld(), faq_ld(fa), event_ld()], "1.0")

# ---------- MAAGALIM ----------
mg = f'''
<section class="wrap narrow"><p class="crumbs"><a href="../">לב מדבר</a> › המעגלים</p>
 <h1>מעגלי הקשבה ב{E(CH['ville'])} ובשרון</h1>
 <p class="lead">קבוצות קטנות, פנים אל פנים. מעגל הקשבה הוא מקום פשוט: כיסאות במעגל, נר במרכז, וחפץ דיבור שעובר מיד ליד. מי שמגיע מנתניה, רעננה, חדרה, עמק חפר או היישובים שבסביבה מוזמן.</p>
 <p>במעגלים שלנו מדברים בגוף ראשון, מתוך חוויה אישית, ומקשיבים בלי לייעץ, לתקן או לקטוע. אין ויכוח ואין ניתוח, ואין צורך להרשים. זו הקשבה נרטיבית: סיפורי חיים קטנים שנאמרים בקול, ואנשים שמקשיבים להם עד הסוף.</p></section>
<div class="wrap band" style="padding-top:0;padding-bottom:36px">{ph("ciel-arbres","../","ph-band",False)}</div>
<section class="wrap narrow" style="padding-top:0"><div class="feature" style="grid-template-columns:1fr">
 <div><p class="eyebrow">המעגל הקרוב · מרחב בלי הצגות</p><h2>מעגל גברים ב{E(CH['ville'])}: מחזור של {CH['rencontres']} מפגשים</h2>
 <p>כגברים, למדנו מגיל צעיר להחזיק, לתפקד, לפתור בעיות ולהמשיך הלאה, לעיתים קרובות במחיר של בדידות שקטה מבפנים. מעגל גברים מציע קרקע אחרת: מרחב פשוט, כן וללא תחרות, שבו אפשר להניח לרגע את המשקל, להקשיב לסיפורי חיים של גברים אחרים, ולגלות שמילה פשוטה שנאמרת בלי מסכות כבר מקלה על חלק מהדרך.</p>
 <p>אנחנו נפגשים באותה קבוצה {CH['rencontres']} פעמים, כדי שיהיה זמן להכיר, להאט, ולאט לאט לדבר ביותר אמת.</p></div>
 {men_meta}
 <div class="actions">{cta("להרשמה בוואטסאפ", WA_MEN)}</div>
 <p style="color:var(--soft);font-size:16px;margin:8px 0 0">מועדי חמשת המפגשים הבאים {CH.get('dates_suite','יימסרו בהרשמה')}. ההרשמה בהודעה אחת, בלי טפסים.</p></div></section>
<div class="wrap band" style="padding-top:0;padding-bottom:36px">{ph("cercle-large","../","ph-band")}</div>
<section class="wrap narrow" style="padding-top:0"><h2>מה קורה במעגל, ומה לא</h2>
 <div class="grid">
  <div class="panel"><h3>מה קורה</h3><ul class="plain"><li>מקשיבים עד הסוף</li><li>מדברים בגוף ראשון ובקצרה</li><li>חפץ הדיבור עובר מיד ליד</li><li>יש מקום לשתיקה</li><li>אפשר לומר ״אני עובר״</li></ul></div>
  <div class="panel"><h3>מה לא קורה</h3><ul class="plain"><li>ויכוח או ניסיון לשכנע</li><li>עצות ותיקונים לא מוזמנים</li><li>ניתוח או אבחון: המפגש אינו טיפול</li><li>חובה לדבר או להסביר</li><li>סיפור שיוצא החוצה: מה שנאמר נשאר</li></ul></div>
 </div>
 <h2 style="margin-top:56px">למי זה מתאים</h2>
 <p>לכל מי שרוצה מקום להאט ולהישמע: למי שמוקף באנשים ובכל זאת מרגיש לבד, למי שעומד בצומת או במעבר, ולמי שפשוט מתגעגע לשיחה אמיתית. לא צריך ניסיון, לא צריך להאמין בשום דבר מסוים, ולא צריך להכין כלום.</p>
 <h2 style="margin-top:56px">סוגי המפגשים</h2><div class="grid">
 <div class="panel"><h3>מעגל פתוח</h3><p>ערב של דיבור והקשבה, לכל מי שרוצה להיות חלק. אפשר להגיע בלי הכנה ובלי ניסיון קודם.</p></div>
 <div class="panel"><h3>סדנאות</h3><p>מפגש ממוקד סביב נושא אחד, עם תרגילים מהמסורת של מעגל ההקשבה: הקשבה, הד, דיבור קצר ואמיתי, ושתיקה.</p></div>
 <div class="panel"><h3>ליווי אישי</h3><p>שיחה אחד על אחד, בקצב שלך, לסמן יחד צומת או מעבר בחיים.</p></div></div>
 <h2 style="margin-top:56px">ההנחיה</h2>
 <p>את המעגלים אני מנחה ושומר על המסגרת: על הזמן, על הביטחון ועל איכות הנוכחות, כדי שיהיה מקום לכל קול. עוד על הנחיית המעגלים ועליי אפשר לקרוא <a href="../#apropos">בעמוד הראשי</a>.</p>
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
 <p class="lead">חמישה נושאים שמלווים את מעגלי ההקשבה שלנו בשרון ובעמק חפר: מה זה להקשיב באמת, איך מדברים בקצרה ובאמת, מה זה הד, ואיך טקסים קטנים מחזירים אותנו לגוף ולרגע.</p>
 <p>כל נושא הוא קריאה של כמה דקות, עם תרגיל קטן ושאלות להתבוננות שאפשר לנסות כבר היום. הם נולדו מתוך המעגלים, מההקשבה הנרטיבית ומהצורה הפשוטה: אחד מדבר, וכולם מקשיבים.</p>
 {ph("feu","../","ph-band ph-short",False)}
 <ul class="links" style="margin-top:28px">{hub_links}</ul>
{extra_ph("nosim","../")}
 <p style="margin-top:28px">רוצים לחוות את זה? <a href="../maagalim/">המעגלים הקרובים</a> · <a href="../kalafim/">הקלפים</a></p></section>'''
page("nosim/index.html","נושאי מעגל הקשבה: דיבור והקשבה מהלב | לב מדבר",
     "חמישה נושאים מעגל ההקשבה: הקשבה נרטיבית, דיבור ספונטני, הד בלי עצות, טקסי יומיום וטקסי מעבר. מעגלים בשרון ובעמק חפר.",
     "", hub, [crumbs_ld([(NOM,"/"),("נושאים","/nosim/")])], "0.8", nav="n")
for i,n in enumerate(NOSIM):
    others = "".join(f'<li><a href="../{o["slug"]}/"><strong>{E(o["titre"])}</strong></a></li>' for o in NOSIM if o["slug"]!=n["slug"])
    corps = "".join(f"<h2>{E(p[3:])}</h2>" if p.startswith("## ") else f"<p>{E(p)}</p>" for p in n["corps"])
    body = f'''<article class="wrap narrow article"><p class="crumbs"><a href="../../">לב מדבר</a> › <a href="../">נושאים</a> › {E(n["titre"])}</p>
 <h1>{E(n["h1"])}</h1><p class="lead">{E(n["intro"])}</p>
 {ph(ARTICLE_PHOTOS[n["slug"]],"../../","ph-band ph-short",False)}
 {corps}
 <p>{E(n["local"].replace("{ville}",CH["ville"]))}</p>
 <p class="tip">{E(n["tip"])}</p>
 <div class="actions" style="margin-top:30px">{cta("להצטרף למעגל", WA_JOIN)}{cta("לנסות קלף", "../../kalafim/", "ghost")}</div>
 <h2 style="margin-top:56px;font-size:26px">עוד נושאים</h2><ul class="links">{others}</ul></article>'''
    page(f"nosim/{n['slug']}/index.html", n["seo_title"], n["desc"], "", body,
         [crumbs_ld([(NOM,"/"),("נושאים","/nosim/"),(n["titre"],f"/nosim/{n['slug']}/")])], "0.7", nav="n")

# ---------- KALAFIM ----------
data = json.dumps(CARTES, ensure_ascii=False).replace("</","<\\/")
prix_txt = ('מחיר החפיסה: '+S['jeu']['prix']+'. ההזמנה בהודעה בוואטסאפ, ואחזור אליכם עם דרך המסירה.') if S['jeu']['prix'] else 'את המחיר ודרך המסירה אשלח בהודעה.'
kal = f'''<section class="wrap narrow"><p class="crumbs"><a href="../">לב מדבר</a> › הקלפים</p>
 <h1>קלפי לב והד: קלפי שיח למעגל הקשבה</h1>
 <p class="lead">קלפי לב והד הם חפיסת קלפי שיח למעגלי הקשבה: שאלות והזמנות קצרות לדבר מהלב ולהקשיב מהלב. יש חפיסה פיזית, ואפשר לנסות כאן כמה קלפים בחינם, לבד או עם מישהו.</p></section>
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
 <div class="split"><div><h2>לפתוח דלת למילה הראשונה</h2>
 <p>לא תמיד יודעים מאיפה להתחיל כשרוצים לדבר על מה שבאמת חשוב. הקלפים משמשים כפתח עדין: דימוי, תחושה או שאלה שמעוררים הדהוד פנימי ומזמינים שיחה עמוקה יותר.</p>
 <p>לפעמים המילים חסרות דווקא על סף המפגש. קלף או משפט קצר פועלים כמו מפתח עדין: הם לא כופים משמעות אחת, אלא מהדהדים זיכרון, תחושה או תנועה פנימית. בין אם שולפים קלף באקראי ובין אם בוחרים מתוך הקשבה, הקלפים עוזרים לפתוח דלת לסיפור האישי בקצב שלך: לבד עם מחברת, בזוג או בתוך מעגל.</p>
 <p>קלפי <strong>לב</strong> מזמינים לדבר מהלב, בגוף ראשון. קלפי <strong>הד</strong> מזמינים להחזיר למי שדיבר מה ששמענו, בלי עצות. החפיסה הפיזית כוללת קלפים נוספים, כולל קלפי פתיחה, צ׳ק-אין וסיום, והסבר קצר איך משחקים. {prix_txt}</p></div>
 {ph("cercle-detail","../","ph-arch")}</div>
 <h2 style="margin-top:56px">איך משחקים</h2>
 <div class="grid">
  <div class="panel"><h3>לבד</h3><p>שולפים קלף לב, נושמים כמה נשימות, וכותבים במחברת מה עולה. כאן באתר אפשר לבחור ״לבד: לב״ ולקבל קלפי לב בלבד.</p></div>
  <div class="panel"><h3>בזוג</h3><p>אחד שולף קלף לב ומדבר, והשני מקשיב ואז מחזיר הד מקלף הד. אחר כך מתחלפים.</p></div>
  <div class="panel"><h3>במעגל</h3><p>נר במרכז, וחפץ הדיבור ביד מי שמדבר. שולפים קלף, כולם מקשיבים, ומי שרוצה מחזיר הד.</p></div>
 </div>
 <div class="actions" style="margin-top:30px">{cta("להזמין את החפיסה בוואטסאפ", WA_DECK)}{cta("על המעגלים", "../maagalim/", "ghost")}</div></div></section>
<script type="application/json" id="cartes-data">{data}</script>
'''
prod = {"@context":"https://schema.org","@type":"Product","name":"קלפי לב והד: קלפי שיח למעגל הקשבה","description":"חפיסת קלפי שיח עם שאלות והזמנות לדבר מהלב ולהקשיב מהלב, ללוות מעגל הקשבה, זוג או התבוננות אישית.","image":BASE+"/img/dos-carte.jpg","brand":{"@type":"Brand","name":NOM},"url":BASE+"/kalafim/"}
page("kalafim/index.html","קלפי לב והד: קלפי שיח למעגל הקשבה | לב מדבר",
     "קלפי שיח למעגלי הקשבה: נסו כמה קלפי לב והד בחינם, לבד או בקבוצה, והזמינו את החפיסה הפיזית בוואטסאפ.",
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
