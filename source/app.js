(function(){
var d=document,H=d.documentElement,$=function(s,r){return (r||d).querySelector(s)},$$=function(s,r){return [].slice.call((r||d).querySelectorAll(s))};
H.classList.add('js');
function storageWarning(){ $('#storage').hidden=false; }
function get(k){try{return localStorage.getItem('sg-'+k)}catch(e){storageWarning();return null}}
function set(k,v){try{localStorage.setItem('sg-'+k,v)}catch(e){storageWarning()}}
if(get('theme'))H.dataset.theme=get('theme');
if(get('fs'))H.style.setProperty('--fs',get('fs')+'px');
$('#menu').onclick=function(){H.classList.toggle('menu')};
$$('#side a').forEach(function(a){a.addEventListener('click',function(){H.classList.remove('menu')})});
$('#theme').onclick=function(){var dark=H.dataset.theme?H.dataset.theme=='dark':(window.matchMedia&&matchMedia('(prefers-color-scheme: dark)').matches);H.dataset.theme=dark?'light':'dark';set('theme',H.dataset.theme)};
$('#size').onclick=function(){var s=parseInt(getComputedStyle(H).fontSize)||17;s=s>=22?15:s+2;H.style.setProperty('--fs',s+'px');set('fs',s)};
// Keys are derived from item text, so reordering or adding rows never swaps checks.
var saved = new Set((get('items-v3') || '').split(',').filter(Boolean));
$$('#lists [data-check-id]').forEach(function(e){
 var key=e.dataset.checkId, label=e.textContent.replace('☐','').trim();
 var checked=saved.has(key), item=d.createElement('span');
 item.className='ck'; item.tabIndex=0;
 item.setAttribute('role','checkbox');
 item.setAttribute('aria-label',label);
 function update(){
   item.setAttribute('aria-checked',String(checked));
   item.textContent=checked?'☑':'☐';
 }
 function toggle(){
   checked=!checked; update();
   if(checked)saved.add(key);else saved.delete(key);
   set('items-v3', Array.from(saved).join(','));
 }
 item.onclick=toggle;
 item.onkeydown=function(e){if(e.key===' '||e.key==='Enter'){e.preventDefault();toggle()}};
 e.firstChild.nodeValue=e.firstChild.nodeValue.replace('☐','');
 e.prepend(item);update();
});
if(get('ck') && !get('items-v3'))$('#legacy').hidden=false;
// search
function norm(s){return s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[−–]/g,'-')}
var SYN={bleach:['chlorine'],chlorine:['bleach'],diarrhea:['diarrhoea'],diarrhoea:['dehydration'],ors:['rehydration'],heart:['cpr'],resuscitation:['cpr'],toilet:['latrine'],latrine:['toilet'],nuke:['nuclear'],nuclear:['fallout'],atomic:['nuclear','fallout'],radiation:['fallout'],gun:['firearms'],guns:['firearms'],weapon:['firearms'],period:['menstruation'],baby:['newborn','infant'],pregnant:['pregnancy'],labor:['labour','birth'],cow:['cattle'],chicken:['hen','hens'],kerosene:['paraffin'],gas:['petrol'],gasoline:['petrol'],torch:['headlamp'],flashlight:['torch','headlamp'],money:['finance','cash'],vet:['animals'],tylenol:['paracetamol'],acetaminophen:['paracetamol'],panadol:['paracetamol'],burana:['ibuprofen'],nurofen:['ibuprofen'],tick:['lyme'],elk:['moose'],blackout:['power'],electricity:['power','battery'],mushroom:['mushrooms'],freezing:['hypothermia','frostbite'],fit:['seizure'],convulsion:['seizure'],stroke:['stroke'],vesi:['water'],tuli:['fire'],ensiapu:['first','aid'],suoja:['shelter'],ruoka:['food'],marja:['berries'],sieni:['mushrooms'],kasvi:['plants'],elvytys:['cpr'],palovamma:['burns'],verenvuoto:['bleeding'],hypotermia:['hypothermia'],peruna:['potato'],jodi:['iodine'],punkki:['tick'],kyy:['adder']};
var IDX=null,VOC={};
function build(){IDX=$$('.sec,.sp').map(function(s){
 var sp=s.classList.contains('sp'),h=$(sp?'h3':'h2',s),c=s.cloneNode(true);if(!sp)$$('.sp',c).forEach(function(x){x.remove()});var hh=$(sp?'h3':'h2',c);if(hh)hh.remove();$$('svg,.v',c).forEach(function(x){x.remove()});
 var ch=s.closest('.ch'),t=c.textContent.replace(/\s+/g,' ').trim();
 var o={id:s.id,h:h.textContent.trim(),c:$('h1',ch).textContent.trim(),t:t,nh:norm(h.textContent+(sp?' '+($('.lat',s)||{textContent:''}).textContent:'')),nt:norm(t),nc:norm($('h1',ch).textContent),nk:norm(s.dataset.k||''),card:s.classList.contains('card')};
 (o.nh+' '+o.nt+' '+o.nk).split(/[^a-z0-9]+/).forEach(function(w){if(w.length>3)VOC[w]=(VOC[w]||0)+1});return o})}
function lev(a,b,m){if(Math.abs(a.length-b.length)>m)return 9;var p=[],i,j;for(j=0;j<=b.length;j++)p[j]=j;for(i=1;i<=a.length;i++){var q=[i];for(j=1;j<=b.length;j++)q[j]=Math.min(p[j]+1,q[j-1]+1,p[j-1]+(a[i-1]==b[j-1]?0:1));p=q}return p[b.length]}
var STOP={the:1,a:1,an:1,of:1,to:1,'in':1,'for':1,and:1,or:1,how:1,'do':1,i:1,is:1,my:1,what:1,when:1,'with':1,on:1,make:1,from:1};
function stem(w){return w.length>4?w.replace(/(ated|ation|ies|ing|ed|es|s|y)$/,''):w}
function occ(s,w){var r=new RegExp('(^|[^a-z0-9])'+w.replace(/[^a-z0-9]/g,'')+'','g'),m=s.match(r);return m?m.length:0}
// For emergencies, prioritise a hand-picked section before general word scoring.
var routes = Object.create(null);
function route(ids,words){words.split('|').forEach(function(w){routes[norm(w)]=ids.split(' ')})}
route('1-2 26-7 1-3','hätä|apu|hätänumero|emergency|112|help|sos');
route('1-5 4-4 1-3','unconscious|unconsciousness|unresponsive|not responding|no response|not breathing|no breathing|not breathing normally|no pulse|passed out|fainted|cardiac arrest|tiedoton|tajuton|tajuttomuus|ei hengitä|eloton|elvytys|sydänpysähdys|cpr|resuscitation|drowning|hukkuminen|hukkunut|cpr baby|infant cpr|baby cpr|child cpr|cpr child|aed');
route('1-4 4-3','bleeding|severe bleeding|verenvuoto|tourniquet|kiristysside');
route('1-6 4-5','choking|choking infant|infant choking|baby choking|tukehtuminen|tukehtuu|vierasesine');
route('1-7 4-11','hypothermia|hypotermia|alilämpö');
route('1-8 9-4','boil water|water treatment|safe water|juomavesi');
route('1-9 5-5','dehydration|kuivuminen|ripuli|diarrhoea|diarrhea');
route('1-10 4-14','poison|poisoning|poison control|myrkytys|myrkytyskeskus|myrkytystietokeskus|overdose|yliannostus|mushroom poisoning|sienimyrkytys|swallowed poison');
route('1-11 24-1','fallout|laskeuma|radiation|säteily');
route('1-12 24-7','chemical release|chemical spill|kemikaalionnettomuus');
route('1-13','house fire|building fire|fire|tulipalo|asuntopalo');
route('1-14','co|häkä|häkämyrkytys|carbon monoxide|carbon monoxide poisoning|co poisoning');
route('1-15 1-7 1-5','ice rescue|fell through ice|jäihin|jäihin putoaminen|cold water');
route('4-10','chest pain|chest pressure|chest pains|heart attack|rintakipu|sydänkohtaus|stroke|aivohalvaus|seizure|seizures|sezure|epilepsy|kohtaus|kouristelu|kouristus|kouristuskohtaus|anaphylaxis|anafylaksia|low blood sugar|hypoglykemia|asthma|astma|opioid overdose');
route('4-7 1-10','chemical burn|corrosive|syövyttävä|burn|burns|palovamma');
route('4-13','heat stroke|heatstroke|lämpöhalvaus');
route('4-14 1-10','snake bite|adder bite|kyy|kyykäärme|kyyn purema');
route('7-3','animal cpr|pet cpr|dog cpr|cat cpr|cpr dog|cpr cat|koiran elvytys|kissan elvytys');
function search(q){if(!IDX)build();
 var exact=q.trim().match(/^(?:§|section\s*)?(\d{1,2})\.(\d{1,2})\.?$/i);
 var key=norm(q).trim().replace(/\s+/g,' ').replace(/[?!.,]+$/,'');
 var preferred=exact?[Number(exact[1])+'-'+Number(exact[2])]:routes[key];
 if(preferred){
   return {r:preferred.map(function(id){return IDX.find(function(o){return o.id==='s'+id})}).filter(Boolean),w:[],note:''};
 }
 var ws=norm(q).split(/[^a-z0-9]+/).filter(Boolean),k=ws.filter(function(w){return !STOP[w]});if(k.length)ws=k;if(!ws.length)return {r:[],w:[],note:''};var note='';
 var terms=ws.map(function(w){var alt=[[stem(w),1]];(SYN[w]||[]).forEach(function(x){alt.push([stem(x),.5])});
  if(w.length>4&&!SYN[w]&&!IDX.some(function(o){return occ(o.nh+' '+o.nt+' '+o.nk,stem(w))})){var best=null,bd=w.length>6?3:2;Object.keys(VOC).forEach(function(v){var x=lev(w,v,2);if(x<bd||(x==bd&&best&&VOC[v]>VOC[best])){bd=x;best=v}});if(best){alt=[[stem(best),1]];note='No exact match for “'+q+'”. Suggested word: “'+best+'”.'}}
  return alt});
 var out=[],loose=false;function pass(){IDX.forEach(function(o){var sc=0,hit=0;terms.forEach(function(alt){var b=0;alt.forEach(function(a){var w=a[0],x=(occ(o.nh,w)?14:0)+(occ(o.nk,w)?9:0)+Math.min(occ(o.nt,w),6)+(occ(o.nc,w)?2:0);b=Math.max(b,x*a[1])});if(b)hit++;sc+=b});
  if(hit==terms.length||(hit&&(loose||(terms.length>2&&hit>=terms.length-1)))){if(o.card)sc+=4;if(o.id==='s27-5')sc*=.2;if(norm(q).length>4&&(o.nh+o.nt).indexOf(norm(q).trim())>=0)sc+=6;out.push([sc*(hit/terms.length),o])}})}pass();if(!out.length&&terms.length>1){loose=true;pass();if(out.length)note+=' No section has all the words. Showing the closest.'}
 out.sort(function(a,b){return b[0]-a[0]});return{r:out.slice(0,50).map(function(x){return x[1]}),w:[].concat.apply([],terms).map(function(a){return a[0]}),note:note}}
function esc(s){return s.replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function snip(o,w){var p=-1;w.some(function(x){var m=new RegExp('(^|[^a-z0-9])'+x).exec(o.nt);if(m){p=m.index;return true}});var a=Math.max(0,p-60),s=(a?'… ':'')+o.t.substr(a,190)+(o.t.length>a+190?' …':'');s=esc(s);w.forEach(function(x){if(x.length>1)s=s.replace(new RegExp('(^|[^A-Za-z0-9<>])('+x+'[a-zäö]*)','gi'),'$1<mark>$2</mark>')});return s}
var box=$('#res'),inp=$('#q'),sel=-1;
function run(){var q=inp.value.trim();if(q.length<2){box.hidden=true;return}var r=search(q);sel=-1;box.hidden=false;
 box.innerHTML='<div class="in"><p class="urgent">Emergency in Finland? Call <a href="tel:112"><strong>112</strong></a> · <a href="#s1-2">First steps</a></p><p role="status">'+(r.r.length?r.r.length+(r.r.length==50?'+':'')+' results. ':'Nothing found for “'+esc(q)+'”. Try one word, or use the <a href="#index">index</a>. ')+esc(r.note)+'</p>'+r.r.map(function(o){return '<a class="hit" href="#'+o.id+'"><b>'+esc(o.h)+'</b> <small>'+esc(o.c)+'</small><span>'+snip(o,r.w)+'</span></a>'}).join('')+'</div>';box.scrollTop=0}
var tm;inp.addEventListener('input',function(){clearTimeout(tm);tm=setTimeout(run,120)});inp.addEventListener('focus',function(){if(inp.value.length>1)run()});
box.addEventListener('click',function(e){if(e.target.closest('a'))box.hidden=true});
d.addEventListener('keydown',function(e){if(e.key=='/'&&!/INPUT|TEXTAREA/.test(d.activeElement.tagName)){e.preventDefault();inp.focus();inp.select()}
 if(box.hidden)return;var h=$$('.hit',box);if(e.key=='Escape'){box.hidden=true;inp.blur()}else if(e.key=='ArrowDown'||e.key=='ArrowUp'){e.preventDefault();if(h[sel])h[sel].classList.remove('sel');sel=Math.max(0,Math.min(h.length-1,sel+(e.key=='ArrowDown'?1:-1)));if(h[sel]){h[sel].classList.add('sel');h[sel].scrollIntoView({block:'nearest'})}}else if(e.key=='Enter'&&d.activeElement==inp){e.preventDefault();clearTimeout(tm);if(sel<0)run();h=$$('.hit',box);if(h[Math.max(sel,0)]){h[Math.max(sel,0)].click();inp.blur()}}});
window.addEventListener('hashchange',function(){box.hidden=true});
// current chapter
function cur(){var c=null;$$('section.ch').forEach(function(s){if(s.getBoundingClientRect().top<$('.bar').getBoundingClientRect().bottom+40)c=s});return c}
var tk;window.addEventListener('scroll',function(){clearTimeout(tk);tk=setTimeout(function(){var c=cur();$$('#side a.on').forEach(function(a){a.classList.remove('on')});if(c){var a=$('#side a[href="#'+c.id+'"]');if(a)a.classList.add('on')}},150)},{passive:true});
// print
window.addEventListener('afterprint',function(){d.body.classList.remove('p-ch','p-card');$$('.pr').forEach(function(x){x.classList.remove('pr')})});
if(window.ResizeObserver)new ResizeObserver(function(){
 H.style.setProperty('--hh',Math.ceil($('.bar').getBoundingClientRect().height)+'px');
}).observe($('.bar'));
var pd=$('#pd');$('#print').onclick=function(){var c=cur();$('#pc').textContent='This chapter: '+(c?$('h1',c).textContent.trim():'Start here');pd.showModal?pd.showModal():window.print()};
function pr(cls,one){return function(){pd.close();$$('.pr').forEach(function(x){x.classList.remove('pr')});var x=one&&(one=='cur'?(cur()||$('#start')):$(one));if(x)x.classList.add('pr');if(cls)d.body.classList.add(cls);$$('img[loading]').forEach(function(i){i.loading='eager'});requestAnimationFrame(function(){window.print()})}}
$('#pa').onclick=pr('');$('#pc').onclick=pr('p-ch','cur');$('#pk').onclick=pr('p-card');$('#pl').onclick=pr('p-ch','#lists');$('#px').onclick=function(){pd.close()};
})();
