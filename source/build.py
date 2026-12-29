#!/usr/bin/env python3
"""Build the survival guide. Needs pandoc and `pip install weasyprint`. Run: python3 build.py OUTDIR"""
import tempfile
from lxml import html as dom
import re,glob,html,subprocess,sys,os,unicodedata
from collections import defaultdict
here=os.path.dirname(os.path.abspath(__file__));os.chdir(here);sys.path.insert(0,here)
from figs import F
out=sys.argv[1];os.makedirs(out,exist_ok=True)
from edition import EDITION, READERS, check_headings
TITLE='Without Civilisation';SUB='An offline guide to survival, health, food and rebuilding'
picks={l.split(':')[0]:l.split(':')[1].split() for l in open('picks.txt') if ':' in l}

esc=html.escape
def md(t,inline=False):
    r=subprocess.run(['pandoc','-f','markdown-auto_identifiers-smart-task_lists+pipe_tables','-t','html5','--wrap=none'],input=t,capture_output=True,text=True,check=True).stdout
    return re.sub(r'^<p>(.*)</p>\s*$',r'\1',r.strip(),flags=re.S) if inline else r
V=dict(deadly='DEADLY',poison='POISONOUS',caution='CAUTION',edible='CAUTION',useful='MATERIAL',harmless='OBSERVE',hazard='HAZARD')
LAB={'deadly':('Marks','Effect','Mix-ups'),'poison':('Marks','Effect','Mix-ups'),'hazard':('Marks','What to do','Mix-ups'),'harmless':('Marks','Note','Mix-ups')}
index=defaultdict(list);figs_used=[]
def slug(s): return re.sub(r'[^a-z0-9]+','-',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()).strip('-')
def inl(t): return re.sub(r'\*(.+?)\*',r'<em>\1</em>',re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',esc(t,quote=False)))
def species(line,loc):
    p=[x.strip() for x in line.split('|')]
    if len(p)!=7: raise ValueError(f'Invalid species entry in {loc}: {p[0]}')
    lat,en,fi,v,ident,use,mix=p[:7];sid='sp-'+slug(lat)
    lab=LAB.get(v,('Traits','Notes','Mix-ups'))
    for t in [x.strip() for x in en.split(',')]: index[t.lower() if t not in('Iceland moss','Norway spruce','Scots pine','Japanese rose','Herb Paris') else t].append((sid,loc))
    for t in [x.strip() for x in fi.split(',')]: index[t+' (Finnish)'].append((sid,loc))
    index[lat].append((sid,loc))
    b=''.join(f'<p><strong>{l}:</strong> {inl(x)}</p>' for l,x in zip(lab,(ident,use,mix)) if x)
    return f'<div class="sp" id="{sid}"><div><h3>{esc(en)} <span class="v {v}">{V[v]}</span></h3><p class="lat"><em>{esc(lat)}</em>, in Finnish <span lang="fi">{esc(fi)}</span></p>{b}</div></div>'
chapters=[]
files=sorted(glob.glob('src/[0-9]*.md'))
allsec=set()
check_headings(files)
check_keys=set()
for n,f in enumerate(files,1):
    k=len(re.findall(r'^## ',open(f).read(),flags=re.M));allsec|={f'{n}.{i}' for i in range(1,k+1)}
def refs(h):
    # Do not rewrite link titles, URLs, markup, numeric units or SVG attributes.
    parts=re.split(r'(<a\b[^>]*>.*?</a>|<svg\b.*?</svg>|<[^>]+>)',h,flags=re.S)
    return ''.join(t if i%2 else link_text(t) for i,t in enumerate(parts))

def link_text(h):
    lk=lambda m:f'<a href="#s{m.replace(".","-")}">{m}</a>' if m in allsec else m
    h=re.sub(r'(?<=\()((?:\d{1,2}\.\d{1,2})(?:, \d{1,2}\.\d{1,2})*)(?=\))',lambda m:', '.join(lk(x) for x in m[1].split(', ')),h)
    h=re.sub(r'((?:[Ss]ee|[Ss]ections?|Details:|Bite:|Removal:|dose in|sources in|the sources in|listed in|and|\(ash water|ash water) )(\d{1,2}\.\d{1,2})(?![\d%]| (?:°|m|k|l|cm|g))',lambda m:m[1]+lk(m[2]) if m[2] in allsec and not m[1].startswith('and') or (m[1].startswith('and') and 'ection' in h[max(0,m.start()-14):m.start()]) else m[0],h)
    ids={i+1:c for i,c in enumerate(cid)}
    return re.sub(r'\b([Cc]hapter) (\d{1,2})\b',lambda m:f'<a href="#{ids[int(m[2])]}">{m[0]}</a>',h)
cid=[re.search(r'\{#(\S+?)[ }]',open(f).readline())[1] for f in files]
for n,f in enumerate(files,1):
    s=open(f).read()
    m=re.match(r'# (.*?) \{#(\S+?)(?: part="(.*?)")?\}\n',s);title,idd,part=m[1],m[2],m[3]
    body=s[m.end():];secs=re.split(r'^## ',body,flags=re.M);intro=secs[0].strip();S=[]
    for k,t in enumerate(secs[1:],1):
        head,_,rest=t.partition('\n');card='{.card}' in head;head=head.replace('{.card}','').strip();sid=f's{n}-{k}';loc=f'{n}.{k}'
        keys=[]
        def ix(mm):
            for e in mm[1].split(';'):
                e=e.strip()
                if e: index[e].append((sid,loc));keys.append(e)
            return ''
        rest=re.sub(r'^@idx: (.*)$',ix,rest,flags=re.M)
        blocks=[]
        def hold(h): blocks.append(h);return f'\n\nHOLD{len(blocks)-1}HOLD\n\n'
        def fig(mm):
            a,c=[x.strip() for x in mm[1].split('|')];figs_used.append(a);return hold(f'<figure>{F[a]}<figcaption>{inl(c)}</figcaption></figure>')
        rest=re.sub(r'^@fig: (.*)$',fig,rest,flags=re.M)
        rest=re.sub(r'^@sp: (.*)$',lambda mm:hold(species(mm[1],loc)),rest,flags=re.M)
        if '@warning ' in rest:
            rest=rest.replace('@warning ', '')
            alert=re.search(r'^\*\*Finnish public warning\.\*\*.*$',rest,re.M)
            if not alert: raise ValueError('Missing public warning')
            rest=rest[:alert.start()]+hold('<p class="public-warning">'+inl(alert[0])+'</p>')+rest[alert.end():]
        # lists directly after a table row or a paragraph need a blank line
        rest=re.sub(r'^- (☐.*)$',lambda m:'\n'.join('- CHKBOX '+x.strip() for x in m[1].split('☐') if x.strip()),rest,flags=re.M)
        lines=[];prev=''
        for ln in rest.split('\n'):
            if prev.startswith('|') and ln and not ln.startswith('|'): lines.append('')
            if re.match(r'(- |\d+\. )',ln) and prev and not re.match(r'(- |\d+\. |\s)',prev): lines.append('')
            lines.append(ln);prev=ln
        h=md('\n'.join(lines))
        h=re.sub(r'<ul>(?=\s*<li>CHKBOX)','<ul class="checks">',h).replace('CHKBOX','☐')
        def checklist(match):
            tag,label=match.groups()
            key=slug(dom.fromstring('<div>'+label+'</div>').text_content())
            if not key or key in check_keys: raise ValueError(f'Missing or duplicate checklist key {key}')
            check_keys.add(key)
            return f'<{tag} data-check-id="{key}">☐ {label}</{tag}>'
        h=re.sub(r'<(li|td)>☐\s*(.*?)</\1>',checklist,h)
        h=h.replace('<table','<div class="tw"><table').replace('</table>','</table></div>')
        h=re.sub(r'<colgroup>.*?</colgroup>','',h,flags=re.S)
        h=refs(h)
        h=re.sub(r'<p>HOLD(\d+)HOLD</p>',lambda mm:refs(blocks[int(mm[1])]),h)
        S.append(dict(id=sid,loc=loc,h=head,html=h,card=card,keys=keys))
    chapters.append(dict(n=n,id=idd,title=title,part=part,S=S,intro=md(intro) if intro else ''))
unused=set(F)-set(figs_used);assert not unused,unused
def sec(s): return f'<div class="sec{" card" if s["card"] else ""}" id="{s["id"]}" data-k="{esc("; ".join(s["keys"]))}"><h2><span class="num">{s["loc"]}</span> {inl(s["h"])}</h2>\n{s["html"]}</div>'
def toc(det):
    o='';
    for c in chapters:
        if c['part']: o+=f'<p class="part">{c["part"]}</p>'
        sub=''.join(f'<li><a href="#{s["id"]}"><span class="num">{s["loc"]}</span> {inl(s["h"])}</a></li>' for s in c['S'])
        if det: o+=f'<details><summary><a href="#{c["id"]}"><span class="num">{c["n"]}</span> {c["title"]}</a></summary><ul class="sub">{sub}</ul></details>'
        else: o+=f'<div class="tc"><a class="tch" href="#{c["id"]}"><span class="num">{c["n"]}</span> {c["title"]}</a><ul class="sub">{sub}</ul></div>'
    return o+'<p class="part"><a href="#index">Index A to Z</a></p>'
def key(t): return (unicodedata.normalize('NFKD',t).encode('ascii','ignore').decode().lower().lstrip('"(- '),t)
def idx():
    o='';cur='';L=[]
    merged={}
    for t,v in index.items():
        k=next((x for x in merged if x.lower()==t.lower()),t) if False else t
        merged.setdefault(k,[]);[merged[k].append(x) for x in v if x[1] not in [y[1] for y in merged[k]]]
    low={}
    for t in list(merged):
        l=t.lower()
        if l in low:
            [merged[low[l]].append(x) for x in merged.pop(t) if x[1] not in [y[1] for y in merged[low[l]]]]
        else: low[l]=t
    for t in sorted(merged,key=key):
        a=key(t)[0][:1].upper();a=a if a.isalpha() else '#'
        if a!=cur: cur=a;L.append(a);o+=f'<h3 id="ix-{a if a!="#" else "0"}">{a if a!="#" else "0–9"}</h3>'
        it=esc(t);it=f'<em>{it}</em>' if t in picks else it
        o+=f'<p>{it} '+', '.join(f'<a href="#{i}">{l}</a>' for i,l in merged[t])+'</p>'
    return '<p class="az">'+''.join(f'<a href="#ix-{a if a!="#" else "0"}">{a}</a>' for a in L)+f'</p><div class="idx">{o}</div>',len(merged)
ixh,ixn=idx()
body='';
for c in chapters:
    body+=f'<section class="ch" id="{c["id"]}"><h1><span class="num">{c["n"]}</span> {c["title"]}</h1>{c["intro"]}<ul class="mini">'+''.join(f'<li><a href="#{s["id"]}">{s["loc"]} {inl(s["h"])}</a></li>' for s in c['S'])+'</ul>\n'+'\n'.join(sec(s) for s in c['S'])+'</section>\n'
cards=[s for s in chapters[0]['S'] if s['card']]
def card_link(s):
    title=s["h"].removeprefix("Quick card: ")
    return f'<a href="#{s["id"]}">{esc(title[:1].upper()+title[1:])}</a>'
now='<div class="now">'+''.join(map(card_link,cards))+'</div>'
cover=f'<div class="cover" id="top"><h1>{TITLE}</h1><p>{SUB}. For Finland and Northern Europe. {EDITION}. AI-assisted, no professional sign-off (27.1).</p><h2>Emergency now?</h2><p>Call <strong>112</strong> for immediate danger. Give your location first.</p>{now}</div>'
dirh=f'<section class="ch" id="directory"><h1>Directory</h1><nav aria-label="Directory">{toc(False)}</nav></section>'
ixs=f'<section class="ch" id="index"><h1>Index A to Z</h1><p>Numbers are section numbers. Finnish and Latin names of plants, mushrooms and animals are included.</p>{ixh}</section>'
css=open('style.css').read();js=open('app.js').read()
ui='''<header class="bar"><a class="name" href="#top">Without Civilisation</a><button id="menu" class="js-only" type="button">Contents</button><input id="q" class="js-only" type="search" placeholder="Search the guide" aria-label="Search the guide" autocomplete="off" spellcheck="false"><a class="btn wide" href="#directory">Directory</a><a class="btn" href="#index">Index</a><button id="print" class="js-only" type="button">Print</button><button id="size" class="js-only wide" type="button" aria-label="Change text size">Aa</button><button id="theme" class="js-only wide" type="button">Dark/light</button></header><div id="res" hidden></div>
<dialog id="pd"><h2>Print or save as PDF</h2><button id="pc" type="button">This chapter</button><button id="pk" type="button">Emergency cards and private form</button><button id="pl" type="button">Checklists and tables</button><button id="pa" type="button">Whole guide</button><button id="px" type="button">Cancel</button></dialog>'''
page=lambda head,inner,scr:f'<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{TITLE}: offline survival guide</title>{head}</head><body>{inner}{scr}</body></html>'
assert len(check_keys)==body.count('☐'), 'Missing checklist keys'
H=page(f'<style>{css}</style>',f'{ui}<div class="wrap"><nav id="side" class="js-only" aria-label="Contents">{toc(True)}</nav><main><p id="storage" role="status" hidden>Storage unavailable. Checks and settings may disappear when you close this file.</p><p id="legacy" hidden>Checklist items changed. Recheck all supplies before relying on your list.</p>{cover}{dirh}{body.replace("@reader", READERS["html"])}{ixs}</main></div>',f'<script>{js}</script>')
open(f'{out}/survival-guide.html','w').write(H)
print('html',round(len(H.encode())/1e6,2),'MB; index entries',ixn,'; sections',len(allsec))
# link check
markup=H.partition('<script>')[0]
ids=set(re.findall(r' id="([^"]+)"',markup));bad={x for x in re.findall(r'href="#([^"]+)"',markup) if x not in ids};assert not bad, bad
if 'html' in sys.argv: sys.exit()
# print edition
pcss=open('print.css').read()
strip=lambda h:re.sub(r'<ul class="mini">.*?</ul>','',re.sub(r'<p class="az">.*?</p>','',h),flags=re.S)
pc=f'<div class="cover"><h1>{TITLE}</h1><p class="sub">{SUB}</p><p>Printed edition. For Finland and Northern Europe.<br>{EDITION}<br>AI-assisted. No professional sign-off (27.1).</p><p class="em">Emergency in Finland and the EU — call 112. Quick cards begin on page <a class="pg" href="#s1-4"></a>.</p></div>'
# Inside front cover of the printed edition: a form to fill in by hand.
rule=lambda label:f'<p class="line">{label}</p>'
pc+=('<div class="log"><h2>Hand-corrected edition and local verification log</h2>'
    +''.join(map(rule,['Date printed','Verified by (medical)','Verified by (plants and mushrooms)','Verified by (local conditions)','Local emergency meeting point','Local water source']))
    +'<h3>Corrections applied (date, section, change, initials)</h3>'+rule('')*14+'</div>')
P=page(f'<style>{pcss}</style>',pc+dirh+strip(body).replace('@reader',READERS['print'])+strip(ixs).replace('Numbers are section numbers.','Numbers are page numbers.'),'')
from weasyprint import HTML
HTML(string=P).write_pdf(f'{out}/survival-guide-print-A4.pdf',jpeg_quality=70,optimize_images=False)
# e-reader edition
E=re.sub(r' (width|height)="\d+"(?=[^>]*alt)','',strip(body));E=re.sub(r'<section class="ch" id="(\w+)"><h1>',r'<section><h1 id="\1">',E)
E=re.sub(r'<div class="sec( card)?" id="([\w-]+)" data-k="[^"]*"><h2>',r'<div><h2 id="\2">',E)
ex=re.sub(r'<section class="ch" id="index"><h1>','<section><h1 id="index">',strip(ixs))
tmp=tempfile.TemporaryDirectory()
work=tmp.name
open(f'{work}/e.html','w').write(page('',E.replace('@reader',READERS['epub'])+ex,''));open(f'{work}/e.css','w').write('body{line-height:1.4}table{border-collapse:collapse}td,th{border:1px solid #999;padding:3px}.v{font-weight:bold;border:1px solid;padding:0 3px}.sp img{width:47%;height:auto}.sp{margin:1em 0}.num{margin-right:.4em}.warn{border:2px solid;padding:0 .6em}')
subprocess.run(['pandoc',f'{work}/e.html','-f','html-smart','-o',f'{out}/survival-guide-ereader.epub','--css',f'{work}/e.css','--toc','--toc-depth=2','--metadata',f'title={TITLE} — {EDITION}','--metadata','lang=en','--metadata','author=Claude and Codex (AI)','--split-level=1'],check=True)
# Chapter navigation and the same section-number index also work without images.
# Keep text equivalents for details that are otherwise only visible in diagrams.
tx=E.replace("@reader", READERS["text"])
for symbol,description in {
    'cpr':'For adult compressions, straighten your arms and keep your shoulders above your hands.',
    'recovery':'For someone breathing normally without suspected trauma, support the head, bend the upper knee and keep the airway open. Monitor breathing.',
    'fallout':'In a block of flats, the central part of a middle floor or a cellar usually offers more shielding than a room beside windows or directly under the roof.',
}.items():
    tx=tx.replace(F[symbol],'<p>'+description+'</p>')
tx=re.sub(r'<div class="ph">.*?</div>|<svg.*?</svg>','',tx,flags=re.S)



tx=tx.replace('In digital editions the source names link to further reading when connected.', 'Source addresses follow each title.')
tx=re.sub(r'<a href="(https://[^"]+)">([^<]+)</a>',r'\2 (\1)',tx)
tx=(f'<h1>Without Civilisation</h1><p>{EDITION}<br>AI-assisted. No professional sign-off (27.1).</p>'
    '<p>Emergency in Finland and the EU — call 112. See 1.4 to 1.15 for quick cards.</p>'
    '<h1>Directory</h1>'+toc(False)+tx+ex)
open(f'{work}/t.html','w').write(page('',tx,''))
subprocess.run(['pandoc',f'{work}/t.html','-f','html-smart','-t','plain','--columns=78','-o',f'{out}/survival-guide-text-only.txt'],check=True)
tmp.cleanup()
for f in sorted(os.listdir(out)): print(f,round(os.path.getsize(f'{out}/{f}')/1e6,2),'MB')
