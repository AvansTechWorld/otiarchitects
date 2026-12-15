(function(){
var $=function(s,r){return (r||document).querySelector(s)},$$=function(s,r){return [].slice.call((r||document).querySelectorAll(s))};
/* ---------- menu + header ---------- */
var b=$('#menuBtn'),n=$('#nav'),nx=$('#navClose'),root=document.documentElement;
if(b&&n){
 function setMenu(open){n.classList.toggle('open',open);b.setAttribute('aria-expanded',String(open));root.classList.toggle('nav-open',open);if(open&&nx)setTimeout(function(){nx.focus()},40)}
 b.addEventListener('click',function(){setMenu(!n.classList.contains('open'))});
 if(nx)nx.addEventListener('click',function(){setMenu(false);b.focus()});
 $$('#nav a').forEach(function(a){a.addEventListener('click',function(){setMenu(false)})});
 document.addEventListener('keydown',function(e){if(e.key==='Escape'&&n.classList.contains('open')){setMenu(false);b.focus()}});
 window.addEventListener('resize',function(){if(window.innerWidth>960&&n.classList.contains('open'))setMenu(false)},{passive:true})}
var h=$('header.top');if(h){var f=function(){h.classList.toggle('sc',window.scrollY>8)};f();window.addEventListener('scroll',f,{passive:true})}
/* ---------- sheet index strip ---------- */
/* a sticky strip must start below the sticky header, and show the current tile */
if(h){var mh=function(){root.style.setProperty('--hdr',h.offsetHeight+'px')};mh();
 window.addEventListener('resize',mh,{passive:true});
 if(window.ResizeObserver)new ResizeObserver(mh).observe(h)}
var strip=$('.ss');if(strip){var onTile=$('.sh.on',strip);
 if(onTile)strip.scrollLeft=onTile.offsetLeft-(strip.clientWidth-onTile.offsetWidth)/2}

/* ---------- projects: filter chips + image/index views ---------- */
var chips=$$('.chip[data-f]'),items=$$('.grid .card,.idx .row');
function count(){var s=$('#count');if(!s)return;var g=$('#vGrid'),n=0;$$('.card',g).forEach(function(d){if(!d.hidden)n++});s.textContent='Showing '+n+' projects'}
chips.forEach(function(c){c.addEventListener('click',function(){
 chips.forEach(function(x){var on=x===c;x.classList.toggle('on',on);x.setAttribute('aria-pressed',String(on))});
 var k=c.getAttribute('data-f');
 items.forEach(function(d){d.hidden=!(k==='all'||(d.getAttribute('data-t')||'').split(' ').indexOf(k)>-1)});count()})});
var vts=$$('.vt .chip');
vts.forEach(function(c){c.addEventListener('click',function(){
 vts.forEach(function(x){var on=x===c;x.classList.toggle('on',on);x.setAttribute('aria-pressed',String(on))});
 var list=c.getAttribute('data-v')==='list';$('#vGrid').hidden=list;$('#vList').hidden=!list})});

/* ---------- email links: straight to Gmail, Outlook or the device's mail app ---------- */
var mp=$('#mp');
if(mp){
 var touch=!!(window.matchMedia&&matchMedia('(pointer:coarse)').matches),cur=null,K='oti-mail',q=encodeURIComponent;
 var pref=function(v){try{if(v)localStorage.setItem(K,v);else return localStorage.getItem(K)}catch(e){}return null};
 var info=function(href){var u=new URL(href);return{to:decodeURIComponent(u.pathname),su:u.searchParams.get('subject')||'',bd:u.searchParams.get('body')||'',href:href}};
 var say=function(t,err){var m=$('#mpMsg');m.textContent=t||'';m.className='msg'+(err?' err':'')};
 var copyTxt=function(t,ok,bad){var fb=function(){var a=document.createElement('textarea');a.value=t;a.className='sr';document.body.appendChild(a);a.select();var r=false;try{r=document.execCommand('copy')}catch(e){}a.remove();r?ok():bad()};
  if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(t).then(ok,fb)}else fb()};
 var shut=function(){if(typeof mp.close==='function')mp.close();else mp.removeAttribute('open');document.documentElement.classList.remove('lock')};
 var ask=function(m){cur=m;say('');var nm=$('#nav');if(nm)nm.classList.remove('open');
  if(typeof mp.showModal==='function'){if(!mp.open)mp.showModal()}else mp.setAttribute('open','');
  document.documentElement.classList.add('lock');var f=$('[data-mp]',mp);if(f)setTimeout(function(){f.focus()},30)};
 var go=function(w,m){
  if(w==='gmail')window.open('https://mail.google.com/mail/?view=cm&fs=1&to='+q(m.to)+'&su='+q(m.su)+'&body='+q(m.bd),'_blank','noopener');
  else if(w==='outlook')window.open('https://outlook.office.com/mail/deeplink/compose?to='+q(m.to)+'&subject='+q(m.su)+'&body='+q(m.bd),'_blank','noopener');
  else location.href=m.href};
 mp.addEventListener('close',function(){document.documentElement.classList.remove('lock')});
 mp.addEventListener('click',function(e){if(e.target===mp)shut()});$('#mpX').addEventListener('click',shut);
 $$('[data-mp]',mp).forEach(function(b){b.addEventListener('click',function(){var w=b.getAttribute('data-mp'),m=cur||info($('a[href^="mailto:"]').href);
  if(w==='copy'){copyTxt(m.to,function(){say('Copied. Paste '+m.to+' into any email.')},function(){say('Copy was blocked. Please email '+m.to+' directly.',true)});return}
  pref(w);shut();go(w,m)})});
 /* phones and tablets: the installed mail app (often Gmail or Outlook) is the best handler, so leave mailto alone */
 if(touch)$$('[data-mpchoose]').forEach(function(b){b.hidden=true});
 $$('[data-mpchoose]').forEach(function(b){b.addEventListener('click',function(){var a=$('a[href^="mailto:"]');if(a)ask(info(a.href))})});
 document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href^="mailto:"]');
  if(!a||touch||a.hasAttribute('data-enquire')||e.defaultPrevented||e.metaKey||e.ctrlKey||e.shiftKey||e.button)return;
  e.preventDefault();var m=info(a.href),w=pref();if(w==='gmail'||w==='outlook'||w==='app')go(w,m);else ask(m)})}

/* ---------- selected-work gallery ---------- */
var g=$('#gal');
if(g){var step=function(d){var s=$('.slide',g);g.scrollBy({left:d*(s?s.getBoundingClientRect().width+16:320),behavior:'smooth'})};
 var pv=$('#galPrev'),nx=$('#galNext'),gb=$('#galBar'),gc=$('#galCount'),gs=$$('.slide:not(.more)',g);
 var sync=function(){var max=g.scrollWidth-g.clientWidth,x=g.scrollLeft;if(gb)gb.parentNode.style.setProperty('--gp',String(max>0?Math.max(.12,Math.min(1,(x+g.clientWidth*.35)/(max+g.clientWidth*.35))):1));
  if(pv)pv.disabled=x<4;if(nx)nx.disabled=x>max-4;
  if(gc&&gs.length){var o=gs[0].offsetLeft,k=0,b=1e9;gs.forEach(function(el,i){var dd=Math.abs(el.offsetLeft-o-x);if(dd<b){b=dd;k=i}});if(x>max-4&&max>0)k=gs.length-1;gc.textContent=(k+1<10?'0':'')+(k+1)+' / '+(gs.length<10?'0':'')+gs.length}};
 g.addEventListener('scroll',function(){requestAnimationFrame(sync)},{passive:true});window.addEventListener('resize',sync);sync();if(pv)pv.addEventListener('click',function(){step(-1)});if(nx)nx.addEventListener('click',function(){step(1)});
 g.addEventListener('keydown',function(e){if(e.key==='ArrowRight'){e.preventDefault();step(1)}if(e.key==='ArrowLeft'){e.preventDefault();step(-1)}})}

