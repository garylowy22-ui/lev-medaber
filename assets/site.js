/* Lev Medaber : JavaScript minimal. Aucun calcul par image au défilement. */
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
/* ambiance : la couleur du fond glisse doucement d'une section à l'autre (parchemin, teinte, cannelle) */
var T={nuit:'#FBF8F3',parchemin:'#FBF8F3',teinte:'#F6F0E7',cannelle:'#F3E6D6'},secs=document.querySelectorAll('[data-tone]');
if(!secs.length||!('IntersectionObserver' in window))return;
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting)document.body.style.backgroundColor=T[e.target.dataset.tone]||T.parchemin})},{rootMargin:'-45% 0px -45% 0px'});
secs.forEach(function(s){io.observe(s)});
})();

(function(){
/* les quatre kavanot : s'ouvrent au survol, au focus ou au toucher ; se referment quand on quitte la case ou qu'elle sort de l'écran */
var ks=[].slice.call(document.querySelectorAll('.kav'));if(!ks.length)return;
var fine=matchMedia('(hover:hover) and (pointer:fine)').matches;
function set(k,on){k.classList.toggle('open',on);k.querySelector('.kav-btn').setAttribute('aria-expanded',on?'true':'false')}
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
/* inscription : envoie au Google Form si configuré (data-action + identifiants), sinon ouvre un message WhatsApp pré-rempli */
var f=document.getElementById('inscr');if(!f)return;
var err=document.getElementById('inscr-err'),merci=document.getElementById('inscr-merci');
f.addEventListener('submit',function(e){e.preventDefault();
 var nom=f.elements.nom.value.trim(),tel=f.elements.tel.value.trim(),c=f.querySelector('input[name=cercle]:checked'),cercle=c?c.value:'',msg=f.elements.message.value.trim();
 if(!nom||!tel){err.hidden=false;(nom?f.elements.tel:f.elements.nom).focus();return}err.hidden=true;
 var ch={};try{ch=JSON.parse(f.dataset.champs||'{}')}catch(x){}
 function fini(){merci.hidden=false;f.querySelector('button[type=submit]').disabled=true}
 function wa(){var t='שלום, אני '+nom+' ('+tel+').\n'+cercle+(msg?'\n'+msg:'');window.open('https://wa.me/'+f.dataset.wa+'?text='+encodeURIComponent(t),'_blank','noopener');fini()}
 if(f.dataset.action&&ch.nom&&ch.tel){var d=new FormData();d.append(ch.nom,nom);d.append(ch.tel,tel);if(ch.cercle)d.append(ch.cercle,cercle);if(ch.message)d.append(ch.message,msg);
  fetch(f.dataset.action,{method:'POST',mode:'no-cors',body:d}).then(fini,wa)}else wa();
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
