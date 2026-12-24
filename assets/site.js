/* Lev Medaber : JavaScript minimal. Aucun calcul par image au défilement. */
(function(){
/* tirage : seul = une carte לב ; en duo = d'abord une carte לב (celui qui parle), puis, en second temps, une carte הדהוד (celui qui écoute) */
var el=document.getElementById('cartes-data');if(!el)return;
var ALL=JSON.parse(el.textContent),mode='solo',bags={lev:[],had:[]},busy=false;
var reduce=matchMedia('(prefers-reduced-motion:reduce)').matches;
var $=function(s){return document.querySelector(s)};
var deck=$('#deck'),c1=$('#card'),c2=$('#card2'),after=$('#after'),help=$('#mode-help'),live=$('#live'),echo=$('#echo'),again=$('#again');
var HELP={solo:'קלף לב: שאלה קטנה להתבוננות אישית.',group:'קודם קלף לב למי שמדבר, ואז קלף הדהוד למי שמקשיב.'};
var SUB={lev:'לדבר מהלב, בגוף ראשון',had:'הדהוד: להחזיר בלי עצות'},LAB={lev:'לב',had:'הדהוד'};
function shuffle(a){a=a.slice();for(var i=a.length-1;i>0;i--){var j=Math.floor(Math.random()*(i+1)),t=a[i];a[i]=a[j];a[j]=t}return a}
function pick(f){if(!bags[f].length)bags[f]=shuffle(ALL.filter(function(c){return c.famille===f}));return bags[f].pop()}
function show(card,c,then){card.className='card shown '+c.famille;card.querySelector('.fam').textContent=LAB[c.famille];card.querySelector('.txt').textContent=c.texte;card.querySelector('.sub').textContent=SUB[c.famille];
 live.textContent=LAB[c.famille]+': '+c.texte;
 var done=function(){card.classList.add('revealed');busy=false;if(then)then()};if(reduce)done();else{void card.offsetWidth;setTimeout(done,420)}}
function hide(card){card.className='card'}
function heart(){if(busy)return;busy=true;deck.style.display='none';hide(c2);after.classList.add('on');
 echo.hidden=mode!=='group';again.hidden=mode==='group';again.textContent=mode==='group'?again.dataset.duo:again.dataset.solo;
 show(c1,pick('lev'),function(){(mode==='group'?echo:again).focus({preventScroll:true})})}
function echoCard(){if(busy)return;busy=true;echo.hidden=true;again.hidden=false;show(c2,pick('had'),function(){again.focus({preventScroll:true})})}
function next(){if(reduce){heart();return}c1.classList.remove('revealed');c2.classList.remove('revealed');busy=false;setTimeout(heart,500)}
deck.addEventListener('click',heart);echo.addEventListener('click',echoCard);again.addEventListener('click',next);
document.querySelectorAll('input[name=mode]').forEach(function(r){r.addEventListener('change',function(){
 mode=r.value;help.textContent=HELP[mode];hide(c1);hide(c2);after.classList.remove('on');deck.style.display='';live.textContent='';echo.hidden=true;again.hidden=false;
})});
help.textContent=HELP[mode];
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

/* fond : parchemin fixe (#F6F1E6), plus de changement de couleur entre les sections (demande de Gg) */

(function(){
/* les quatre kavanot : s'ouvrent au survol, au focus ou au toucher ; se referment quand on quitte la case ou qu'elle sort de l'écran */
var ks=[].slice.call(document.querySelectorAll('.kav'));if(!ks.length)return;
var fine=matchMedia('(hover:hover) and (pointer:fine)').matches;
var nd=document.querySelectorAll('.anneau .noeud');
function set(k,on){k.classList.toggle('open',on);var n=nd[ks.indexOf(k)];if(n)n.classList.toggle('on',on);k.querySelector('.kav-btn').setAttribute('aria-expanded',on?'true':'false')}
ks.forEach(function(k){var b=k.querySelector('.kav-btn');
 if(fine){k.addEventListener('mouseenter',function(){set(k,true)});k.addEventListener('mouseleave',function(){if(document.activeElement!==b)set(k,false)})}
 b.addEventListener('focus',function(){if(b.matches(':focus-visible'))set(k,true)});b.addEventListener('blur',function(){if(!fine||!k.matches(':hover'))set(k,false)});
 b.addEventListener('click',function(e){if(fine&&e.detail>0)return;set(k,!k.classList.contains('open'))});   /* toucher / clavier : bascule */
});
if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(!e.isIntersecting)set(e.target,false)})});ks.forEach(function(k){io.observe(k)})}
})();