/* ---------- enquiry form ---------- */
var dlg=$('#enq'),form=$('#enqForm');
if(dlg&&form){
 var EMAIL=dlg.getAttribute('data-email'),EP=dlg.getAttribute('data-endpoint'),KEY=dlg.getAttribute('data-key');
 var F=function(k){return form.elements[k]},V=function(k){return (F(k).value||'').trim()};
 var msg=function(t,err){var m=$('#enqMsg');m.textContent=t||'';m.className='msg'+(err?' err':'')};
 var openD=function(){
  var nm=$('#nav');if(nm)nm.classList.remove('open');
  if(typeof dlg.showModal==='function'){if(!dlg.open)dlg.showModal()}else dlg.setAttribute('open','');
  document.documentElement.classList.add('lock');setTimeout(function(){var f=F('name');if(f)f.focus()},30)};
 var closeD=function(){if(typeof dlg.close==='function')dlg.close();else dlg.removeAttribute('open');document.documentElement.classList.remove('lock')};
 dlg.addEventListener('close',function(){document.documentElement.classList.remove('lock')});
 dlg.addEventListener('click',function(e){if(e.target===dlg)closeD()});
 $('#enqX').addEventListener('click',closeD);$$('[data-close]',dlg).forEach(function(x){x.addEventListener('click',closeD)});
 $$('a[data-enquire]').forEach(function(a){a.addEventListener('click',function(e){if(e.metaKey||e.ctrlKey||e.shiftKey||e.button)return;e.preventDefault();openD()})});
 if(location.hash==='#enquire')openD();
 var subject=function(){return 'Project enquiry'+(V('name')?' from '+V('name'):'')};
 var body=function(){return ['Hello Oti Architects,','','My name: '+V('name'),'Phone: '+V('phone'),'Email: '+V('email'),'Project type: '+V('type'),'Location: '+V('location'),'Budget range: '+V('budget'),'Preferred start: '+V('start'),'','About the project:',V('details')].join('\r\n')};
 var valid=function(){F('email').setCustomValidity(!V('email')&&!V('phone')?'Please give a phone number or an email address so we can reply.':'');
  if(!V('name')){F('name').setCustomValidity('Please tell us your name.')}else F('name').setCustomValidity('');
  if(!V('details')){F('details').setCustomValidity('Please add a few words about the project.')}else F('details').setCustomValidity('');
  return form.reportValidity()};
 ['name','phone','email','details'].forEach(function(k){F(k).addEventListener('input',function(){F('email').setCustomValidity('');F('name').setCustomValidity('');F('details').setCustomValidity('')})});
 var copy=function(t,ok,bad){
  var fb=function(){var a=document.createElement('textarea');a.value=t;a.className='sr';document.body.appendChild(a);a.select();var r=false;try{r=document.execCommand('copy')}catch(e){}a.remove();r?ok():bad()};
  if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(t).then(ok,fb)}else fb()};
 var q=encodeURIComponent;
 $$('[data-way]',dlg).forEach(function(btn){btn.addEventListener('click',function(){
  if(!valid())return;var w=btn.getAttribute('data-way'),su=subject(),bd=body();
  if(w==='gmail'){window.open('https://mail.google.com/mail/?view=cm&fs=1&to='+q(EMAIL)+'&su='+q(su)+'&body='+q(bd),'_blank','noopener');msg('Gmail is opening in a new tab. Press Send there to finish.')}
  else if(w==='outlook'){window.open('https://outlook.office.com/mail/deeplink/compose?to='+q(EMAIL)+'&subject='+q(su)+'&body='+q(bd),'_blank','noopener');msg('Outlook is opening in a new tab. Press Send there to finish.')}
  else if(w==='app'){location.href='mailto:'+EMAIL+'?subject='+q(su)+'&body='+q(bd);msg('If your email app did not open, choose Gmail, Outlook or Copy message instead.')}
  else{copy('To: '+EMAIL+'\r\nSubject: '+su+'\r\n\r\n'+bd,function(){msg('Copied. Paste it into any email and send it to '+EMAIL+'.')},function(){msg('Copy was blocked by your browser. Please email '+EMAIL+' directly.',true)})}})});
 $$('[data-copy]',dlg).forEach(function(c){c.addEventListener('click',function(){copy(c.getAttribute('data-copy'),function(){c.textContent='Copied'},function(){c.textContent='Select and copy'});setTimeout(function(){c.textContent='Copy address'},2500)})});
 var done=function(){$('#enqBody').hidden=true;msg('');$('#enqDone').hidden=false};
 form.addEventListener('submit',function(e){
  e.preventDefault();if(!EP)return;if(V('website')){done();return}if(!valid())return;
  var s=$('#enqSend');s.disabled=true;msg('Sending...');
  var data={name:V('name'),phone:V('phone'),email:V('email'),project_type:V('type'),location:V('location'),budget:V('budget'),start:V('start'),message:V('details'),subject:subject()};if(KEY)data.access_key=KEY;
  fetch(EP,{method:'POST',headers:{'Content-Type':'application/json','Accept':'application/json'},body:JSON.stringify(data)})
   .then(function(r){return r.json().catch(function(){return {}}).then(function(j){if(r.ok&&j.success!==false&&j.ok!==false){done()}else throw 0})})
   .catch(function(){s.disabled=false;var d=$('details.alt',dlg);if(d)d.open=true;msg('We could not send this just now. Please use one of the email options below, or call us.',true)})});
}
})();

/* ================= motion layer ================= */
(function(){
var d=document,r=d.documentElement,W=window,$=function(s,x){return(x||d).querySelector(s)},$$=function(s,x){return[].slice.call((x||d).querySelectorAll(s))};
var rm=r.classList.contains('rmx'),cl=function(v,a,b){return Math.max(a,Math.min(b,v))};
var mt=$('.mt');if(mt){mt.textContent=rm?'Play animation':'Pause animation';mt.setAttribute('aria-pressed',String(rm));
 mt.addEventListener('click',function(){try{localStorage.setItem('oti-motion',rm?'on':'off')}catch(e){}location.reload()})}
/* the opening plays once per visit and can be skipped by scrolling, tapping or pressing a key */
if(!rm&&$('.hero')){['wheel','keydown','pointerdown','touchstart'].forEach(function(e){W.addEventListener(e,function(){r.classList.add('sk')},{once:true,passive:true})});try{sessionStorage.setItem('oti-intro','1')}catch(e){}}
/* page transitions */
if(!rm){W.addEventListener('pageshow',function(e){if(e.persisted)r.classList.remove('go')});
 d.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href]');
  if(!a||e.defaultPrevented||e.metaKey||e.ctrlKey||e.shiftKey||e.button||a.target||a.hasAttribute('data-enquire')||a.hasAttribute('data-enqopen')||a.hasAttribute('data-wa')||a.hasAttribute('data-map')||a.hasAttribute('download'))return;
  var u=new URL(a.href,location.href);if(u.origin!==location.origin||u.protocol==='mailto:'||u.protocol==='tel:')return;
  if(u.pathname===location.pathname&&u.hash)return;if(u.href===location.href)return;
  e.preventDefault();r.classList.add('go');setTimeout(function(){location.href=u.href},320)})}
/* headlines rise word by word; section lines draw as they enter */
var io=W.IntersectionObserver&&new IntersectionObserver(function(es){es.forEach(function(x){if(x.isIntersecting){x.target.classList.add('in');io.unobserve(x.target)}})},{threshold:.35});
$$('.hero h1,.ph h1,main h2:not(.sr),.band blockquote').forEach(function(el){
 if(!rm&&!el.querySelector('a,svg,img')){var t=el.textContent.trim().split(/\s+/);if(el.tagName!=='BLOCKQUOTE')el.setAttribute('aria-label',t.join(' '));el.textContent='';
  t.forEach(function(w,i){var s=d.createElement('span'),q=d.createElement('i');s.className='hw';s.setAttribute('aria-hidden','true');q.textContent=w;q.style.setProperty('--i',i);s.appendChild(q);el.appendChild(s);el.appendChild(d.createTextNode(' '))})}
 if(io)io.observe(el);else el.classList.add('in')});
