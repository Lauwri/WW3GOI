(function(){
var d=document,H=d.documentElement,$=function(s,r){return (r||d).querySelector(s)},$$=function(s,r){return [].slice.call((r||d).querySelectorAll(s))};
H.classList.add('js');
function get(k){try{return localStorage.getItem('sg-'+k)}catch(e){return null}}
function set(k,v){try{localStorage.setItem('sg-'+k,v)}catch(e){}}
if(get('theme'))H.dataset.theme=get('theme');
if(get('fs'))H.style.setProperty('--fs',get('fs')+'px');
$('#menu').onclick=function(){H.classList.toggle('menu')};
$$('#side a').forEach(function(a){a.addEventListener('click',function(){H.classList.remove('menu')})});
$('#theme').onclick=function(){var dark=H.dataset.theme?H.dataset.theme=='dark':(window.matchMedia&&matchMedia('(prefers-color-scheme: dark)').matches);H.dataset.theme=dark?'light':'dark';set('theme',H.dataset.theme)};
$('#size').onclick=function(){var s=parseInt(getComputedStyle(H).fontSize)||17;s=s>=22?15:s+2;H.style.setProperty('--fs',s+'px');set('fs',s)};
// checklists
var n=0,st=(get('ck')||'').split(',');
$$('#lists td,#lists li').forEach(function(e){if(e.innerHTML.indexOf('☐')<0)return;e.innerHTML=e.innerHTML.replace(/☐/g,function(){var i=e.dataset.checkId||String(n++),on=st.indexOf(i)>=0;return '<span class="ck" role="checkbox" tabindex="0" aria-checked="'+on+'" data-i="'+i+'">'+(on?'☑':'☐')+'</span>'})});
function tog(e){var c=e.target;if(!c.classList||!c.classList.contains('ck'))return;if(e.type=='keydown'&&e.key!=' '&&e.key!='Enter')return;e.preventDefault();var on=c.getAttribute('aria-checked')!='true';c.setAttribute('aria-checked',on);c.textContent=on?'☑':'☐';set('ck',$$('.ck[aria-checked=true]').map(function(x){return x.dataset.i}).join(','))}
d.addEventListener('click',tog);d.addEventListener('keydown',tog);
// photo zoom
var z=$('#zoom');$$('.sp img').forEach(function(i){i.onclick=function(){if(!z.showModal)return;z.innerHTML='';var c=i.cloneNode();c.style.cssText='width:auto;height:auto;object-fit:contain';z.appendChild(c);var p=d.createElement('p');p.textContent=i.alt;z.appendChild(p);z.showModal()}});z.onclick=function(){z.close()};
// search
function norm(s){return s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[−–]/g,'-')}
var SYN={bleach:['chlorine'],chlorine:['bleach'],diarrhea:['diarrhoea'],diarrhoea:['dehydration'],ors:['rehydration'],heart:['cpr'],resuscitation:['cpr'],toilet:['latrine'],latrine:['toilet'],nuke:['nuclear'],nuclear:['fallout'],atomic:['nuclear','fallout'],radiation:['fallout'],gun:['firearms'],guns:['firearms'],weapon:['firearms'],period:['menstruation'],baby:['newborn','infant'],pregnant:['pregnancy'],labor:['labour','birth'],cow:['cattle'],chicken:['hen','hens'],kerosene:['paraffin'],gas:['petrol'],gasoline:['petrol'],torch:['headlamp'],flashlight:['torch','headlamp'],money:['finance','cash'],vet:['animals'],tylenol:['paracetamol'],acetaminophen:['paracetamol'],panadol:['paracetamol'],burana:['ibuprofen'],nurofen:['ibuprofen'],tick:['lyme'],elk:['moose'],blackout:['power'],electricity:['power','battery'],mushroom:['mushrooms'],freezing:['hypothermia','frostbite'],fit:['seizure'],convulsion:['seizure'],stroke:['stroke'],vesi:['water'],tuli:['fire'],ensiapu:['first','aid'],suoja:['shelter'],ruoka:['food'],marja:['berries'],sieni:['mushrooms'],kasvi:['plants'],elvytys:['cpr'],palovamma:['burns'],verenvuoto:['bleeding'],hypotermia:['hypothermia'],peruna:['potato'],jodi:['iodine'],punkki:['tick'],kyy:['adder']};
var IDX=null,VOC={};
function build(){IDX=$$('.sec,.sp').map(function(s){
 var sp=s.classList.contains('sp'),h=$(sp?'h3':'h2',s),c=s.cloneNode(true);if(!sp)$$('.sp',c).forEach(function(x){x.remove()});var hh=$(sp?'h3':'h2',c);if(hh)hh.remove();$$('svg,.v',c).forEach(function(x){x.remove()});
 var ch=s.closest('.ch'),t=c.textContent.replace(/\s+/g,' ').trim();
 var o={id:s.id,h:h.textContent.trim(),c:$('h1',ch).textContent.trim(),t:t,nh:norm(h.textContent+(sp?' '+($('.lat',s)||{textContent:''}).textContent:'')),nt:norm(t),nk:norm(s.dataset.k||''),card:s.classList.contains('card')};
 (o.nh+' '+o.nt+' '+o.nk).split(/[^a-z0-9]+/).forEach(function(w){if(w.length>3)VOC[w]=(VOC[w]||0)+1});return o})}
function lev(a,b,m){if(Math.abs(a.length-b.length)>m)return 9;var p=[],i,j;for(j=0;j<=b.length;j++)p[j]=j;for(i=1;i<=a.length;i++){var q=[i];for(j=1;j<=b.length;j++)q[j]=Math.min(p[j]+1,q[j-1]+1,p[j-1]+(a[i-1]==b[j-1]?0:1));p=q}return p[b.length]}
var STOP={the:1,a:1,an:1,of:1,to:1,'in':1,'for':1,and:1,or:1,how:1,'do':1,i:1,is:1,my:1,what:1,when:1,'with':1,on:1,make:1,from:1};
function stem(w){return w.length>4?w.replace(/(ated|ation|ies|ing|ed|es|s|y)$/,''):w}
function occ(s,w){var r=new RegExp('(^|[^a-z0-9])'+w.replace(/[^a-z0-9]/g,'')+'','g'),m=s.match(r);return m?m.length:0}
function search(q){if(!IDX)build();var ws=norm(q).split(/[^a-z0-9]+/).filter(Boolean),k=ws.filter(function(w){return !STOP[w]});if(k.length)ws=k;var note='';
 var terms=ws.map(function(w){var alt=[[stem(w),1]];(SYN[w]||[]).forEach(function(x){alt.push([stem(x),.5])});
  if(w.length>3&&!SYN[w]&&!IDX.some(function(o){return occ(o.nh+' '+o.nt+' '+o.nk,stem(w))})){var best=null,bd=w.length>6?3:2;Object.keys(VOC).forEach(function(v){var x=lev(w,v,2);if(x<bd||(x==bd&&best&&VOC[v]>VOC[best])){bd=x;best=v}});if(best){alt=[[stem(best),1]];note='Showing results for “'+best+'”.'}}
  return alt});
 var out=[],loose=false;function pass(){IDX.forEach(function(o){var sc=0,hit=0;terms.forEach(function(alt){var b=0;alt.forEach(function(a){var w=a[0],x=(occ(o.nh,w)?14:0)+(occ(o.nk,w)?9:0)+Math.min(occ(o.nt,w),6);b=Math.max(b,x*a[1])});if(b)hit++;sc+=b});
  if(hit==terms.length||(hit&&(loose||(terms.length>2&&hit>=terms.length-1)))){if(o.card)sc+=4;if(norm(q).length>4&&(o.nh+o.nt).indexOf(norm(q).trim())>=0)sc+=6;out.push([sc*(hit/terms.length),o])}})}pass();if(!out.length&&terms.length>1){loose=true;pass();if(out.length)note+=' No section has all the words. Showing the closest.'}
 out.sort(function(a,b){return b[0]-a[0]});return{r:out.slice(0,50).map(function(x){return x[1]}),w:[].concat.apply([],terms).map(function(a){return a[0]}),note:note}}
function esc(s){return s.replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function snip(o,w){var p=-1;w.some(function(x){var m=new RegExp('(^|[^a-z0-9])'+x).exec(o.nt);if(m){p=m.index;return true}});var a=Math.max(0,p-60),s=(a?'… ':'')+o.t.substr(a,190)+(o.t.length>a+190?' …':'');s=esc(s);w.forEach(function(x){if(x.length>1)s=s.replace(new RegExp('(^|[^A-Za-z0-9<>])('+x+'[a-zäö]*)','gi'),'$1<mark>$2</mark>')});return s}
var box=$('#res'),inp=$('#q'),sel=-1;
function run(){var q=inp.value.trim();if(q.length<2){box.hidden=true;return}var r=search(q);sel=-1;box.hidden=false;
 box.innerHTML='<div class="in"><p role="status">'+(r.r.length?r.r.length+(r.r.length==50?'+':'')+' results. ':'Nothing found for “'+esc(q)+'”. Try one word, or use the <a href="#index">index</a>. ')+esc(r.note)+'</p>'+r.r.map(function(o){return '<a class="hit" href="#'+o.id+'"><b>'+esc(o.h)+'</b> <small>'+esc(o.c)+'</small><span>'+snip(o,r.w)+'</span></a>'}).join('')+'</div>';box.scrollTop=0}
var tm;inp.addEventListener('input',function(){clearTimeout(tm);tm=setTimeout(run,120)});inp.addEventListener('focus',function(){if(inp.value.length>1)run()});
box.addEventListener('click',function(e){if(e.target.closest('a'))box.hidden=true});
d.addEventListener('keydown',function(e){if(e.key=='/'&&!/INPUT|TEXTAREA/.test(d.activeElement.tagName)){e.preventDefault();inp.focus();inp.select()}
 if(box.hidden)return;var h=$$('.hit',box);if(e.key=='Escape'){box.hidden=true;inp.blur()}else if(e.key=='ArrowDown'||e.key=='ArrowUp'){e.preventDefault();if(h[sel])h[sel].classList.remove('sel');sel=Math.max(0,Math.min(h.length-1,sel+(e.key=='ArrowDown'?1:-1)));if(h[sel]){h[sel].classList.add('sel');h[sel].scrollIntoView({block:'nearest'})}}else if(e.key=='Enter'&&d.activeElement==inp){e.preventDefault();clearTimeout(tm);if(sel<0)run();h=$$('.hit',box);if(h[Math.max(sel,0)]){h[Math.max(sel,0)].click();inp.blur()}}});
window.addEventListener('hashchange',function(){box.hidden=true});
// current chapter
function cur(){var c=null;$$('section.ch').forEach(function(s){if(s.getBoundingClientRect().top<120)c=s});return c}
var tk;window.addEventListener('scroll',function(){clearTimeout(tk);tk=setTimeout(function(){var c=cur();$$('#side a.on').forEach(function(a){a.classList.remove('on')});if(c){var a=$('#side a[href="#'+c.id+'"]');if(a)a.classList.add('on')}},150)},{passive:true});
// print
var pd=$('#pd');$('#print').onclick=function(){var c=cur();$('#pc').textContent='This chapter: '+(c?$('h1',c).textContent.trim():'Start here');pd.showModal?pd.showModal():window.print()};
function pr(cls,one){return function(){pd.close();$$('.pr').forEach(function(x){x.classList.remove('pr')});var x=one&&(one=='cur'?(cur()||$('#start')):$(one));if(x)x.classList.add('pr');if(cls)d.body.classList.add(cls);$$('img[loading]').forEach(function(i){i.loading='eager'});setTimeout(function(){window.print();d.body.className=''},300)}}
$('#pa').onclick=pr('');$('#pn').onclick=pr('p-nophoto');$('#pc').onclick=pr('p-ch','cur');$('#pk').onclick=pr('p-card');$('#pl').onclick=pr('p-ch','#lists');$('#px').onclick=function(){pd.close()};
})();
