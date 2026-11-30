(function(){
var el=document.getElementById('cartes-data');if(!el)return;
var ALL=JSON.parse(el.textContent),mode='solo',bag=[],busy=false;
var reduce=matchMedia('(prefers-reduced-motion:reduce)').matches;
var $=function(s){return document.querySelector(s)};
var deck=$('#deck'),card=$('#card'),txt=$('#card-txt'),fam=$('#card-fam'),sub=$('#card-sub'),after=$('#after'),help=$('#mode-help'),live=$('#live');
var HELP={solo:'לב בלבד: שאלות להתבוננות אישית, לבד עם עצמי.',group:'לב והד: לשניים או לקבוצה. מי שמדבר, ומי שמחזיר הד.'};
var SUB={lev:'לדבר מהלב, בגוף ראשון',had:'הד: להחזיר בלי עצות'};
function pool(){return ALL.filter(function(c){return mode==='group'||c.famille==='lev'})}
function shuffle(a){a=a.slice();for(var i=a.length-1;i>0;i--){var j=Math.floor(Math.random()*(i+1)),t=a[i];a[i]=a[j];a[j]=t}return a}
function refill(){bag=shuffle(pool())}
function draw(){
 if(busy)return;busy=true;
 if(!bag.length)refill();
 var c=bag.pop();
 card.className='card shown '+c.famille;
 fam.textContent=c.label;txt.textContent=c.texte;sub.textContent=SUB[c.famille];
 live.textContent=c.label+': '+c.texte;
 deck.style.display='none';after.classList.add('on');
 var done=function(){card.classList.add('revealed');busy=false;$('#again').focus({preventScroll:true})};
 if(reduce){done()}else{void card.offsetWidth;setTimeout(done,420)}
}
function again(){
 if(reduce){draw();return}
 card.classList.remove('revealed');busy=false;setTimeout(draw,550);
}
deck.addEventListener('click',draw);
$('#again').addEventListener('click',again);
document.querySelectorAll('input[name=mode]').forEach(function(r){r.addEventListener('change',function(){
 mode=r.value;help.textContent=HELP[mode];bag=[];
 card.className='card';after.classList.remove('on');deck.style.display='';live.textContent='';
})});
help.textContent=HELP[mode];
})();
(function(){var r=matchMedia('(prefers-reduced-motion:reduce)').matches,els=document.querySelectorAll('.rev');
if(r||!('IntersectionObserver' in window)){els.forEach(function(e){e.classList.add('on')});return}
var o=new IntersectionObserver(function(es){es.forEach(function(x){if(x.isIntersecting){x.target.classList.add('on');o.unobserve(x.target)}})},{threshold:.1});els.forEach(function(e){o.observe(e)});})();


(function(){
/* défilement éditorial : cartes, liens et paragraphes se posent un à un (désactivé si mouvement réduit) */
if(matchMedia('(prefers-reduced-motion:reduce)').matches||!('IntersectionObserver' in window))return;
var items=[];document.querySelectorAll('.grid,.links,.article,.faq').forEach(function(box){
 [].slice.call(box.children).forEach(function(el,i){if(el.tagName==='H1'||el.classList.contains('crumbs')||el.classList.contains('ph'))return;el.classList.add('st');el.style.setProperty('--d',Math.min(i,5)*.09+'s');items.push(el)})});
var o=new IntersectionObserver(function(es){es.forEach(function(x){if(x.isIntersecting){x.target.classList.add('on');o.unobserve(x.target)}})},{threshold:.12,rootMargin:'0px 0px -6% 0px'});
items.forEach(function(e){o.observe(e)});
/* chaleur qui suit le doigt ou le curseur sur les boutons */
document.querySelectorAll('.btn').forEach(function(b){b.addEventListener('pointermove',function(e){var r=b.getBoundingClientRect();b.style.setProperty('--mx',((e.clientX-r.left)/r.width*100).toFixed(0)+'%')},{passive:true})});
})();