/* scroll-linked: hero drift, image parallax, services line */
var hero=$('.hero'),sv=$('.svcs'),gal=$('#gal'),ims=$$('.im img'),slides=$$('.slide img'),tick=false;
function frame(){tick=false;if(rm)return;var y=W.scrollY,vh=W.innerHeight;
 if(hero&&y<vh*1.2)hero.style.setProperty('--sy',y);
 ims.forEach(function(im){var b=im.parentNode.getBoundingClientRect();if(b.bottom<-50||b.top>vh+50)return;im.style.setProperty('--py',(((b.top+b.height/2-vh/2)/vh)*-26)+'px')});
 if(sv){var b=sv.getBoundingClientRect();sv.style.setProperty('--sp',cl((vh*.72-b.top)/b.height,0,1))}}
function req(){if(!tick){tick=true;requestAnimationFrame(frame)}}
W.addEventListener('scroll',req,{passive:true});W.addEventListener('resize',req);req();
function shift(){var vw=W.innerWidth;slides.forEach(function(im){var b=im.parentNode.getBoundingClientRect();im.style.setProperty('--px',(((b.left+b.width/2-vw/2)/vw)*-60)+'px')})}
if(gal&&!rm){gal.addEventListener('scroll',function(){requestAnimationFrame(shift)},{passive:true});shift()}
/* pointer label: a soft "View" disc follows the mouse over large project images */
if(!rm&&W.matchMedia('(pointer:fine)').matches){
 var cu=d.createElement('div');cu.className='cur';cu.setAttribute('aria-hidden','true');cu.textContent='View';d.body.appendChild(cu);
 var tx=0,ty=0,cx=0,cy=0,run=false,over='a.slide:not(.more),a.card .im,a.nextp';
 var loop=function(){cx+=(tx-cx)*.2;cy+=(ty-cy)*.2;cu.style.setProperty('--cx',cx.toFixed(1)+'px');cu.style.setProperty('--cy',cy.toFixed(1)+'px');
  if(Math.abs(tx-cx)>.3||Math.abs(ty-cy)>.3)requestAnimationFrame(loop);else run=false};
 d.addEventListener('pointermove',function(e){tx=e.clientX;ty=e.clientY;if(!run){run=true;requestAnimationFrame(loop)}
  var on=!!(e.target.closest&&e.target.closest(over))&&!(gal&&gal.classList.contains('drag'));cu.classList.toggle('on',on)},{passive:true});
 d.addEventListener('pointerleave',function(){cu.classList.remove('on')});
 W.addEventListener('blur',function(){cu.classList.remove('on')})}
/* pointer: hero follows the mouse; gallery drags */
if(!rm&&W.matchMedia('(pointer:fine)').matches){
 /* hero mouse-parallax disabled: updating --mx/--my on every pointermove caused paint jank on the mark */
 if(gal){var dn=false,sx=0,sl=0,mv=0;
  gal.addEventListener('pointerdown',function(e){if(e.button)return;dn=true;mv=0;sx=e.clientX;sl=gal.scrollLeft});
  W.addEventListener('pointermove',function(e){if(!dn)return;var dx=e.clientX-sx;mv=Math.max(mv,Math.abs(dx));if(mv>6)gal.classList.add('drag');gal.scrollLeft=sl-dx});
  W.addEventListener('pointerup',function(e){if(!dn)return;dn=false;var dx=e.clientX-sx,sl2=$$('.slide',gal),st=sl2.length>1?sl2[1].offsetLeft-sl2[0].offsetLeft:gal.clientWidth;gal.classList.remove('drag');if(Math.abs(dx)>50&&sl2.length)gal.scrollTo({left:Math.max(0,sl+(dx<0?st:-st)),behavior:'smooth'})});
  gal.addEventListener('click',function(e){if(mv>6){e.preventDefault();e.stopPropagation()}},true);
  gal.addEventListener('dragstart',function(e){e.preventDefault()})}}
})();

/* ================= motion v3: progress line, smart header, staggered reveal, image fade ================= */
(function(){
var d=document,r=d.documentElement,W=window,$$=function(s,x){return[].slice.call((x||d).querySelectorAll(s))};
var rm=r.classList.contains('rmx');
/* images ease in once they have loaded (cached ones are already complete and stay still) */
$$('img').forEach(function(i){if(!i.complete)i.addEventListener('load',function(){i.classList.add('ld')},{once:true})});
if(rm)return;
/* thin progress line + header that tucks away on the way down */
var bar=d.createElement('div');bar.className='prog';bar.setAttribute('aria-hidden','true');d.body.appendChild(bar);
var hd=d.querySelector('header.top'),nv=d.getElementById('nav'),ly=W.scrollY,tk=false;
function pos(){tk=false;var y=W.scrollY,m=r.scrollHeight-W.innerHeight;bar.style.setProperty('--p',m>0?Math.min(1,y/m).toFixed(4):'0');
 if(hd){var busy=(nv&&nv.classList.contains('open'))||hd.contains(d.activeElement)||r.classList.contains('lock')||r.classList.contains('nav-open');
  if(y<200||y<ly-4||busy)hd.classList.remove('hid');else if(y>ly+6)hd.classList.add('hid')}
 ly=y}
function ask(){if(!tk){tk=true;requestAnimationFrame(pos)}}
W.addEventListener('scroll',ask,{passive:true});W.addEventListener('resize',ask);
if(hd)hd.addEventListener('focusin',function(){hd.classList.remove('hid')});pos();
/* staggered reveal */
var q='.card,.svc,.person,.place,.client,.fact,.tl li,.creds>div,.tb,.cd li,.prose>*,.sectors,.band .actions,.band cite,.sheet,.fig,.pn,.bar2,.cta .lead,.sec .lead,.sh,.ph .crumb,.ph .lead,.band .lead,footer .fg>div,footer .fl';
var els=$$(q).filter(function(e){return !e.closest('.hero')&&!e.closest('dialog')&&!e.closest('.gal')&&!e.querySelector('.rv')});
var kids=[];
els.forEach(function(e){e.classList.remove('reveal');e.classList.add('rv');
 if(e.classList.contains('sheet'))e.classList.add('rv-wipe');
 var p=e.parentNode,n=p.__rvn||0;p.__rvn=n+1;e.style.setProperty('--rd',(Math.min(n,6)*0.09).toFixed(2)+'s');kids.push(e)});
var pl=$$('.ph .lead')[0];if(pl)pl.style.setProperty('--rd','.45s');
var io=W.IntersectionObserver&&new IntersectionObserver(function(es){es.forEach(function(x){if(x.isIntersecting){x.target.classList.add('vis');io.unobserve(x.target)}})},{threshold:.1,rootMargin:'0px 0px -6% 0px'});
kids.forEach(function(e){if(io)io.observe(e);else e.classList.add('vis')});
/* safety net: anything that is on screen but never fired (rare browser quirks) is shown after 2.5 s */
setTimeout(function(){kids.forEach(function(e){if(!e.classList.contains('vis')){var b=e.getBoundingClientRect();if(b.top<W.innerHeight&&b.bottom>0)e.classList.add('vis')}})},2500);
/* project filter: cards fade up in turn when the list changes */
var gr=d.getElementById('vGrid');
if(gr)$$('.chip[data-f]').forEach(function(c){c.addEventListener('click',function(){
 var k=0;$$('.card',gr).forEach(function(x){if(!x.hidden){x.style.setProperty('--k',Math.min(k++,8));x.classList.add('vis')}});
 gr.classList.remove('flt');void gr.offsetWidth;gr.classList.add('flt');setTimeout(function(){gr.classList.remove('flt')},1100)})});
})();


/* ---------- external link openers (kept out of HTML for the security policy) ---------- */
document.addEventListener('click',function(e){
  var wa=e.target.closest&&e.target.closest('[data-wa]');
  if(wa){var h=wa.getAttribute('href')||'';
   if(h.indexOf('https://wa.me/')===0)return; /* a real link needs no script */
   e.preventDefault();var u=wa.getAttribute('data-wa');if(u)window.open(u,'_blank','noopener');return}
  var mp=e.target.closest&&e.target.closest('[data-map]');
  if(mp){e.preventDefault();var m=mp.getAttribute('data-map');if(m)window.open(m,'_blank','noopener');return}
});
document.addEventListener('keydown',function(e){if(e.key!=='Enter'&&e.key!==' ')return;var t=e.target.closest&&e.target.closest('[data-map],[data-wa]');if(!t)return;e.preventDefault();var u=t.getAttribute('data-map')||t.getAttribute('data-wa');if(u)window.open(u,'_blank','noopener')});