(function(){
/* les trois temps se posent doucement à l'arrivée (une seule fois) */
var ts=document.querySelectorAll('.temps-i');if(!ts.length)return;
if(matchMedia('(prefers-reduced-motion:reduce)').matches||!('IntersectionObserver' in window)){ts.forEach(function(t){t.classList.add('on')});return}
var io=new IntersectionObserver(function(es){es.forEach(function(e,i){if(e.isIntersecting){e.target.style.transitionDelay=(i*.12)+'s';e.target.classList.add('on');io.unobserve(e.target)}})},{rootMargin:'0px 0px -12% 0px'});
ts.forEach(function(t){io.observe(t)});
})();

(function(){
/* inscription : envoie au Google Form si configuré, sinon ouvre un message WhatsApp clair selon le choix (formulé avec baba) */
var f=document.getElementById('inscr');if(!f)return;
var err=document.getElementById('inscr-err'),merci=document.getElementById('inscr-merci'),dem=document.getElementById('demande');
var M={};try{M=JSON.parse(f.dataset.msgs||'{}')}catch(x){}
function val(n){var c=f.querySelector('input[name='+n+']:checked');return c?c:null}
function maj(){var q=(val('cercle')||{}).value==='question';dem.hidden=q}   /* « רק רציתי לשאול » : pas de choix détails / inscription */
f.querySelectorAll('input[name=cercle]').forEach(function(r){r.addEventListener('change',maj)});maj();
f.addEventListener('submit',function(e){e.preventDefault();
 var nom=f.elements.nom.value.trim(),tel=f.elements.tel.value.trim(),msg=f.elements.message.value.trim();
 if(!nom||!tel){err.hidden=false;(nom?f.elements.tel:f.elements.nom).focus();return}err.hidden=true;
 var c=val('cercle'),d=val('demande'),ck=c?c.value:'question',dk=d?d.value:'details';
 var corps=((M.msg||{})[ck]||{})[dk]||'';
 /* le numéro est isolé (U+2068…U+2069) pour rester lisible dans un message en hébreu */
 var texte=(M.debut||'').replace('{nom}',nom).replace('{tel}','⁨'+tel+'⁩')+' '+corps;
 if(ck==='question')texte+=msg?' '+msg:' '+(M.vide||'');else if(msg)texte+='\n'+msg;
 var sujet=(c?c.dataset.label:'')+(ck!=='question'&&d?' · '+d.dataset.label:'');
 var ch={};try{ch=JSON.parse(f.dataset.champs||'{}')}catch(x){}
 function fini(){merci.hidden=false;f.querySelector('button[type=submit]').disabled=true}
 function wa(){window.open('https://wa.me/'+f.dataset.wa+'?text='+encodeURIComponent(texte),'_blank','noopener,noreferrer');fini()}
 if(f.dataset.action&&ch.nom&&ch.tel){var p=new FormData();p.append(ch.nom,nom);p.append(ch.tel,tel);if(ch.cercle)p.append(ch.cercle,sujet);if(ch.message)p.append(ch.message,msg);
  fetch(f.dataset.action,{method:'POST',mode:'no-cors',body:p}).then(fini,wa)}else wa();
});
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

(function(){var h=document.querySelector("header.top");if(!h)return;var f=function(){h.classList.toggle("scrolled",window.scrollY>8)};f();window.addEventListener("scroll",f,{passive:true})})();

(function(){
/* barre d'inscription : apparaît après le hero, disparaît devant le formulaire. Un seul test au franchissement du seuil, pas de calcul par image. */
var b=document.getElementById('barre');if(!b)return;
var past=false,inForm=false,t=0;
function show(){var on=past&&!inForm;if(on&&b.hidden){b.hidden=false;void b.offsetWidth}b.classList.toggle('on',on);document.body.classList.toggle('has-barre',on);b.toggleAttribute('inert',!on)}
if('IntersectionObserver' in window){
 var top=document.querySelector('.hero')||document.querySelector('main');
 new IntersectionObserver(function(es){past=!es[0].isIntersecting&&es[0].boundingClientRect.top<0;show()}).observe(top);
 var fm=document.getElementById('harshama');if(fm)new IntersectionObserver(function(es){inForm=es[0].isIntersecting;show()},{rootMargin:'0px 0px -20% 0px'}).observe(fm);
}else{past=true;show()}
b.setAttribute('inert','');
})();
