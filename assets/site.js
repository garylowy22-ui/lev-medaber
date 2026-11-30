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
/* LE FIL ET LA PELOTE (d'après le bac à sable de Gg) : un fil se déroule de droite à gauche au fil du défilement,
   la pelote roule au bout du fil et rapetisse en se déroulant. Coordonnées écran recalculées au redimensionnement seulement ;
   au défilement : un seul getPointAtLength et deux transform par image. Rien si mouvement réduit. */
var root=document.documentElement,reduce=matchMedia('(prefers-reduced-motion:reduce)').matches;
function prog(){return Math.min(1,Math.max(0,scrollY/Math.max(1,root.scrollHeight-innerHeight)))}
/* chapitre en cours : le dernier titre passé au-dessus de 40 % de l'écran ; lecture seule de ~10 rectangles, 4 fois par seconde au plus */
var hs=[].slice.call(document.querySelectorAll('main h2')),curH=null,lastChap=0;
function chap(force){var now=Date.now();if(!force&&now-lastChap<250)return;lastChap=now;var lim=innerHeight*.4,c=null;
 for(var i=0;i<hs.length;i++){if(hs[i].getBoundingClientRect().top<lim)c=hs[i];else break}
 if(c!==curH){if(curH)curH.classList.remove('cur-h');if(c)c.classList.add('cur-h');curH=c}}
var ct;addEventListener('scroll',function(){clearTimeout(ct);ct=setTimeout(function(){chap(true)},160)},{passive:true});
/* photos : elles se dévoilent à l'entrée */
if(!reduce&&'IntersectionObserver' in window){var po=new IntersectionObserver(function(es){es.forEach(function(x){if(x.isIntersecting){x.target.classList.add('on');po.unobserve(x.target)}})},{threshold:.15});
 document.querySelectorAll('.ph').forEach(function(p){p.classList.add('ph-rv');po.observe(p)})}
var svg=document.querySelector('.fil-layer'),guide=document.querySelector('.fil-guide'),trace=document.querySelector('.fil-trace'),ball=document.querySelector('.pelote'),spin=document.querySelector('.pelote-spin');
var tick=false,L=1,k=1,W=0,H=0,last=-1;
function barOnly(){chap();root.style.setProperty('--p',prog().toFixed(3))}
if(reduce||!svg||!trace||!ball){addEventListener('scroll',barOnly,{passive:true});barOnly();return}
/* tracé dans un repère 400×900, converti en pixels écran */
var P=[[320,40],[90,140,330,250,120,370],[310,490,95,610,280,730],[190,800,200,840,200,870]];
function geom(){W=innerWidth;H=innerHeight;var sx=W/400,sy=H/900;k=(sx+sy)/2;
 var d='M'+(P[0][0]*sx).toFixed(1)+' '+(P[0][1]*sy).toFixed(1);
 for(var i=1;i<P.length;i++){var c=P[i];d+=' C'+[c[0]*sx,c[1]*sy,c[2]*sx,c[3]*sy,c[4]*sx,c[5]*sy].map(function(v){return v.toFixed(1)}).join(' ')}
 svg.setAttribute('viewBox','0 0 '+W+' '+H);guide.setAttribute('d',d);trace.setAttribute('d',d);
 L=trace.getTotalLength();trace.style.strokeDasharray=L.toFixed(1);last=-1}
function draw(){tick=false;chap();var p=prog();root.style.setProperty('--p',p.toFixed(3));if(Math.abs(p-last)<.0004)return;last=p;
 trace.style.strokeDashoffset=(L*(1-p)).toFixed(1);
 var pt=trace.getPointAtLength(p*L),s=1-.35*p;
 ball.style.transform='translate3d('+pt.x.toFixed(1)+'px,'+pt.y.toFixed(1)+'px,0) scale('+s.toFixed(3)+')';
 spin.setAttribute('transform','rotate('+((p*L)/(15*s)*57.3%360).toFixed(1)+')')}   /* elle roule : angle = distance / rayon */
function req(){if(!tick){tick=true;requestAnimationFrame(draw)}}
geom();draw();ball.classList.add('on');svg.classList.add('on');
addEventListener('scroll',req,{passive:true});
var rt;addEventListener('resize',function(){clearTimeout(rt);rt=setTimeout(function(){geom();req()},120)});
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
var until=0,loop=false,lastC=0;function frame(t){if(t-lastC>90){lastC=t;check()}if(performance.now()<until)requestAnimationFrame(frame);else{check();loop=false}}
function req(){until=performance.now()+900;if(!loop){loop=true;requestAnimationFrame(frame)}}
addEventListener('scroll',req,{passive:true});addEventListener('resize',req);addEventListener('load',req);document.addEventListener('transitionend',req,true);document.addEventListener('load',req,true);if('ResizeObserver' in window){new ResizeObserver(req).observe(document.body)}document.addEventListener('click',function(){setTimeout(req,50)});req();
})();