/* ================= v6 eye-catching touches ================= */
(function(){
var d=document,r=d.documentElement,W=window,$=function(s,x){return (x||d).querySelector(s)},$$=function(s,x){return [].slice.call((x||d).querySelectorAll(s))};
var rm=r.classList.contains('rmx');
var fine=!!(W.matchMedia&&W.matchMedia('(pointer:fine)').matches);

/* cursor-following spotlight on the hero */
if(!rm&&fine){
 var hero=$('.hero');
 if(hero){
  var spot=d.createElement('div');spot.className='hero-spot';spot.setAttribute('aria-hidden','true');hero.appendChild(spot);
  var tx=50,ty=50,sx=50,sy=50,run=false,rc=hero.getBoundingClientRect();
  function refresh(){rc=hero.getBoundingClientRect()} 
  W.addEventListener('resize',refresh,{passive:true});
  function loop(){sx+=(tx-sx)*.12;sy+=(ty-sy)*.12;hero.style.setProperty('--spot-x',sx.toFixed(1)+'%');hero.style.setProperty('--spot-y',sy.toFixed(1)+'%');
   if(Math.abs(tx-sx)>.15||Math.abs(ty-sy)>.15)requestAnimationFrame(loop);else run=false}
  hero.addEventListener('pointermove',function(e){tx=((e.clientX-rc.left)/rc.width*100);ty=((e.clientY-rc.top)/rc.height*100);if(!run){run=true;requestAnimationFrame(loop)}},{passive:true});
  hero.addEventListener('pointerleave',function(){tx=50;ty=50;if(!run){run=true;requestAnimationFrame(loop)}});
 }
}

/* magnetic primary buttons */
if(!rm&&fine){
 $$('a.btn:not(.out),button.btn:not(.out)').forEach(function(btn){
  var rc=btn.getBoundingClientRect();
  function refresh(){rc=btn.getBoundingClientRect()} 
  W.addEventListener('resize',refresh,{passive:true});
  btn.addEventListener('pointerenter',refresh,{passive:true});
  btn.addEventListener('pointermove',function(e){var x=e.clientX-(rc.left+rc.width/2);var y=e.clientY-(rc.top+rc.height/2);var dist=Math.hypot(x,y);var radius=Math.max(rc.width,rc.height)*1.15;
   if(dist<radius){var f=1-dist/radius;btn.style.setProperty('--mag-x',(x*0.26*f).toFixed(1)+'px');btn.style.setProperty('--mag-y',(y*0.26*f).toFixed(1)+'px')}
  },{passive:true});
  btn.addEventListener('pointerleave',function(){btn.style.setProperty('--mag-x','0px');btn.style.setProperty('--mag-y','0px')});
 });
}

/* subtle animated stat counters in the facts bar */
(function(){
 var bs=$$('.fact b');
 bs.forEach(function(b){
  var m=b.textContent.trim().match(/^(\d+)(.*)$/);
  if(!m)return;
  var target=parseInt(m[1],10);
  if(!isFinite(target)||target>200||target<2)return;
  b.dataset.countTarget=String(target);
  b.dataset.countSuffix=m[2];
  if(rm){b.textContent=target+m[2];return}
  b.textContent='0'+m[2];
 });
 if(rm)return;
 var cio=W.IntersectionObserver&&new IntersectionObserver(function(es){es.forEach(function(x){
  if(!x.isIntersecting)return;var el=x.target;var target=parseInt(el.dataset.countTarget,10);var suffix=el.dataset.countSuffix||'';var start=performance.now();var dur=1300;
  function step(now){var p=Math.min((now-start)/dur,1);var eased=1-Math.pow(1-p,3);el.textContent=Math.round(eased*target)+suffix;if(p<1)requestAnimationFrame(step)}
  requestAnimationFrame(step);cio.unobserve(el);
 })},{threshold:.45});
 $$('.fact b[data-count-target]').forEach(function(b){if(cio)cio.observe(b);else b.textContent=b.dataset.countTarget+b.dataset.countSuffix})
})();
})();

/* ================= v7: portfolio filters, scoping-call picker, back to top ================= */
(function(){
var d=document,W=window,$=function(s,x){return (x||d).querySelector(s)},$$=function(s,x){return [].slice.call((x||d).querySelectorAll(s))};

/* back to top */
var tt=$('#toTop');
if(tt){var up=function(){tt.classList.toggle('on',W.scrollY>600)};up();W.addEventListener('scroll',up,{passive:true});
 tt.addEventListener('click',function(){var soft=!(W.matchMedia&&W.matchMedia('(prefers-reduced-motion:reduce)').matches);W.scrollTo({top:0,behavior:soft?'smooth':'auto'})})}

/* scoping call: preferred day and time, sent by WhatsApp or email */
var bk=$('#book');
if(bk){
 var bf=$('#bookForm'),bmsg=$('#bookMsg'),F=function(n){return bf&&bf.elements[n]},V=function(n){return (F(n)&&F(n).value||'').trim()};
 var say=function(t,err){if(!bmsg)return;bmsg.textContent=t||'';bmsg.className='msg'+(err?' err':'')};
 var closeB=function(){if(typeof bk.close==='function')bk.close();else bk.removeAttribute('open');d.documentElement.classList.remove('lock')};
 var openB=function(){var nm=$('#nav');if(nm)nm.classList.remove('open');if(typeof W.otiMemFill==='function')W.otiMemFill(bk);if(typeof bk.showModal==='function'){if(!bk.open)bk.showModal()}else bk.setAttribute('open','');d.documentElement.classList.add('lock');setTimeout(function(){if(F('name'))F('name').focus()},30)};
 $$('[data-book]').forEach(function(b){b.addEventListener('click',function(e){e.preventDefault();openB()})});
 bk.addEventListener('close',function(){d.documentElement.classList.remove('lock')});
 bk.addEventListener('click',function(e){if(e.target===bk)closeB()});
 var bx=$('#bookX');if(bx)bx.addEventListener('click',closeB);
 if(bf){
  var text=function(){return ['Scoping call request','','Name: '+V('name'),'Phone: '+V('phone'),'Preferred day: '+(V('day')||'not given'),'Preferred time: '+V('time')].join('\n')};
  var valid=function(){var ok=true;
   F('name').setCustomValidity(V('name')?'':'Please tell us your name.');if(!F('name').checkValidity())ok=false;
   F('day').setCustomValidity(V('day')?'':'Please pick a day.');if(!F('day').checkValidity())ok=false;
   if(!ok)bf.reportValidity();return ok};
  bf.addEventListener('input',function(){F('name').setCustomValidity('');F('day').setCustomValidity('')});
  $$('[data-booknow]',bk).forEach(function(b){b.addEventListener('click',function(){
   if(!valid())return;var t=text(),w=b.getAttribute('data-booknow');
   if(w==='wa'){var n=(bk.getAttribute('data-wa-num')||'').replace(/[^\d]/g,'');
    if(!n){say('WhatsApp is not set up yet. Please send the request by email.',true);return}
    W.open('https://wa.me/'+n+'?text='+encodeURIComponent(t),'_blank','noopener');say('WhatsApp is opening. Press send there to finish.')}
   else{location.href='mailto:'+bk.getAttribute('data-email')+'?subject='+encodeURIComponent('Scoping call request')+'&body='+encodeURIComponent(t);say('Your email app is opening. Press send there to finish.')}})});
 }
}

/* portfolio: type, location, status and year, with sort and a shareable address */
var grid=$('#vGrid');
if(grid){
 var list=$('#vList'),cards=$$('.card',grid),rows=list?$$('.row',list):[];
 var chipRow=$$('.chip[data-f]'),place=$('#fPlace'),status=$('#fStatus'),year=$('#fYear'),sort=$('#fSort');
 var count=$('#count'),empty=$('#empty'),reset=$('#fReset'),note=$('#fNote');
 var T=function(){var c=chipRow.filter(function(x){return x.classList.contains('on')})[0];return c?c.getAttribute('data-f'):'all'};
 var S=function(){return {t:T(),p:place?place.value:'',s:status?status.value:'',y:year?year.value:'',o:sort?sort.value:'new'}};
 var ok=function(el,t){return (t.t==='all'||el.getAttribute('data-t')===t.t)&&(!t.p||el.getAttribute('data-p')===t.p.toLowerCase())&&(!t.s||el.getAttribute('data-s')===t.s)&&(!t.y||el.getAttribute('data-y')===t.y)};
 var key=function(c){var y=c.getAttribute('data-y');return y?parseInt(y,10):9999};
 var title=function(c){return c.getAttribute('data-title')||''};
 var order=function(a,b,t){if(t.o==='az')return title(a)<title(b)?-1:1;return t.o==='old'?key(a)-key(b):key(b)-key(a)};
 var apply=function(push){var t=S(),n=0;
  cards.forEach(function(c){var v=ok(c,t);c.hidden=!v;if(v)n++});
  rows.forEach(function(r){r.hidden=!ok(r,t)});
  if(count)count.textContent='Showing '+n+' of '+cards.length+' projects';
  if(empty)empty.hidden=n>0;
  if(note){var w=[];if(t.t!=='all')w.push(t.t);if(t.p)w.push(t.p);if(t.s)w.push(t.s==='current'?'in progress':'completed');if(t.y)w.push(t.y);note.textContent=w.length?'Showing '+w.join(', '):''}
  cards.slice().sort(function(a,b){return order(a,b,t)}).forEach(function(c){grid.appendChild(c)});
  if(list)rows.slice().sort(function(a,b){return order(a,b,t)}).forEach(function(r){list.appendChild(r)});
  if(push){var q=new URLSearchParams();
   if(t.t!=='all')q.set('type',t.t);if(t.p)q.set('place',t.p);if(t.s)q.set('status',t.s);if(t.y)q.set('year',t.y);if(t.o!=='new')q.set('sort',t.o);
   var qs=q.toString();history.replaceState(null,'',location.pathname+(qs?'?'+qs:''))}};
 var read=function(){var q=new URLSearchParams(location.search);
  var tp=q.get('type');if(tp)chipRow.forEach(function(c){var on=c.getAttribute('data-f')===tp;c.classList.toggle('on',on);c.setAttribute('aria-pressed',String(on))});
  if(place&&q.get('place'))place.value=q.get('place');
  if(status&&q.get('status'))status.value=q.get('status');
  if(year&&q.get('year'))year.value=q.get('year');
  if(sort&&q.get('sort'))sort.value=q.get('sort')};
 chipRow.forEach(function(c){c.addEventListener('click',function(){chipRow.forEach(function(x){var on=x===c;x.classList.toggle('on',on);x.setAttribute('aria-pressed',String(on))});apply(1)})});
 [place,status,year,sort].forEach(function(s){if(s)s.addEventListener('change',function(){apply(1)})});
 if(reset)reset.addEventListener('click',function(){chipRow.forEach(function(c){var on=c.getAttribute('data-f')==='all';c.classList.toggle('on',on);c.setAttribute('aria-pressed',String(on))});[place,status,year].forEach(function(s){if(s)s.value=''});if(sort)sort.value='new';apply(1)});
 read();apply(0);
}
})();

