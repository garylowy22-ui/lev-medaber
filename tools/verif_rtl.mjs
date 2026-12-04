// Contrôle navigateur (Playwright), 0 token : RTL, débordement, images, hero, kavanot, ambiance, tirage, formulaire,
// menu burger, WhatsApp sans chevauchement, zones tactiles 44 px, défilement sans lenteur, mouvement réduit.
// Usage : node tools/verif_rtl.mjs [dossier_captures]
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
const require = createRequire(import.meta.url); const { chromium } = require('playwright');
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'); const SHOTS = process.argv[2];
const MIME = {'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.jpg':'image/jpeg','.png':'image/png','.xml':'application/xml','.txt':'text/plain'};
const srv = http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);if(p.endsWith('/'))p+='index.html';const f=path.join(ROOT,p);
  if(!f.startsWith(ROOT)||!fs.existsSync(f)){r.writeHead(404);return r.end('nf')}r.writeHead(200,{'content-type':MIME[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)});
await new Promise(r=>srv.listen(0,r)); const base=`http://localhost:${srv.address().port}`;
const pages = ['/','/maagalim/','/kalafim/'];
const NOSMOOTH=()=>{document.addEventListener('DOMContentLoaded',()=>{const s=document.createElement('style');s.textContent='html{scroll-behavior:auto!important}';document.head.appendChild(s)})};
const frames=pg=>pg.evaluate(()=>new Promise(r=>{let n=0;(function f(){if(++n>24)r();else requestAnimationFrame(f)})()}));
const errs = []; const b = await chromium.launch();

