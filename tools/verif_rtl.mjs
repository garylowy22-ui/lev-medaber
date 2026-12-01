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
  const g404=await pg.request.get(base+'/nosim/'); if(g404.status()!==404)errs.push(`${name}: /nosim/ est encore publié`);

  // 2. hero : photo plein cadre, voile doux (pas de boîte), carte d'événement unique qui mène au cercle de janvier
  await pg.goto(base+'/'); await pg.waitForTimeout(200);
  const h=await pg.evaluate(()=>{const bg=document.querySelector('.hero-bg').getBoundingClientRect(),v=document.querySelector('.hero-veil'),cs=getComputedStyle(v),ev=document.querySelector('.event-card');
    const t=document.querySelector(ev?ev.getAttribute('href'):'#x');return {bgw:bg.width,vw:innerWidth,veil:/rgba\(251, 248, 243, 0\.[6-8]/.test(cs.backgroundColor)&&/\d{2}px \d{2}px/.test(cs.boxShadow),box:cs.borderStyle!=='none'&&parseFloat(cs.borderWidth)>0,
      h1:(v.querySelector('h1')||{}).textContent,ev:ev&&ev.getAttribute('href'),target:!!t,reperes:document.querySelectorAll('.hero .reperes, .hero-card').length,strong:v.querySelectorAll('.lead strong').length}});
  if(h.bgw<h.vw-1)errs.push(`${name}: la photo du hero ne couvre pas la largeur`); if(!h.veil||h.box)errs.push(`${name}: le hero doit avoir un voile doux, pas une boîte`);
  if(h.h1!=='לעצור את המרוץ. פשוט להיות.')errs.push(`${name}: titre du hero (${h.h1})`); if(h.ev!=='#january-mens-circle'||!h.target)errs.push(`${name}: carte d'événement (${h.ev}, cible ${h.target})`);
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
  if(bgM!=='rgb(246, 240, 231)'||bgK!=='rgb(243, 230, 214)')errs.push(`${name}: ambiance de couleur (${bgM} / ${bgK})`);

  // 4. tirage sur l'accueil et sur /kalafim/
  for (const u of ['/','/kalafim/']) {
    await pg.goto(base+u); await pg.evaluate(()=>document.getElementById('deck').scrollIntoView({block:'center'}));
    const fam=async()=>pg.evaluate(()=>document.getElementById('card').className); const seen=new Set(),texts=new Set();
    for (let i=0;i<9;i++){ if(i===0) await pg.click('#deck'); else await pg.click('#again'); await pg.waitForFunction(()=>document.getElementById('card').classList.contains('revealed'),null,{timeout:4000});
      seen.add((await fam()).includes('lev')?'lev':'had'); texts.add(await pg.textContent('#card-txt')); }
    if([...seen].join()!=='lev')errs.push(`${name} ${u} tirage seul: ${[...seen]}`); if(texts.size<7)errs.push(`${name} ${u} tirage seul: ${texts.size} textes`);
    await pg.reload(); await pg.click('label[for=m2]'); const g=new Set();
    for (let i=0;i<14;i++){ if(i===0) await pg.click('#deck'); else await pg.click('#again'); await pg.waitForFunction(()=>document.getElementById('card').classList.contains('revealed'),null,{timeout:4000}); g.add((await fam()).includes('lev')?'lev':'had'); }
    if(g.size!==2)errs.push(`${name} ${u} tirage en duo: ${[...g]}`); if(!(await pg.isVisible('#after a')))errs.push(`${name} ${u}: lien d'achat invisible`);
  }

  // 5. formulaire : erreur si vide, sinon message WhatsApp pré-rempli (rien n'est stocké tant que le Google Form n'est pas branché)
  await pg.goto(base+'/'); await pg.evaluate(()=>{window.__open=null;window.open=u=>{window.__open=u}});
  await pg.evaluate(()=>document.getElementById('inscr').scrollIntoView({block:'center'})); await pg.click('#inscr button[type=submit]');
  if(!(await pg.isVisible('#inscr-err')))errs.push(`${name}: formulaire vide accepté`);
  await pg.fill('#inscr input[name=nom]','בדיקה'); await pg.fill('#inscr input[name=tel]','0500000000'); await pg.click('#inscr label.choix:nth-of-type(2)'); await pg.click('#inscr button[type=submit]');
  const sent=await pg.evaluate(()=>({u:window.__open,m:!document.getElementById('inscr-merci').hidden}));
  if(!sent.u||!sent.u.startsWith('https://wa.me/972548726639?text=')||!decodeURIComponent(sent.u).includes('בדיקה')||!decodeURIComponent(sent.u).includes('רשימת המתנה')||!sent.m)errs.push(`${name}: le formulaire ne prépare pas le message (${sent.u})`);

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
        document.querySelectorAll('main p,main h1,main h2,main h3,main li,main summary').forEach(e=>{const rg=document.createRange();rg.selectNodeContents(e);for(const q of rg.getClientRects()){if(q.width>0&&q.bottom>0&&q.top<innerHeight&&hit(q)){bad.push(e.tagName+':'+(e.textContent||'').trim().slice(0,20));break}}});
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