/* ================= v8: themes, low bandwidth, enquiry forms, brief builder, pins ================= */
(function(){
var d=document,r=d.documentElement,W=window,$=function(s,x){return (x||d).querySelector(s)},$$=function(s,x){return [].slice.call((x||d).querySelectorAll(s))};
var q=encodeURIComponent;
function store(k,v){try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v);return v}catch(e){return null}}
function copy(t,ok,bad){var fb=function(){var a=d.createElement('textarea');a.value=t;a.className='sr';d.body.appendChild(a);a.select();var x=false;try{x=d.execCommand('copy')}catch(e){}a.remove();x?ok():bad()};
 if(navigator.clipboard&&W.isSecureContext){navigator.clipboard.writeText(t).then(ok,fb)}else fb()}

/* ---- theme: system by default, manual choice remembered ---- */
var mq=W.matchMedia?matchMedia('(prefers-color-scheme:dark)'):null,tb=$('#themeBtn');
function isDark(){var t=r.getAttribute('data-theme');return t?t==='dark':!!(mq&&mq.matches)}
function paintTheme(){if(!tb)return;var dk=isDark();tb.setAttribute('aria-pressed',String(dk));tb.textContent=dk?'Light theme':'Dark theme'}
var savedTheme=store('oti-theme');
if(savedTheme==='dark'||savedTheme==='light')r.setAttribute('data-theme',savedTheme);
else if(mq)r.setAttribute('data-theme',mq.matches?'dark':'light');
paintTheme();
if(mq&&mq.addEventListener)mq.addEventListener('change',function(){if(!store('oti-theme')){r.setAttribute('data-theme',mq.matches?'dark':'light');paintTheme()}});
if(mq&&mq.addEventListener)mq.addEventListener('change',paintTheme);
if(tb)tb.addEventListener('click',function(){var next=isDark()?'light':'dark';r.setAttribute('data-theme',next);store('oti-theme',next);paintTheme()});

/* ---- low bandwidth: smaller images, no drawing animation; remembered ---- */
var lbBtn=$('#lbBtn'),lbOn=store('oti-lb')==='1'||(!store('oti-lb')&&W.matchMedia&&W.matchMedia('(prefers-reduced-data: reduce)').matches);
function applyLB(on){
 r.classList.toggle('lb',on);
 if(lbBtn)lbBtn.setAttribute('aria-pressed',String(on));
 $$('img[data-small]').forEach(function(i){
  if(on){if(!i.getAttribute('data-fullsrc')){i.setAttribute('data-fullsrc',i.getAttribute('src'));i.setAttribute('data-fullset',i.getAttribute('srcset')||'')}
   i.removeAttribute('srcset');i.setAttribute('src',i.getAttribute('data-small'))}
  else if(i.getAttribute('data-fullsrc')){var fs=i.getAttribute('data-fullset');if(fs)i.setAttribute('srcset',fs);i.setAttribute('src',i.getAttribute('data-fullsrc'));i.removeAttribute('data-fullsrc');i.removeAttribute('data-fullset')}
 });
}
applyLB(lbOn);
if(lbBtn)lbBtn.addEventListener('click',function(){lbOn=!lbOn;store('oti-lb',lbOn?'1':'0');applyLB(lbOn)});

/* ---- years in practice, computed from the founding date (static text is the fallback) ---- */
$$('[data-since]').forEach(function(b){var y=parseInt(b.getAttribute('data-since'),10),n=new Date().getFullYear()-y;if(y&&n>0)b.textContent=n+' years'});

/* ---- hotspot pins: notes from the project data file only ---- */
var pn=$('.pin-note');
$$('.pins .pin').forEach(function(g){
 var show=function(){if(pn)pn.textContent=g.getAttribute('data-note')||''};
 g.addEventListener('click',show);g.addEventListener('focus',show);
 g.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();show()}});
});

/* ---- one in-memory contact store: name and phone are typed once per visit ---- */
var mem={name:'',phone:''};
function memFill(root){
 if(!root)return;
 var n=root.querySelector('input[name=name][type=text]'),p=root.querySelector('input[name=phone]');
 if(n&&!n.value&&mem.name)n.value=mem.name;
 if(p&&!p.value&&mem.phone)p.value=mem.phone;
}
W.otiMemFill=memFill;
d.addEventListener('input',function(e){var el=e.target;
 if(!el||!el.name)return;
 if(el.name==='name'&&el.type==='text')mem.name=el.value.trim();
 if(el.name==='phone')mem.phone=el.value.trim();
});