for (const [name,vp] of [['mobile',{width:390,height:844}],['desktop',{width:1280,height:900}]]) {
  const ctx = await b.newContext({viewport:vp,hasTouch:name==='mobile',isMobile:name==='mobile'}); await ctx.addInitScript(NOSMOOTH); const pg = await ctx.newPage();
  pg.on('console',m=>{if(m.type()==='error')errs.push(`${name} console: ${m.text()}`)}); pg.on('pageerror',e=>errs.push(`${name} js: ${e.message}`));
  // 1. toutes les pages : RTL, débordement, images, plus de fil ni de pelote, aucune légende
  for (const u of pages) {
    await pg.goto(base+u,{waitUntil:'load'});
    await pg.evaluate(()=>document.querySelectorAll('img[loading=lazy]').forEach(i=>i.loading='eager'));
    await pg.waitForFunction(()=>[...document.images].every(i=>i.complete),null,{timeout:10000}).catch(()=>{});
    const r = await pg.evaluate(()=>({dir:getComputedStyle(document.body).direction,over:document.documentElement.scrollWidth-innerWidth,
      broken:[...document.images].filter(i=>i.naturalWidth===0).map(i=>i.src.split('/').pop()),
      fil:!!document.querySelector('.fil-layer,.pelote,.sentier,.jalon'),nosim:!!document.querySelector('a[href*="nosim"]'),
      cap:document.querySelectorAll('figcaption').length,ill:document.body.innerText.includes('להמחשה'),titles:document.querySelectorAll('title').length}));
    if(r.dir!=='rtl')errs.push(`${name} ${u}: direction ${r.dir}`); if(r.over>1)errs.push(`${name} ${u}: débordement horizontal ${r.over}px`);
    if(r.broken.length)errs.push(`${name} ${u}: images cassées ${r.broken}`); if(r.fil)errs.push(`${name} ${u}: restes du fil/pelote`);
    if(r.nosim)errs.push(`${name} ${u}: lien vers les pages gelées נושאים`); if(r.cap||r.ill)errs.push(`${name} ${u}: légende visible`); if(r.titles!==1)errs.push(`${name} ${u}: ${r.titles} balises title`);
    if(SHOTS){fs.mkdirSync(SHOTS,{recursive:true});await pg.screenshot({path:path.join(SHOTS,`${name}${u.replace(/\//g,'_')||'_home'}.png`),fullPage:true})}
  }
  // harmonisation : mêmes polices, graisses, tailles et couleurs sur toutes les pages, gras présent partout
  const sty=[];
  for (const u of pages){ await pg.goto(base+u); sty.push(await pg.evaluate(()=>{const g=(sel,props)=>{const e=document.querySelector(sel);if(!e)return null;const c=getComputedStyle(e);return props.map(p=>c[p]).join('|')};
    return {u:location.pathname,h2:g('main h2',['fontFamily','fontWeight','color']),titre:g('main h1, main .page-h1',['fontFamily','fontWeight','color']),
      lead:g('main section:not(.hero) .lead',['fontSize','color','lineHeight']),p:g('main section p:not(.lead):not(.crumbs):not(.eyebrow):not(.mini):not(.note):not(.jeu-prix):not(.dana)',['fontSize','color','fontFamily']),
      strong:document.querySelectorAll('main strong').length,bg:getComputedStyle(document.body).backgroundColor}})); }
  for (const k of ['h2','lead','p','bg']){ const vals=new Set(sty.map(x=>x[k])); if(vals.size>1)errs.push(`${name}: style « ${k} » différent selon les pages ${JSON.stringify(sty.map(x=>[x.u,x[k]]))}`); }
  for (const x of sty){ if(x.strong<2)errs.push(`${name} ${x.u}: pas de gras sur les mots-ancres`); }
  const g404=await pg.request.get(base+'/nosim/'); if(g404.status()!==404)errs.push(`${name}: /nosim/ est encore publié`);

  // 2. hero : photo plein cadre, voile doux (pas de boîte), carte d'événement unique qui mène au cercle de janvier
  await pg.goto(base+'/'); await pg.waitForTimeout(200);
  const h=await pg.evaluate(()=>{const bg=document.querySelector('.hero-bg').getBoundingClientRect(),v=document.querySelector('.hero-veil'),cs=getComputedStyle(v),ev=document.querySelector('.event-card');
    const t=document.querySelector(ev?ev.getAttribute('href'):'#x');return {bgw:bg.width,vw:innerWidth,veil:/rgba\(2[45]\d, 2[34]\d, 2[23]\d, 0\.[6-9]/.test(cs.backgroundColor)&&/\d{2}px \d{2}px/.test(cs.boxShadow),box:cs.borderStyle!=='none'&&parseFloat(cs.borderWidth)>0,
      h1:(v.querySelector('h1')||{}).textContent,ev:ev&&ev.getAttribute('href'),target:!!t,reperes:document.querySelectorAll('.hero .reperes, .hero-card').length,strong:v.querySelectorAll('.lead strong').length}});
  if(h.bgw<h.vw-1)errs.push(`${name}: la photo du hero ne couvre pas la largeur`); if(!h.veil||h.box)errs.push(`${name}: le hero doit avoir un voile doux, pas une boîte`);
  if((h.h1||'').replace(/\s+/g,' ').trim()!=='לעצור את המרוץ. פשוט להיות.')errs.push(`${name}: titre du hero (${h.h1})`); if(h.ev!=='#january-mens-circle'||!h.target)errs.push(`${name}: carte d'événement (${h.ev}, cible ${h.target})`);
  if(h.reperes)errs.push(`${name}: anciens encadrés encore dans le hero`); if(h.strong<2)errs.push(`${name}: gras du sous-titre absent`);
  const waBad=await pg.evaluate(()=>[...document.querySelectorAll('a[href^="https://wa.me"]')].filter(a=>a.target!=='_blank'||!/noopener/.test(a.rel)||!/noreferrer/.test(a.rel)).length);
  if(waBad)errs.push(`${name}: ${waBad} lien(s) WhatsApp sans nouvel onglet`);

  // 3. les trois temps se posent ; les kavanot s'ouvrent (survol / toucher) et se referment en sortant ; ambiance de couleur
  await pg.evaluate(()=>document.querySelector('#why-circle .temps').scrollIntoView({block:'center'})); await pg.waitForTimeout(1300);
  if(await pg.evaluate(()=>document.querySelectorAll('.temps-i.on').length)!==3)errs.push(`${name}: les trois temps ne s'affichent pas`);
  const k0=await pg.evaluate(()=>document.querySelectorAll('.kav.open').length); if(k0!==0)errs.push(`${name}: kavanot ouvertes au chargement (${k0})`);
  await pg.evaluate(()=>document.querySelector('#kavanot').scrollIntoView({block:'start'})); await pg.waitForTimeout(300);
  const kopen=async i=>pg.evaluate(i=>({o:document.querySelectorAll('.kav')[i].classList.contains('open'),h:document.querySelectorAll('.kav-body')[i].getBoundingClientRect().height,a:document.querySelectorAll('.kav-btn')[i].getAttribute('aria-expanded')}),i);
  if(name==='desktop'){ await pg.hover('.kav:nth-child(2) .kav-btn'); await pg.waitForTimeout(700); let s=await kopen(1); if(!s.o||s.h<20||s.a!=='true')errs.push(`desktop: survol n'ouvre pas la kavana (${JSON.stringify(s)})`);
    await pg.mouse.move(5,5); await pg.waitForTimeout(700); s=await kopen(1); if(s.o)errs.push('desktop: la kavana ne se referme pas en quittant'); }
  else { await pg.tap('.kav:nth-child(2) .kav-btn'); await pg.waitForTimeout(700); let s=await kopen(1); if(!s.o||s.h<20)errs.push(`mobile: toucher n'ouvre pas la kavana (${JSON.stringify(s)})`);
    await pg.tap('.kav:nth-child(2) .kav-btn'); await pg.waitForTimeout(700); s=await kopen(1); if(s.o)errs.push('mobile: second toucher ne referme pas'); }
  await pg.focus('.kav:nth-child(3) .kav-btn'); await pg.keyboard.press('Tab'); await pg.keyboard.press('Shift+Tab'); await pg.waitForTimeout(500);
  if(!(await kopen(2)).o)errs.push(`${name}: le clavier n'ouvre pas la kavana`);
  await pg.evaluate(()=>scrollTo(0,0)); await pg.waitForTimeout(700); if(await pg.evaluate(()=>document.querySelectorAll('.kav.open').length))errs.push(`${name}: kavanot restées ouvertes hors écran`);
  await pg.evaluate(()=>document.querySelector('#meeting').scrollIntoView({block:'center'})); await pg.waitForTimeout(1500);
  const bgM=await pg.evaluate(()=>getComputedStyle(document.body).backgroundColor);
  await pg.evaluate(()=>document.querySelector('#kavanot').scrollIntoView({block:'center'})); await pg.waitForTimeout(1500);
  const bgK=await pg.evaluate(()=>getComputedStyle(document.body).backgroundColor);
  if(bgM!=='rgb(246, 241, 230)'||bgK!=='rgb(246, 241, 230)')errs.push(`${name}: le fond doit rester parchemin #F6F1E6 (${bgM} / ${bgK})`);
  const moi=await pg.evaluate(()=>{const s=document.getElementById('moi');return {s:!!s,img:!!(s&&s.querySelector('img[src*="photo-animateur"]')),p:s?s.querySelectorAll('p').length:0,nav:!!document.querySelector('a[href$="#moi"]'),
    rappel:!!document.querySelector('#cartes a.rappel[href="kalafim/#cartes"]'),sansPrix:!document.querySelector('#cartes .jeu-prix, #cartes a[href*="wa.me"]')&&!/89/.test((document.getElementById('cartes')||{innerText:''}).innerText),pas_de_tirage:!document.getElementById('deck')}});
  if(!moi.s||!moi.img||moi.p<3||!moi.nav)errs.push(`${name}: section « מי מנחה » incomplète (${JSON.stringify(moi)})`); if(!moi.rappel||!moi.sansPrix||!moi.pas_de_tirage)errs.push(`${name}: sur l'accueil les cartes = simple rappel vers /kalafim/, sans tirage, sans prix ni commande (${JSON.stringify(moi)})`);
  /* étincelles + anneau des 4 intentions (sens des aiguilles : haut, droite, bas, gauche) */
  const fx=await pg.evaluate(()=>{const f=document.querySelectorAll('.hero-fx i').length;const n=[...document.querySelectorAll('.anneau .noeud')].map(e=>{const r=e.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]});return {f,n:n.length,vis:getComputedStyle(document.querySelector('.anneau')).display}});
  if(fx.f<10)errs.push(`${name}: étincelles du feu absentes`);
  if(name==='desktop'){ if(fx.vis==='none'||fx.n!==4)errs.push(`${name}: anneau des 4 intentions absent`); else { const pts=await pg.evaluate(()=>[...document.querySelectorAll('.anneau .noeud')].map(e=>{const r=e.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]})); const [a,b2,c2,d2]=pts; const ok=a[1]<b2[1]&&b2[0]>a[0]&&c2[1]>b2[1]&&d2[0]<c2[0]; if(!ok)errs.push(`${name}: l'anneau doit tourner dans le sens des aiguilles (haut, droite, bas, gauche) ${JSON.stringify(pts)}`);} }
  const pq=await pg.evaluate(()=>({cit:!!document.querySelector('#moi .citation-moi'),oui:document.querySelectorAll('#pour-qui .pq-oui li').length,non:document.querySelectorAll('#pour-qui .pq-non li').length,voix:document.querySelectorAll('#voix .mot').length,faux:/ESSAI|lorem|test/i.test(document.body.innerText)}));
  if(!pq.cit||pq.oui<3||pq.non<3)errs.push(`${name}: citation dans « מי מנחה » ou section « pour qui / pas pour qui » incomplète (${JSON.stringify(pq)})`);
  if(pq.faux)errs.push(`${name}: texte d'essai visible`);   /* la section des témoignages n'existe que s'il y a de vrais retours avec accord (data/temoignages.json) */

  // 4. tirage : seul = cartes לב ; en duo = d'abord une carte לב, puis (second temps) une carte הד, côte à côte
  for (const u of ['/kalafim/']) {
    await pg.goto(base+u); await pg.evaluate(()=>document.getElementById('deck').scrollIntoView({block:'center'}));
    const st=async()=>pg.evaluate(()=>({c1:document.getElementById('card').className,c2:document.getElementById('card2').className,t:document.querySelector('#card .txt').textContent,echo:!document.getElementById('echo').hidden,again:!document.getElementById('again').hidden}));
    const texts=new Set(); let s;
    for (let i=0;i<9;i++){ if(i===0) await pg.click('#deck'); else await pg.click('#again'); await pg.waitForFunction(()=>document.getElementById('card').classList.contains('revealed'),null,{timeout:4000});
      s=await st(); texts.add(s.t); if(!s.c1.includes('lev')||s.c2.includes('shown')||s.echo)errs.push(`${name} ${u} tirage seul : état ${JSON.stringify(s)}`); }
    if(texts.size<7)errs.push(`${name} ${u} tirage seul: ${texts.size} textes`);
    await pg.reload(); await pg.click('label[for=m2]');
    for (let r=0;r<3;r++){
      if(r===0) await pg.click('#deck'); else await pg.click('#again');
      await pg.waitForFunction(()=>document.getElementById('card').classList.contains('revealed'),null,{timeout:4000}); s=await st();
      if(!s.c1.includes('lev')||s.c2.includes('shown')||!s.echo||s.again)errs.push(`${name} ${u} duo, 1er temps : ${JSON.stringify(s)}`);
      await pg.click('#echo'); await pg.waitForFunction(()=>document.getElementById('card2').classList.contains('revealed'),null,{timeout:4000}); s=await st();
      if(!s.c2.includes('had')||!s.c1.includes('revealed')||s.echo||!s.again)errs.push(`${name} ${u} duo, 2e temps : ${JSON.stringify(s)}`); }
    if(!(await pg.isVisible('#after a')))errs.push(`${name} ${u}: lien d'achat invisible`);
    const lab=await pg.evaluate(()=>document.querySelector('label[for=m2]').textContent); if(lab!=='בזוג או יותר: לב, ואז הדהוד')errs.push(`${name}: libellé du mode duo (${lab})`);
  }

  // 5. formulaire : erreur si vide ; sinon message WhatsApp clair selon le choix (cercle + détails / inscription, ou question)
  const envoi=async(cercle,demande,msg)=>{ await pg.goto(base+'/'); await pg.evaluate(()=>{window.__open=null;window.open=u=>{window.__open=u}});
    await pg.fill('#inscr input[name=nom]','דן'); await pg.fill('#inscr input[name=tel]','050-0000000');
    await pg.check(`#inscr input[name=cercle][value=${cercle}]`,{force:true}); if(demande) await pg.check(`#inscr input[name=demande][value=${demande}]`,{force:true});
    if(msg) await pg.fill('#inscr textarea[name=message]',msg); await pg.click('#inscr button[type=submit]');
    return pg.evaluate(()=>({u:window.__open?decodeURIComponent(window.__open.split('text=')[1]):null,wa:window.__open&&window.__open.startsWith('https://wa.me/972548726639?text='),dem:!document.getElementById('demande').hidden,m:!document.getElementById('inscr-merci').hidden})); };
  await pg.goto(base+'/'); await pg.evaluate(()=>document.getElementById('inscr').scrollIntoView({block:'center'})); await pg.click('#inscr button[type=submit]');
  if(!(await pg.isVisible('#inscr-err')))errs.push(`${name}: formulaire vide accepté`);
  const cas=[['hommes','details','','אשמח לקבל פרטים על מעגל הגברים (החל מ-6 בינואר 2027)'],['hommes','inscription','','אני רוצה להירשם למעגל הגברים (החל מ-6 בינואר 2027)'],
    ['mixte','details','','אשמח לקבל פרטים על המעגל המעורב'],['mixte','inscription','מתאים לי ערב','אני רוצה להירשם לרשימת ההמתנה של המעגל המעורב'],['question',null,'מה מביאים?','יש לי שאלה: מה מביאים?']];
  for (const [c,d,m,att] of cas){ const r=await envoi(c,d,m);
    if(!r.wa||!r.u||!r.u.startsWith('שלום, אני דן (')||!r.u.includes('050-0000000')||!r.u.includes(att)||(m&&!r.u.includes(m))||!r.m)errs.push(`${name}: message ${c}/${d} incorrect (${r.u})`);
    if(c==='question'&&r.dem)errs.push(`${name}: choix détails/inscription visible pour une simple question`); }

  // 6. mobile : en-tête sur une ligne, menu burger complet, zones tactiles
  if(name==='mobile'){
    await pg.goto(base+'/'); await pg.waitForTimeout(200);
    const hh=await pg.evaluate(()=>document.querySelector('header.top').getBoundingClientRect().height); if(hh>76)errs.push(`mobile: en-tête sur plusieurs lignes (${hh}px)`);
    await pg.click('#burger'); await pg.waitForTimeout(500);
    let st=await pg.evaluate(()=>({exp:document.getElementById('burger').getAttribute('aria-expanded'),vis:getComputedStyle(document.getElementById('drawer')).visibility,n:document.querySelectorAll('#drawer a').length}));
    if(st.exp!=='true'||st.vis!=='visible'||st.n<6)errs.push(`burger: ne s'ouvre pas bien (${JSON.stringify(st)})`);
    await pg.keyboard.press('Escape'); await pg.waitForTimeout(500);
    st=await pg.evaluate(()=>({exp:document.getElementById('burger').getAttribute('aria-expanded'),vis:getComputedStyle(document.getElementById('drawer')).visibility,focus:document.activeElement.id}));
    if(st.exp!=='false'||st.vis==='visible'||st.focus!=='burger')errs.push(`burger: Échap (${JSON.stringify(st)})`);
    await pg.click('#burger'); await pg.waitForTimeout(400); await pg.mouse.click(372,600); await pg.waitForTimeout(500);
    if(await pg.evaluate(()=>document.getElementById('burger').getAttribute('aria-expanded'))!=='false')errs.push('burger: le fond ne ferme pas');
    const small=await pg.evaluate(()=>[...document.querySelectorAll('header button, header .btn, .wa, main .btn, main button, .modes label, .choix, .faq summary')].filter(e=>e.offsetParent!==null||e.classList.contains('wa')).map(e=>{const r=e.getBoundingClientRect();return {t:(e.getAttribute('aria-label')||e.textContent||'').trim().slice(0,20),w:Math.round(r.width),h:Math.round(r.height)}}).filter(o=>o.w&&(o.w<44||o.h<44)));
    if(small.length)errs.push('zones tactiles < 44px : '+JSON.stringify(small));
  }

  // 7. WhatsApp : jamais par-dessus un texte ou un bouton, une fois la page posée
  for (const u of pages) { await pg.goto(base+u); await pg.addStyleTag({content:'*{transition:none!important}'});
    const H=await pg.evaluate(()=>document.body.scrollHeight);
    for (let y=0;y<H;y+=380){ await pg.evaluate(y=>scrollTo(0,y),y); await pg.waitForTimeout(300); await frames(pg);
      const o=await pg.evaluate(()=>{const w=document.querySelector('.wa');if(getComputedStyle(w).opacity<.5)return null;const r=w.getBoundingClientRect();
        const hit=q=>!(q.right<r.left||q.left>r.right||q.bottom<r.top||q.top>r.bottom);const bad=[];
        document.querySelectorAll('main a.btn, main button.btn').forEach(e=>{const q=e.getBoundingClientRect();if(q.width&&q.bottom>0&&q.top<innerHeight&&hit(q))bad.push('BTN:'+e.textContent.trim().slice(0,20))});
        document.querySelectorAll('main p,main h1,main h2,main h3,main li:not(.kav),main summary').forEach(e=>{if(e.closest('.kav:not(.open) .kav-body'))return;const rg=document.createRange();rg.selectNodeContents(e);for(const q of rg.getClientRects()){if(q.width>0&&q.bottom>0&&q.top<innerHeight&&hit(q)){bad.push(e.tagName+':'+(e.textContent||'').trim().slice(0,20));break}}});
        return bad});
      if(o&&o.length){errs.push(`${name} WhatsApp chevauche ${u} @${y}: ${o.slice(0,2)}`);break} } }

  // 8. défilement : aucune tâche longue (> 80 ms) sur toute la page d'accueil
  await pg.goto(base+'/'); await pg.waitForTimeout(400);
  const lt=await pg.evaluate(async()=>{let n=0,worst=0;const po=new PerformanceObserver(l=>{for(const e of l.getEntries()){worst=Math.max(worst,e.duration);if(e.duration>80)n++}});po.observe({type:'longtask'});
    const H=document.documentElement.scrollHeight;for(let y=0;y<H;y+=160){scrollTo(0,y);await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))}po.disconnect();return {n,worst:Math.round(worst)}});
  if(lt.n>0)errs.push(`${name}: défilement lent (${lt.n} tâches > 80 ms, pire ${lt.worst} ms)`);

  // 9. mouvement réduit : les trois temps sont visibles d'emblée
  const ctx2=await b.newContext({viewport:vp,reducedMotion:'reduce'}); const p2=await ctx2.newPage(); await p2.goto(base+'/');
  const rm=await p2.evaluate(()=>document.querySelectorAll('.temps-i.on').length); if(rm!==3)errs.push(`${name}: mouvement réduit, temps masqués (${rm})`); await ctx2.close();
  await ctx.close();
}
await b.close(); srv.close();
if(errs.length){console.log(errs.map(e=>'✗ '+e).join('\n'));process.exit(1)} console.log(`✓ RTL / hero / temps / kavanot / ambiance / liens WhatsApp / tirage / formulaire / menu / WhatsApp / lenteur OK (${pages.length} pages × 2 tailles)`);
