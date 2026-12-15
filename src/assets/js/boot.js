/* Runs first. Marks the page as script-enabled, blocks framing (clickjacking),
   and sets the motion, bandwidth and quality classes before first paint. */
document.documentElement.className+=' js';
if(window.top!==window.self){try{window.top.location=window.self.location}catch(e){document.documentElement.hidden=true}}

try{var P=localStorage.getItem('oti-motion'),O=matchMedia('(prefers-reduced-motion:reduce)').matches;if(P==='on')document.documentElement.className+=' fm';if(P==='off'||(O&&P!=='on'))document.documentElement.className+=' rmx'}catch(e){if(matchMedia('(prefers-reduced-motion:reduce)').matches)document.documentElement.className+=' rmx'}
try{if(matchMedia('(prefers-reduced-data:reduce)').matches)document.documentElement.className+=' lb'}catch(e){}
try{if(sessionStorage.getItem('oti-intro'))document.documentElement.className+=' sk'}catch(e){}
/* quality tier: high (desktop GPU), medium (recent phones), low (older phones, data saver) */
(function(){try{
  var root=document.documentElement,q=null;
  try{q=localStorage.getItem('oti-quality')}catch(e){}
  if(q!=='high'&&q!=='medium'&&q!=='low'){
    var c=navigator.connection||navigator.mozConnection||navigator.webkitConnection;
    var save=!!(c&&c.saveData)||matchMedia('(prefers-reduced-data:reduce)').matches;
    var mem=navigator.deviceMemory||0,cores=navigator.hardwareConcurrency||0;
    var coarse=window.matchMedia&&matchMedia('(pointer:coarse)').matches;
    var few=window.matchMedia&&matchMedia('(max-width:820px)').matches;
    if(save||(coarse&&(mem<=2||cores<=4)))q='low';
    else if(coarse||few)q='medium';
    else if(mem&&mem<=2)q='medium';
    else q='high';
  }
  root.className+=' q-'+q;
}catch(e){document.documentElement.className+=' q-medium'} })();