/* ---- dialogs: focus trap, Esc, scroll lock, return focus ---- */
var lastFocus=null;
function focusables(dl){return $$('a[href],button:not([disabled]),input:not([type=hidden]),select,textarea,[tabindex]:not([tabindex="-1"])',dl).filter(function(el){return el.offsetParent!==null||el===d.activeElement})}
function openModal(dl,first){
 if(!dl)return;lastFocus=d.activeElement;memFill(dl);
 if(typeof dl.showModal==='function'){if(!dl.open)dl.showModal()}else dl.setAttribute('open','');
 r.classList.add('lock');
 setTimeout(function(){var f=first||focusables(dl)[0];if(f)f.focus()},40);
}
function closeModal(dl){if(!dl)return;if(typeof dl.close==='function'){if(dl.open)dl.close()}else dl.removeAttribute('open');r.classList.remove('lock');if(lastFocus&&lastFocus.focus)lastFocus.focus()}
$$('dialog').forEach(function(dl){
 dl.addEventListener('click',function(e){if(e.target===dl)closeModal(dl)});
 dl.addEventListener('keydown',function(e){
  if(e.key==='Escape'){e.preventDefault();closeModal(dl);return}
  if(e.key!=='Tab')return;
  var f=focusables(dl);if(!f.length)return;var a=f[0],b=f[f.length-1];
  if(e.shiftKey&&d.activeElement===a){e.preventDefault();b.focus()}
  else if(!e.shiftKey&&d.activeElement===b){e.preventDefault();a.focus()}
 });
});

/* ---- enquiry form: dialog and contact page share one handler ---- */
function enqText(f){
 var v=function(n){var el=f.elements[n];return el?(el.type==='checkbox'?(el.checked?'yes':'no'):(el.value||'').trim()):''};
 var L=['Hello Oti Architects,'];var add=function(k,val){if(val)L.push(k+': '+val)};
 add('My name',v('name'));add('Phone',v('phone'));add('Email',v('email'));
 add('Project type',v('type'));add('Location',v('location'));add('Budget range',v('budget'));
 add('Target start',v('start'));
 if(v('details'))L.push('','About the project:',v('details'));
 add('How I heard about you',v('source'));
 L.push('','Consent to reply: '+v('consent'));
 return L.join('\r\n');
}
function enqSubject(f){var n=f.elements.name;return 'Project enquiry'+(n&&n.value.trim()?' from '+n.value.trim():'')}
function bindEnq(f){
 if(!f||f.getAttribute('data-bound'))return;f.setAttribute('data-bound','1');
 var email=f.getAttribute('data-email'),ep=f.getAttribute('data-endpoint'),key=f.getAttribute('data-key');
 var waNum=(f.getAttribute('data-wa')||'').replace(/[^0-9]/g,'');
 var msg=$('#'+f.id.replace('Form','Msg'),f.parentNode)||$('.msg',f);
 var say=function(t,err){if(!msg)return;msg.textContent=t||'';msg.className='msg'+(err?' err':'')};
 var V=function(n){var el=f.elements[n];return el?(el.type==='checkbox'?el.checked:(el.value||'').trim()):''};
 function check(){
  var errs=[];
  if(!V('name'))errs.push('your name');
  if(!V('phone')&&!V('email'))errs.push('a phone number or an email address');
  if(!V('details'))errs.push('a few words about the project');
  if(f.elements.consent&&!f.elements.consent.checked)errs.push('your consent to reply');
  say(errs.length?'Please add '+errs.join(', ')+'.':'',errs.length>0);
  var first=f.elements[errs.length&&!V('name')?'name':(V('phone')||V('email')?(V('details')?'consent':'details'):'phone')];
  if(errs.length&&first&&first.focus)first.focus();
  return !errs.length;
 }
 $$('[data-way]',f).forEach(function(b){b.addEventListener('click',function(){
  if(!check())return;var w=b.getAttribute('data-way'),su=enqSubject(f),bd=enqText(f);
  if(w==='wa'){if(!waNum){say('WhatsApp is not set up on this copy of the site. Please use email.',true);return}
   W.open('https://wa.me/'+waNum+'?text='+q(bd),'_blank','noopener');say('WhatsApp is opening. Press send there to finish.')}
  else if(w==='gmail'){W.open('https://mail.google.com/mail/?view=cm&fs=1&to='+q(email)+'&su='+q(su)+'&body='+q(bd),'_blank','noopener');say('Gmail is opening in a new tab. Press Send there to finish.')}
  else if(w==='outlook'){W.open('https://outlook.office.com/mail/deeplink/compose?to='+q(email)+'&subject='+q(su)+'&body='+q(bd),'_blank','noopener');say('Outlook is opening in a new tab. Press Send there to finish.')}
  else if(w==='app'){location.href='mailto:'+email+'?subject='+q(su)+'&body='+q(bd);say('Your email app is opening. Press send there to finish.')}
  else{copy('To: '+email+'\r\nSubject: '+su+'\r\n\r\n'+bd,function(){say('Copied. Paste it into an email to '+email+'.')},function(){say('Copy was blocked. Please email '+email+' directly.',true)})}
 })});
 f.addEventListener('submit',function(e){
  e.preventDefault();if(!check())return;
  if(!ep){say('Choose a send method below: WhatsApp, Gmail, Outlook, your email app, or copy.',true);return}
  if(f.elements.website&&f.elements.website.value){done();return}
  var btn=$('button[type=submit]',f);if(btn)btn.disabled=true;say('Sending...');
  var data={name:V('name'),phone:V('phone'),email:V('email'),project_type:V('type'),location:V('location'),budget:V('budget'),start:V('start'),source:V('source'),message:V('details'),consent:V('consent'),subject:enqSubject(f)};
  if(key)data.access_key=key;
  fetch(ep,{method:'POST',headers:{'Content-Type':'application/json','Accept':'application/json'},body:JSON.stringify(data)})
   .then(function(res){return res.json().catch(function(){return {}}).then(function(j){if(res.ok&&j.success!==false&&j.ok!==false)done();else throw 0})})
   .catch(function(){if(btn)btn.disabled=false;say('We could not send this just now. Please use WhatsApp or email, or call us.',true)});
 });
 function done(){var body=$('#'+f.id.replace('Form','Body'));var doneEl=$('#'+f.id.replace('Form','Done'));
  if(body)body.hidden=true;if(doneEl)doneEl.hidden=false;say('')}
 var again=$('[data-enq-again]',f.parentNode)||$('[data-enq-again]',f);
 if(again)again.addEventListener('click',function(){var body=$('#'+f.id.replace('Form','Body'));var doneEl=$('#'+f.id.replace('Form','Done'));
  if(body)body.hidden=false;if(doneEl)doneEl.hidden=true;f.reset();var n=f.elements.name;if(n)n.focus();say('')});
}
$$('form[data-enq]').forEach(bindEnq);

/* open the dialog from any Start a project link, unless this page shows the full form */
var enqDlg=$('#enq');
d.addEventListener('click',function(e){
 var a=e.target.closest&&e.target.closest('a[data-enqopen]');
 if(!a||!enqDlg||e.metaKey||e.ctrlKey||e.shiftKey||e.button)return;
 var here=a.getAttribute('href')||'';
 if($('#cForm'))return;
 if(here.indexOf('mailto:')===0)e.preventDefault();
 if(here.indexOf('#enquire')<0&&here.indexOf('mailto:')!==0&&here.indexOf('contact.html')<0)return;
 e.preventDefault();openModal(enqDlg,$('#q-name',enqDlg));
});
if(enqDlg){var x=$('#enqX',enqDlg);if(x)x.addEventListener('click',function(){closeModal(enqDlg)});}
if(location.hash==='#enquire'&&!$('#cForm')&&enqDlg)setTimeout(function(){openModal(enqDlg,$('#q-name',enqDlg))},60);

/* copy buttons outside the dead legacy block */
$$('[data-copy]').forEach(function(btn){btn.addEventListener('click',function(){
 var t=btn.getAttribute('data-copy');copy(t,function(){btn.textContent='Copied'},function(){btn.textContent='Select and copy'});setTimeout(function(){btn.textContent='Copy address'},2500)})});