(function(){
/* LE FIL QUI RELIE : deux brins (violet et ocre) se croisent le long de la page comme un tissage ; une pelote avance au bout du fil ;
   un jalon marque chaque chapitre, le chapitre en cours est mis en avant. Transform/stroke seulement, aucun recalcul de mise en page au défilement. */
var reduce=matchMedia('(prefers-reduced-motion:reduce)').matches;
var main=document.querySelector('main'),svg=document.querySelector('.sentier'),A=document.querySelector('.fil-a'),B=document.querySelector('.fil-b');
if(!main||!svg||!A||!B)return;
var heads=[].slice.call(main.querySelectorAll('h1,h2')),jal=[],imgs=[].slice.call(document.querySelectorAll('.ph img')),max=0,tick=false,geo={H:1,w:20,left:0};
var totA=A.getTotalLength(),totB=B.getTotalLength();
var ball=document.createElement('div');ball.className='pelote';ball.setAttribute('aria-hidden','true');
ball.innerHTML='<svg viewBox="0 0 40 40" focusable="false"><circle cx="20" cy="20" r="14" fill="#8B5E77"/><path d="M8 15C16 22 26 22 33 13M7 21C16 29 27 29 34 20M10 28C17 33 25 33 31 27" fill="none" stroke="#FCF9F2" stroke-opacity=".55" stroke-width="1.6" stroke-linecap="round"/><path d="M32 26C38 30 36 36 29 37" fill="none" stroke="#8B5E77" stroke-width="2" stroke-linecap="round"/></svg>';
main.appendChild(ball);
function clamp(v,a,b){return Math.max(a,Math.min(b,v))}
function at(path,tot,frac){var lo=0,hi=tot,y=frac*1000;for(var i=0;i<24;i++){var m=(lo+hi)/2;if(path.getPointAtLength(m).y<y)lo=m;else hi=m}return{len:lo/tot,x:path.getPointAtLength(lo).x}}
function measure(){var mr=main.getBoundingClientRect(),sr=svg.getBoundingClientRect();geo.H=Math.max(1,mr.height);geo.w=sr.width;geo.left=sr.left-mr.left}
function build(){measure();jal.forEach(function(j){j.el.remove()});jal=[];var mr=main.getBoundingClientRect();
 heads.forEach(function(h){var r=h.getBoundingClientRect(),y=r.top-mr.top+r.height/2,f=clamp(y/geo.H,.001,.999);
  var el=document.createElement('span');el.className='jalon';el.setAttribute('aria-hidden','true');
  el.style.top=y+'px';el.style.left=(geo.left+at(A,totA,f).x/100*geo.w)+'px';main.appendChild(el);jal.push({el:el,f:f,h:h})})}
function place(p,drawn){var a=at(A,totA,drawn),b=at(B,totB,Math.max(0,drawn-.012));
 A.style.strokeDashoffset=(1-a.len).toFixed(4);B.style.strokeDashoffset=(1-b.len).toFixed(4);
 var bs=ball.offsetWidth||28,pa=at(A,totA,p),x=clamp(geo.left+pa.x/100*geo.w,geo.left+bs/2,geo.left+Math.max(bs,geo.w)-bs/2),y=clamp(p*geo.H,bs/2,geo.H-bs/2);
 ball.style.transform='translate3d('+(x-bs/2).toFixed(1)+'px,'+(y-bs/2).toFixed(1)+'px,0) rotate('+(reduce?0:Math.round(p*900))+'deg)'}
function upd(){tick=false;var vh=innerHeight,r=main.getBoundingClientRect();
 var p=clamp((vh*.7-r.top)/r.height,0,1);if(reduce)p=1;if(p>max)max=p;
 place(p,max);
 document.documentElement.style.setProperty('--p',clamp(scrollY/Math.max(1,document.documentElement.scrollHeight-vh),0,1).toFixed(3));
 var cur=null;jal.forEach(function(j){if(reduce||max>=j.f)j.el.classList.add('on');
  if(j.h.getBoundingClientRect().top+j.h.offsetHeight/2<=vh*.6)cur=j});   /* chapitre actif : le dernier titre déjà passé */
 jal.forEach(function(j){var on=j===cur;j.el.classList.toggle('cur',on);j.h.classList.toggle('cur-h',on)});
 if(!reduce)imgs.forEach(function(im){var b=im.parentNode.getBoundingClientRect();if(b.bottom<0||b.top>vh)return;
  im.style.transform='scale(1.14) translateY('+(((b.top+b.height/2)/vh-.5)*-34).toFixed(1)+'px)'})}
function req(){if(!tick){tick=true;requestAnimationFrame(upd)}}
function refresh(){build();req()}
addEventListener('scroll',req,{passive:true});addEventListener('resize',refresh);addEventListener('load',refresh);
if('ResizeObserver' in window){var ro=new ResizeObserver(function(){refresh()});ro.observe(main)}   /* accordéons, polices, rotation : la géométrie suit */
refresh();upd();
/* photos : elles se dévoilent de haut en bas à l'entrée */
if(!reduce&&'IntersectionObserver' in window){var o=new IntersectionObserver(function(es){es.forEach(function(x){if(x.isIntersecting){x.target.classList.add('on');o.unobserve(x.target)}})},{threshold:.15});
 document.querySelectorAll('.ph').forEach(function(p){p.classList.add('ph-rv');o.observe(p)})}
})();

