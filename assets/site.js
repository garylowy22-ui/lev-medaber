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
var reduce=matchMedia('(prefers-reduced-motion:reduce)').matches;
var path=document.querySelector('.sentier-trace'),main=document.querySelector('main'),imgs=[].slice.call(document.querySelectorAll('.ph img')),tick=false;
if(reduce){if(path)path.style.strokeDashoffset=0;return}
function upd(){tick=false;var vh=innerHeight;
 if(path&&main){var r=main.getBoundingClientRect(),p=(vh*.7-r.top)/r.height;p=Math.max(0,Math.min(1,p));
  if(p>(upd.max||0))upd.max=p; path.style.strokeDashoffset=1-upd.max}  /* le tracé reste posé : il ne se rétracte pas */
 imgs.forEach(function(im){var b=im.parentNode.getBoundingClientRect();if(b.bottom<0||b.top>vh)return;
  var k=((b.top+b.height/2)/vh-.5);im.style.transform='scale(1.14) translateY('+(k*-34).toFixed(1)+'px)'})}
function req(){if(!tick){tick=true;requestAnimationFrame(upd)}}
addEventListener('scroll',req,{passive:true});addEventListener('resize',req);upd();
})();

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