/* ---- brief builder: five steps, one printable page ---- */
var bf=$('#briefForm');
if(bf){
 var out=$('#briefOut'),bmsg=$('#briefMsg'),sayB=function(t,err){if(!bmsg)return;bmsg.textContent=t||'';bmsg.className='msg'+(err?' err':'')};
 var fields=$$('fieldset',bf),prog=$('#briefProg'),stepTxt=$('#briefStep'),cur=0;
 function setStep(i){cur=Math.max(0,Math.min(fields.length-1,i));if(prog)prog.value=cur+1;if(stepTxt)stepTxt.textContent='Step '+(cur+1)+' of '+fields.length}
 setStep(0);
 bf.addEventListener('focusin',function(e){var fs=e.target.closest&&e.target.closest('fieldset');var i=fields.indexOf(fs);if(i>=0)setStep(i)});
 $$('[data-bstep]',bf).forEach(function(b){b.addEventListener('click',function(){var n=b.getAttribute('data-bstep')==='next'?cur+1:cur-1;setStep(n);var fs=fields[cur];if(fs){var f=fs.querySelector('input,select,textarea,button');if(f)f.focus()}})});
 var V=function(n){var el=bf.elements[n];return el?(el.value||'').trim():''};
 function text(){
  var lines=['PROJECT BRIEF','Prepared for Oti Architects','',
   '1. What: '+(V('what')||'not given')+(V('desc')?': '+V('desc'):''),
   '2. Site: '+(V('loc')||'not given')+(V('site')?' ('+V('site')+')':''),
   '3. Size: '+(V('size')?V('size')+' m2':'not given'),
   '4. Budget: '+(V('budget')||'not given'),
   '5. Start: '+(V('start')||'not given'),'',
   'Contact: '+(V('name')||'not given')+(V('phone')?', '+V('phone'):'')];
  return lines.join('\n');
 }
 function paint(){if(out)out.textContent=text()}
 bf.addEventListener('input',paint);bf.addEventListener('change',paint);paint();
 $$('[data-brief]',bf).forEach(function(b){b.addEventListener('click',function(){
  var t=text(),w=b.getAttribute('data-brief');
  if(w==='wa'){var n=(bf.getAttribute('data-wa')||'').replace(/[^0-9]/g,'');
   if(!n){sayB('WhatsApp is not set up on this copy of the site. Please use email.',true);return}
   W.open('https://wa.me/'+n+'?text='+q(t),'_blank','noopener');sayB('WhatsApp is opening. Press send there to finish.')}
  else if(w==='email'){location.href='mailto:'+bf.getAttribute('data-email')+'?subject='+q('Project brief')+'&body='+q(t);sayB('Your email app is opening. Press send there to finish.')}
  else if(w==='clear'){bf.reset();paint();sayB('The brief is cleared. Start again when you are ready.');var f=bf.elements.what;if(f)f.focus()}
  else{copy(t,function(){sayB('Brief copied. Paste it into WhatsApp or an email.')},function(){sayB('Copy was blocked. Select the text above and copy it.',true)})}
 })});
}
/* ---------- offline shell ---------- */
if('serviceWorker' in navigator){
 window.addEventListener('load',function(){
  var sc=document.querySelector('script[src$="app.js"]');
  var base=sc?sc.getAttribute('src').replace(/assets\/js\/app\.js.*$/,''):'';
  navigator.serviceWorker.register(base+'sw.js').catch(function(){})});
}
})();

/* ================= v13: film state, climate lens, quality tier, 3D gate, sound, braced view ================= */
(function(){
var d=document,r=d.documentElement,W=window,$=function(s,x){return(x||d).querySelector(s)},$$=function(s,x){return[].slice.call((x||d).querySelectorAll(s))};
var cine=$('#cine');if(!cine)return;
function store(k,v){try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v);return v}catch(e){return null}}
var SC=d.querySelector('script[src$="app.js"]');
var BASE=SC?SC.getAttribute('src').replace(/assets\/js\/app\.js.*$/,''):'';
var q=encodeURIComponent;

/* ---- quality tier (Display menu) ---- */
var qSel=$('#qSel');
if(qSel){qSel.value=store('oti-quality')||'auto';
 qSel.addEventListener('change',function(){store('oti-quality',qSel.value);W.location.reload()})}

/* ---- chapter navigation and progress: plain DOM, works with or without 3D ---- */
var chapters=$$('[data-chapter]',cine),btns=$$('[data-go]',cine),pos=$('#cinePos');
var navTick=false,navLast=-1;
function filmPos(){
 var vh=W.innerHeight,mid=vh*0.5,idx=0,sub=0;
 for(var i=0;i<chapters.length;i++){
  var rr=chapters[i].getBoundingClientRect();
  if(i===0)sub=Math.max(0,Math.min(1,W.scrollY/Math.max(1,rr.height-vh*0.5)));
  if(rr.top<=mid){idx=i;if(i>0)sub=Math.max(0,Math.min(1,(mid-rr.top)/Math.max(1,rr.height)))}
 }
 return {idx:idx,sub:sub};
}
function navFrame(){
 navTick=false;var p=filmPos(),cur=p.idx;
 if(cur!==navLast){navLast=cur;
  chapters.forEach(function(c,i){c.classList.toggle('active',i===cur)});
  btns.forEach(function(b){if(b.getAttribute('data-go')===chapters[cur].id)b.setAttribute('aria-current','true');else b.removeAttribute('aria-current')});
  if(pos)pos.textContent='Chapter '+(cur+1)+' of '+chapters.length+': '+(chapters[cur].getAttribute('data-name')||'');
 }
 if(r.classList.contains('q-low')&&!r.classList.contains('rmx')){
  var img=chapters[cur].querySelector('.cine-poster');
  if(img)img.style.transform='translate3d(0,'+((p.sub-0.5)*26).toFixed(1)+'px,0) scale(1.08)';
 }
}
function navAsk(){if(!navTick){navTick=true;requestAnimationFrame(navFrame)}}
W.addEventListener('scroll',navAsk,{passive:true});W.addEventListener('resize',navAsk);
btns.forEach(function(b){b.addEventListener('click',function(){
 var t=d.getElementById(b.getAttribute('data-go'));if(!t)return;
 var soft=!(W.matchMedia&&W.matchMedia('(prefers-reduced-motion:reduce)').matches);
 t.scrollIntoView({behavior:soft?'smooth':'auto',block:'start'});
})});

/* ---- film state: one object drives the scene, the poster stills and the response panels ---- */
var S=W.otiCine={place:'pom',season:'dry',hour:12,tide:0.45,compare:false,place2:'lae',braced:false,shake:false};
var manualPlace=false,manualSeason=false,CL=null;
try{CL=JSON.parse($('#climateData').textContent)}catch(e){}
function emit(){d.dispatchEvent(new CustomEvent('cine:state',{detail:S}))}
function fmtHour(v){var h=Math.floor(v),m=(v%1)?'30':'00',ap=h>=12?'pm':'am',hh=h%12;if(!hh)hh=12;return hh+':'+m+' '+ap}
function tideLabel(v){return v<0.35?'Low tide':v>0.7?'High tide':'Mid tide'}

var hourIn=$('#lensHour'),hourOut=$('#lensHourOut'),tideIn=$('#lensTide'),tideOut=$('#lensTideOut');
var cmpIn=$('#lensCompare'),p2Sel=$('#lensPlace2');

function fillResp(el,place,season){
 var pl=CL&&CL.places[place];if(!pl)return;var sn=pl.seasons[season];if(!sn)return;
 var key=place+season;if(el.getAttribute('data-k')===key)return;el.setAttribute('data-k',key);
 while(el.firstChild)el.removeChild(el.firstChild);
 var h=d.createElement('h3');h.textContent=sn.title;el.appendChild(h);
 var p=d.createElement('p');p.textContent=sn.lead;el.appendChild(p);
 var ul=d.createElement('ul');sn.response.forEach(function(x){var li=d.createElement('li');li.textContent=x;ul.appendChild(li)});el.appendChild(ul);
 var pr=d.createElement('p');pr.className='lens-promise';pr.textContent=CL.promise;el.appendChild(pr);
}