(function(){
/* menu burger : ouvre le tiroir, ferme avec Échap, le fond ou un lien ; le focus reste dans le tiroir */
var bg=document.getElementById('burger'),dr=document.getElementById('drawer'),bd=document.getElementById('backdrop'),cl=document.getElementById('drawer-close');
if(!bg||!dr)return;
function open(){dr.hidden=false;bd.hidden=false;requestAnimationFrame(function(){dr.classList.add('open');bd.classList.add('open')});
 bg.setAttribute('aria-expanded','true');bg.setAttribute('aria-label','סגירת התפריט');document.body.classList.add('menu-open');setTimeout(function(){cl.focus()},50)}
function close(back){dr.classList.remove('open');bd.classList.remove('open');bg.setAttribute('aria-expanded','false');bg.setAttribute('aria-label','פתיחת התפריט');document.body.classList.remove('menu-open');
 setTimeout(function(){if(!dr.classList.contains('open')){dr.hidden=true;bd.hidden=true}},400);if(back!==false)bg.focus()}
bg.addEventListener('click',function(){bg.getAttribute('aria-expanded')==='true'?close():open()});
cl.addEventListener('click',function(){close()});bd.addEventListener('click',function(){close()});
dr.addEventListener('click',function(e){if(e.target.closest('a'))close(false)});
document.addEventListener('keydown',function(e){if(bg.getAttribute('aria-expanded')!=='true')return;
 if(e.key==='Escape'){close();return}
 if(e.key==='Tab'){var f=[].slice.call(dr.querySelectorAll('a,button')).filter(function(x){return x.offsetParent!==null});if(!f.length)return;
  var first=f[0],last=f[f.length-1];if(e.shiftKey&&document.activeElement===first){e.preventDefault();last.focus()}else if(!e.shiftKey&&document.activeElement===last){e.preventDefault();first.focus()}}});
addEventListener('resize',function(){if(innerWidth>860&&bg.getAttribute('aria-expanded')==='true')close(false)});
})();
(function(){
/* WhatsApp flottant : se retire dès qu'une ligne de texte, un bouton ou une image passe dessous ; réapparaît dans les espaces libres */
var w=document.querySelector('.wa');if(!w)return;var tick=false;
var SEL='main p,main h1,main h2,main h3,main li,main summary,main label,main .legende,main .num,footer p,.after';
function hit(a,b,m){return !(b.right<a.left-m||b.left>a.right+m||b.bottom<a.top-m||b.top>a.bottom+m)}
function check(){tick=false;var r=w.getBoundingClientRect();
 var blocked=false,vh=innerHeight;
 if(document.body.classList.contains('menu-open'))blocked=true;
 if(!blocked){document.querySelectorAll('main a.btn,main button.btn,main .ph,.deck,.card.shown,.modes,main .feature').forEach(function(e){var q=e.getBoundingClientRect();if(q.bottom>0&&q.top<vh&&hit(r,q,18))blocked=true})}
 if(!blocked){var els=document.querySelectorAll(SEL);for(var i=0;i<els.length&&!blocked;i++){var e=els[i],q=e.getBoundingClientRect();
   if(q.bottom<0||q.top>vh||!hit(r,q,18))continue;
   var rg=document.createRange();rg.selectNodeContents(e);var rs=rg.getClientRects();
   for(var k=0;k<rs.length;k++){if(rs[k].width>0&&hit(r,rs[k],18)){blocked=true;break}}}}
 w.classList.toggle('cache',blocked)}
var until=0,loop=false;function frame(){check();if(performance.now()<until)requestAnimationFrame(frame);else loop=false}
function req(){until=performance.now()+1300;if(!loop){loop=true;requestAnimationFrame(frame)}}
addEventListener('scroll',req,{passive:true});addEventListener('resize',req);addEventListener('load',req);document.addEventListener('transitionend',req,true);document.addEventListener('load',req,true);if('ResizeObserver' in window){new ResizeObserver(req).observe(document.body)}document.addEventListener('click',function(){setTimeout(req,50)});req();
})();
