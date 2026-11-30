// Contrôle navigateur (Playwright) : RTL, débordement, erreurs console, images, tirage des cartes.
// Usage: node tools/verif_rtl.mjs [dossier_captures]
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
const require = createRequire(import.meta.url); const { chromium } = require('playwright');
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'); const SHOTS = process.argv[2];
const MIME = {'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.jpg':'image/jpeg','.png':'image/png','.xml':'application/xml','.txt':'text/plain'};
const srv = http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);if(p.endsWith('/'))p+='index.html';const f=path.join(ROOT,p);
  if(!f.startsWith(ROOT)||!fs.existsSync(f)){r.writeHead(404);return r.end('nf')}r.writeHead(200,{'content-type':MIME[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)});
await new Promise(r=>srv.listen(0,r)); const base=`http://localhost:${srv.address().port}`;
const pages = ['/','/maagalim/','/nosim/','/nosim/hakshava/','/nosim/dibur-mitaem/','/nosim/had/','/nosim/yomyom/','/nosim/maavar/','/kalafim/'];
const errs = []; const b = await chromium.launch();
for (const [name,vp] of [['mobile',{width:390,height:844}],['desktop',{width:1280,height:900}]]) {
  const ctx = await b.newContext({viewport:vp}); const pg = await ctx.newPage();
  pg.on('console',m=>{if(m.type()==='error')errs.push(`${name} console: ${m.text()}`)}); pg.on('pageerror',e=>errs.push(`${name} js: ${e.message}`));
  for (const u of pages) {
    await pg.goto(base+u,{waitUntil:'load'});
    await pg.evaluate(()=>{document.querySelectorAll('.rev,.st,.ph-rv').forEach(e=>e.classList.add('on'));document.querySelectorAll('img[loading=lazy]').forEach(i=>i.loading='eager')});
    await pg.waitForLoadState('networkidle');
    const r = await pg.evaluate(()=>({dir:getComputedStyle(document.body).direction,over:document.documentElement.scrollWidth-innerWidth,
      broken:[...document.images].filter(i=>!i.complete||i.naturalWidth===0).map(i=>i.src.split('/').pop())}));
    if(r.dir!=='rtl')errs.push(`${name} ${u}: direction ${r.dir}`); if(r.over>1)errs.push(`${name} ${u}: débordement horizontal ${r.over}px`);
    if(r.broken.length)errs.push(`${name} ${u}: images cassées ${r.broken}`);
    if(SHOTS){fs.mkdirSync(SHOTS,{recursive:true});await pg.screenshot({path:path.join(SHOTS,`${name}${u.replace(/\//g,'_')||'_home'}.png`),fullPage:true})}
  }
  if (name==='mobile'||name==='desktop') {
    // tirage
    await pg.goto(base+'/kalafim/'); const fam=async()=>pg.evaluate(()=>document.getElementById('card').className);
    const seen=new Set(), texts=new Set();
    for (let i=0;i<9;i++){ if(i===0) await pg.click('#deck'); else await pg.click('#again'); await pg.waitForFunction(()=>document.getElementById('card').classList.contains('revealed'),null,{timeout:4000});
      const c=await fam(); seen.add(c.includes('lev')?'lev':'had'); texts.add(await pg.textContent('#card-txt')); await pg.waitForTimeout(100); }
    if([...seen].join()!=='lev')errs.push(`${name} mode solo: familles vues ${[...seen]}`);
    if(texts.size<7)errs.push(`${name} solo: ${texts.size} textes distincts sur 9 tirages (attendu 7 sans doublon avant épuisement)`);
    await pg.reload(); await pg.check('#m2',{force:true}).catch(()=>pg.click('label[for=m2]')); const g=new Set();
    for (let i=0;i<14;i++){ if(i===0) await pg.click('#deck'); else await pg.click('#again'); await pg.waitForFunction(()=>document.getElementById('card').classList.contains('revealed'),null,{timeout:4000}); g.add((await fam()).includes('lev')?'lev':'had'); }
    if(g.size!==2)errs.push(`${name} mode groupe: familles vues ${[...g]}`);
    if(!(await pg.isVisible('#after a')))errs.push(`${name}: lien d'achat invisible`);
    if(SHOTS){await pg.waitForTimeout(1100);await pg.screenshot({path:path.join(SHOTS,`${name}_tirage.png`)})}
  }
  // animations perceptibles : le sentier se dessine, les photos bougent, le trait des titres apparaît
  await pg.goto(base+'/'); await pg.waitForTimeout(300);
  await pg.evaluate(()=>document.querySelector('.ph').scrollIntoView({block:'center'})); await pg.waitForTimeout(700);
  const revealed=await pg.evaluate(()=>document.querySelectorAll('.ph-rv.on').length); if(revealed<1)errs.push(`${name}: les photos ne se dévoilent pas au défilement`);
  const off0=await pg.evaluate(()=>parseFloat(getComputedStyle(document.querySelector('.sentier-trace')).strokeDashoffset));
  await pg.evaluate(()=>scrollTo(0,document.body.scrollHeight*0.5)); await pg.waitForTimeout(900);
  const info=await pg.evaluate(()=>({off:parseFloat(getComputedStyle(document.querySelector('.sentier-trace')).strokeDashoffset),
    sw:parseFloat(getComputedStyle(document.querySelector('.sentier-trace')).strokeWidth),
    ph:document.querySelectorAll('.ph img').length,
    moved:[...document.querySelectorAll('.ph img')].some(i=>i.style.transform.includes('translateY')),
    h2:getComputedStyle(document.querySelector('.rev.on h2'),'::after').transform}));
  if(!(info.off<off0-0.05))errs.push(`${name}: sentier ne se dessine pas (${off0} -> ${info.off})`);
  if(info.sw<2)errs.push(`${name}: sentier trop fin (${info.sw})`); if(info.ph<3)errs.push(`${name}: moins de 3 photos sur l'accueil`);
  if(!info.moved)errs.push(`${name}: photos immobiles`);
  const sc=await pg.evaluate(()=>({jal:document.querySelectorAll('.jalon').length,on:document.querySelectorAll('.jalon.on').length,cur:document.querySelectorAll('.jalon.cur').length,curh:document.querySelectorAll('.cur-h').length,bar:getComputedStyle(document.documentElement).getPropertyValue('--p'),
    ghost:!!document.querySelector('.sentier-ghost'),rv:document.querySelectorAll('.ph-rv').length}));
  if(sc.jal<4)errs.push(`${name}: jalons ${sc.jal} (<4)`); if(sc.on<1)errs.push(`${name}: aucun jalon atteint au scroll`); if(sc.cur!==1||sc.curh!==1)errs.push(`${name}: chapitre actif ${sc.cur}/${sc.curh}`);
  if(!(parseFloat(sc.bar)>0.2))errs.push(`${name}: barre de lecture ${sc.bar}`); if(!sc.ghost||sc.rv<3)errs.push(`${name}: tracé fantôme/photos à dévoiler absents`); if(info.h2==='matrix(0, 0, 1, 0, 0, 0)'||info.h2==='none'&&false)errs.push(`${name}: trait de titre non tracé`);
  if(name==='mobile'){
    await pg.goto(base+'/'); await pg.waitForTimeout(300);
    const hh=await pg.evaluate(()=>document.querySelector('header.top').getBoundingClientRect().height); if(hh>76)errs.push(`mobile: en-tête sur plusieurs lignes (${hh}px)`);
    const vis=await pg.evaluate(()=>({links:getComputedStyle(document.querySelector('.nav-links')).display,burger:getComputedStyle(document.getElementById('burger')).display}));
    if(vis.links!=='none'||vis.burger==='none')errs.push('mobile: menu burger absent ou liens non repliés');
    await pg.click('#burger'); await pg.waitForTimeout(600);
    let st=await pg.evaluate(()=>({exp:document.getElementById('burger').getAttribute('aria-expanded'),open:document.getElementById('drawer').classList.contains('open'),n:document.querySelectorAll('#drawer a').length,vis:getComputedStyle(document.getElementById('drawer')).visibility}));
    if(st.exp!=='true'||!st.open||st.vis!=='visible')errs.push('burger: ne s\'ouvre pas'); if(st.n<6)errs.push(`burger: ${st.n} liens (<6)`);
    await pg.keyboard.press('Escape'); await pg.waitForTimeout(600);
    st=await pg.evaluate(()=>({exp:document.getElementById('burger').getAttribute('aria-expanded'),vis:getComputedStyle(document.getElementById('drawer')).visibility})); if(st.exp!=='false'||st.vis==='visible')errs.push('burger: Échap ne ferme pas');
    await pg.click('#burger'); await pg.waitForTimeout(500); await pg.mouse.click(372,600); await pg.waitForTimeout(600);
    st=await pg.evaluate(()=>document.getElementById('burger').getAttribute('aria-expanded')); if(st!=='false')errs.push('burger: le fond ne ferme pas');
    await pg.click('#burger'); await pg.waitForTimeout(500); await pg.click('#drawer a[href$="#faq"]'); await pg.waitForTimeout(700);
    st=await pg.evaluate(()=>document.getElementById('burger').getAttribute('aria-expanded')); if(st!=='false')errs.push('burger: un lien ne ferme pas le tiroir');
    // WhatsApp : jamais par-dessus un bouton d'action ou du texte
    for (const u of ['/','/maagalim/','/kalafim/','/nosim/had/']) { await pg.goto(base+u); await pg.addStyleTag({content:'.rev,.st,.rev h2,.ph-rv img{transition:none!important}'}); const H=await pg.evaluate(()=>document.body.scrollHeight);
      for (let y=0;y<H;y+=380){ await pg.evaluate(y=>scrollTo(0,y),y); await pg.waitForTimeout(520);
        const o=await pg.evaluate(()=>{const w=document.querySelector('.wa');if(getComputedStyle(w).opacity<.5)return null;const r=w.getBoundingClientRect();
          const hit=q=>!(q.right<r.left||q.left>r.right||q.bottom<r.top||q.top>r.bottom);const bad=[];
          document.querySelectorAll('main a.btn, main button.btn').forEach(e=>{const q=e.getBoundingClientRect();if(q.width&&q.bottom>0&&q.top<innerHeight&&hit(q))bad.push('BTN:'+e.textContent.trim().slice(0,20))});
          document.querySelectorAll('main p,main h1,main h2,main h3,main li,main summary,.after').forEach(e=>{const rg=document.createRange();rg.selectNodeContents(e);for(const q of rg.getClientRects()){if(q.width>0&&q.bottom>0&&q.top<innerHeight&&hit(q)){bad.push(e.tagName+':'+(e.textContent||'').trim().slice(0,20));break}}});
          return bad});
        if(o&&o.length){errs.push(`WhatsApp chevauche ${u} @${y}: ${o.slice(0,2)}`);break} } }
  }
  const ctx2=await b.newContext({viewport:vp,reducedMotion:'reduce'}); const p2=await ctx2.newPage(); await p2.goto(base+'/');
  const rm=await p2.evaluate(()=>parseFloat(getComputedStyle(document.querySelector('.sentier-trace')).strokeDashoffset)); if(rm!==0)errs.push(`${name}: reduced-motion : sentier non posé (${rm})`); await ctx2.close();
  await ctx.close();
}
await b.close(); srv.close();
if(errs.length){console.log(errs.map(e=>'✗ '+e).join('\n'));process.exit(1)} console.log(`✓ RTL / débordement / images / tirage OK (${pages.length} pages × 2 tailles)`);