function paint(){
 $$('[data-lens-place]',cine).forEach(function(b){b.setAttribute('aria-pressed',String(b.getAttribute('data-lens-place')===S.place))});
 $$('[data-lens-season]',cine).forEach(function(b){b.setAttribute('aria-pressed',String(b.getAttribute('data-lens-season')===S.season))});
 if(hourIn)hourIn.value=String(S.hour);if(hourOut)hourOut.textContent=fmtHour(S.hour);
 if(tideIn)tideIn.value=String(Math.round(S.tide*100));if(tideOut)tideOut.textContent=tideLabel(S.tide);
 if(cmpIn)cmpIn.checked=!!S.compare;
 if(S.compare&&S.place2===S.place)S.place2=['pom','lae','daru'].filter(function(x){return x!==S.place})[0];
 if(p2Sel){p2Sel.value=S.place2;p2Sel.disabled=!S.compare}
 var cmp=S.compare&&S.place2!==S.place;
 $$('.lens-resp',cine).forEach(function(el){
  var isB=el.getAttribute('data-cmp')==='b';
  if(isB){el.hidden=!cmp;fillResp(el,S.place2,S.season)}
  else{el.hidden=false;fillResp(el,S.place,S.season)}
  var box=el.parentNode;if(box&&box.classList.contains('lens-resps'))box.classList.toggle('cmp',cmp);
 });
 $$('img.cine-poster',cine).forEach(function(img){
  var sec=img.closest('[data-chapter]');if(!sec)return;
  if(!sec.getAttribute('data-place'))return;
  var n=parseInt(sec.getAttribute('data-chapter'),10)+1;
  var u=BASE+'assets/images/posters/ch-'+n+'-'+S.place+'.webp';
  if(img.getAttribute('src')!==u)img.setAttribute('src',u);
 });
 if(sndOn&&audio){setSnd();var pr=audio.play();if(pr&&pr.catch)pr.catch(function(){})}
 emit();
}
function setPlace(pl,man){if(!CL||!CL.places[pl])return;if(man)manualPlace=true;if(S.place!==pl){S.place=pl}paint();navAsk()}
function setSeason(sn,man){if(man)manualSeason=true;if(S.season!==sn){S.season=sn}paint();navAsk()}

$$('[data-lens-place]',cine).forEach(function(b){b.addEventListener('click',function(){setPlace(b.getAttribute('data-lens-place'),true)})});
$$('[data-lens-season]',cine).forEach(function(b){b.addEventListener('click',function(){setSeason(b.getAttribute('data-lens-season'),true)})});
if(hourIn)hourIn.addEventListener('input',function(){S.hour=parseFloat(hourIn.value)||12;paint()});
if(tideIn)tideIn.addEventListener('input',function(){S.tide=(parseFloat(tideIn.value)||0)/100;paint()});
if(cmpIn)cmpIn.addEventListener('change',function(){S.compare=cmpIn.checked;paint()});
if(p2Sel)p2Sel.addEventListener('change',function(){S.place2=p2Sel.value;paint()});

/* scroll picks the place and season unless the reader has chosen by hand */
var autoTick=false;
function autoFrame(){
 autoTick=false;var p=filmPos(),ch=p.idx,sub=p.sub;
 var sec=chapters[ch],pl=sec.getAttribute('data-place'),sn=sec.getAttribute('data-season'),chg=false;
 if(pl&&!manualPlace&&S.place!==pl){S.place=pl;chg=true}
 if(!manualSeason){
  var want=sn;
  if(ch===2&&S.place==='pom'&&pl==='pom')want=sub>0.55?'wet':'dry';
  if(want&&S.season!==want){S.season=want;chg=true}
 }
 if(chg)paint();
}
W.addEventListener('scroll',function(){if(!autoTick){autoTick=true;requestAnimationFrame(autoFrame)}},{passive:true});
W.addEventListener('resize',function(){if(!autoTick){autoTick=true;requestAnimationFrame(autoFrame)}});

/* ---- braced view and the gentle ground shake: only after an explicit press ---- */
var braceBtn=$('#braceBtn'),shakeBtn=$('#shakeBtn'),shakeStop=$('#shakeStop'),braceNote=$('#braceNote');
function paintBrace(){
 if(braceBtn){braceBtn.setAttribute('aria-pressed',String(S.braced));braceBtn.textContent=S.braced?'Hide the braced view':'Show how it is braced'}
 if(shakeBtn)shakeBtn.setAttribute('aria-pressed',String(S.shake));
 if(shakeStop)shakeStop.hidden=!S.shake;
 if(braceNote)braceNote.textContent=(r.classList.contains('rmx')
  ?'Reduced motion is on. The braced view is shown as a still in the chapter poster and the text above. The ground shake is not shown. '
  :'The braced view highlights bracing, roof ties and load paths in the film. The ground shake is gentle and plays only after you press the button. ')
  +(CL&&CL.ground?CL.ground.promise:'');
}
if(braceBtn)braceBtn.addEventListener('click',function(){
 S.braced=!S.braced;if(!S.braced)S.shake=false;paintBrace();emit();
});
if(shakeBtn){
 if(r.classList.contains('rmx'))shakeBtn.disabled=true;
 shakeBtn.addEventListener('click',function(){
  if(r.classList.contains('rmx'))return;
  S.braced=true;S.shake=!S.shake;paintBrace();emit();
 });
}
if(shakeStop)shakeStop.addEventListener('click',function(){S.shake=false;paintBrace();emit()});
paintBrace();

/* ---- sound: off by default, one press to start, visible state ---- */
var sndBtn=$('#sndBtn'),audio=$('#sndAudio'),sndOn=false;
function setSnd(){if(!audio)return;var u=(audio.getAttribute('data-src')||BASE+'assets/audio/')+S.place+'.ogg';if(audio.getAttribute('src')!==u)audio.setAttribute('src',u)}
function paintSnd(){if(!sndBtn)return;sndBtn.setAttribute('aria-pressed',String(sndOn));sndBtn.textContent=sndOn?'Sound on':'Sound off'}
if(sndBtn&&audio){
 sndBtn.hidden=false;sndBtn.setAttribute('aria-label','Soundscape for the current place');
 sndBtn.addEventListener('click',function(){
  if(sndOn){audio.pause();sndOn=false;paintSnd();return}
  setSnd();sndOn=true;paintSnd();
  var pr=audio.play();if(pr&&pr.catch)pr.catch(function(){sndOn=false;paintSnd()});
 });
}

/* ---- 3D gate: loaded only on fast connections, no data saver, quality not Low; remembered ---- */
var loadBtn=$('#load3d'),modeEl=$('#cineMode'),loading=false,loaded=false;
function slowNet(){try{var c=navigator.connection||navigator.mozConnection||navigator.webkitConnection;if(!c)return false;if(c.saveData)return true;return /(^|-)2g$|^3g$/.test(c.effectiveType||'')}catch(e){return false}}
function dataSave(){try{return W.matchMedia('(prefers-reduced-data:reduce)').matches}catch(e){return false}}
function loadScene(){
 if(loading||loaded)return;loading=true;
 var sc=d.createElement('script');sc.type='module';sc.src=BASE+'assets/js/scene.js';
 sc.onload=function(){loaded=true;loading=false;if(loadBtn)loadBtn.hidden=true;
  if(modeEl)modeEl.textContent='3D tour loaded. Illustrative model, not a specific project. Use the lens in chapter 3 to change place and season.'};
 sc.onerror=function(){loading=false;if(loadBtn)loadBtn.hidden=false;
  if(modeEl)modeEl.textContent='The 3D tour could not load. The film still works as still chapters.'};
 d.head.appendChild(sc);
}
function gate(){
 if(r.classList.contains('q-low')){
  if(modeEl)modeEl.textContent='Stills only (Low quality). To load the 3D tour, choose High or Medium quality in the Display menu.';
  return;
 }
 if(r.classList.contains('rmx')){
  if(modeEl)modeEl.textContent='Reduced motion is on. The film is shown as still chapters with no movement.';
  return;
 }
 var choice=store('oti-3d'),slow=slowNet()||dataSave();
 if(choice==='on'){loadScene();return}
 if(choice==='off'||slow){
  if(loadBtn)loadBtn.hidden=false;
  if(modeEl)modeEl.textContent='The 3D tour (about 0.9 MB) is not loaded on this connection. Press the button to load it. You can also change Quality in the Display menu.';
  return;
 }
 var go=function(){W.requestAnimationFrame(function(){setTimeout(loadScene,150)})};
 if(d.readyState==='complete')go();else W.addEventListener('load',go,{once:true});
}
if(loadBtn)loadBtn.addEventListener('click',function(){store('oti-3d','on');if(modeEl)modeEl.textContent='Loading the 3D tour...';loadScene()});
gate();
paint();
navFrame();
})();
