"""Cross-format acceptance checks for the packaged guide. Run with Python 3.11+."""
from pathlib import Path
import hashlib, json, posixpath, re, sys, unicodedata
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile
from lxml import etree, html
import fitz
from edition import EDITION, HANDOUT, TARGETS, HERE

FILES = ('README.txt', 'survival-guide.html', 'survival-guide-print-A4.pdf',
         'survival-guide-quick-cards-A4.pdf', 'survival-guide-ereader.epub',
         'survival-guide-text-only.txt')
MANIFEST = 'SHA256SUMS'
ARCHIVE = 'survival-guide-usb.zip'

def manifest(out):
    return ''.join(f"{hashlib.sha256((out/path).read_bytes()).hexdigest()}  {path}\n" for path in FILES)

def normal(text):
    return re.sub(r'[^a-z0-9äöå]', '', unicodedata.normalize("NFKC", text).lower())

def require(ok, message):
    if not ok:
        raise ValueError(message)

def epub(path):
    with ZipFile(path) as z:
        require(z.testzip() is None, 'EPUB archive failed integrity check')
        require(z.infolist()[0].filename=='mimetype' and z.read('mimetype')==b'application/epub+zip', 'Missing EPUB mimetype')
        docs = {n:etree.fromstring(z.read(n)) for n in z.namelist() if n.endswith(('.xhtml','.opf','.ncx','.svg'))}
        ids = {n:set(d.xpath('//@id')) for n,d in docs.items()}
        count,urls=0,set()
        for filename,d in docs.items():
            require(len(ids[filename])==len(d.xpath('//@id')), f'Duplicate IDs in {filename}')
            for link in d.xpath('//@href|//@src'):
                u=urlsplit(link)
                if u.scheme:
                    urls.add(link)
                    continue
                target=posixpath.normpath(posixpath.join(posixpath.dirname(filename),unquote(u.path))) if u.path else filename
                require(target in z.namelist() and (not u.fragment or unquote(u.fragment) in ids[target]), f'{filename} → {link}')
                count+=1
        print(f'EPUB verified {count} internal links and resources')
        return '\n'.join(' '.join(d.itertext()) for n,d in docs.items() if n.endswith('.xhtml') and '/ch' in n), urls

def check(out):
    h=html.fromstring((out/FILES[1]).read_text())
    ids=h.xpath('//@id')
    require(len(ids)==len(set(ids)), 'Duplicate HTML IDs')
    internal=h.xpath('//a[starts-with(@href,"#")]/@href')
    require(not {i[1:] for i in internal}-set(ids),'Bad HTML fragment')
    print(f'HTML verified {len(internal)} internal links')
    require(len(h.find_class('sp'))==67 and not h.xpath('//img'), 'Review species content and held images')
    for lat,target in [('achillea-millefolium','s5-10'),('vipera-berus','s4-14'),('ixodes-ricinus','s4-14')]:
        require('#'+target in h.get_element_by_id('sp-'+lat).xpath('.//a/@href'),f'Missing species link {lat}')
    require(not re.search(r'HOLD\d+HOLD|CHKBOX|@idx:|@sp:|@fig:|@reader|@warning|@credits|\{\.card\}|:::',h.text_content()), 'Internal markup leaked')
    sec=h.find_class('sec')
    require([e.get('id') for e in sec]==list(json.loads((HERE/'sections.json').read_text())), 'Section identities changed')
    keys=h.xpath('//@data-check-id')
    require(len(set(keys))==len(keys)==h.get_element_by_id('lists').text_content().count('☐'), 'Duplicate or missing checklist IDs')
    source_urls=set(h.get_element_by_id('s27-5').xpath('.//a[starts-with(@href,"https:")]/@href'))
    print(f'{len(sec)} sections, {len(keys)} checkboxes, {len(source_urls)} distinct reference links in 27.5')
    reader,epub_urls=epub(out/FILES[4])
    pdf_urls=set()
    with fitz.open(out/FILES[2]) as book, fitz.open(out/FILES[3]) as cards:
        require(len(cards)==4,'Unexpected handout length')
        for doc in (book,cards):
            for page in doc:
                require(len(page.get_text().strip())>30,f'Blank page {page.number+1}')
                for link in page.get_links():
                    if 'uri' in link:
                        pdf_urls.add(link['uri'])
                    else:
                        require(0<=link.get('page',-1)<len(doc), f'Bad PDF link on page {page.number+1}')
                for x,y,r,b,word,*_ in page.get_text('words'):
                    require(x>=2 and y>=0 and r<=page.rect.width-2 and b<page.rect.height, f'Overflow on page {page.number+1}: {word}')
        print(f'PDF {len(book)} pages and handout {len(cards)} pages')
        pages=[normal(page.get_text()) for page in cards]
        for num, group in enumerate((*HANDOUT,('form',))):
            require(normal(EDITION) in pages[num], f'Handout page {num+1} lacks edition')
            for key in group:
                for e in h.get_element_by_id(TARGETS[key]).xpath('.//h2|.//li|.//tr|.//p'):
                    require(normal(e.text_content()) in pages[num],f'Handout page {num+1}, {key}: {e.text_content()[:45]}')
        require(normal(h.find_class('public-warning')[0].text_content()) in pages[2], 'Missing public warning')
        text=(out/FILES[5]).read_text()
        pdf='\n'.join(page.get_text() for page in book)
        for label,content in [('EPUB',reader),('Text',text),('PDF',pdf)]:
            checktext=normal(content)
            require(normal(EDITION) in checktext, f'Missing edition in {label}')
            missing=[e.get('id') for e in sec if normal(e.find('h2').text_content()) not in checktext]
            require(not missing,f'{label} missing headings {missing}')
            for species in h.find_class('lat'):
                require(normal(species.find('em').text_content()) in checktext,f'Species missing in {label}')
        for label,links in [('EPUB',epub_urls),('PDF',pdf_urls)]:
            missing={unquote(url) for url in source_urls}-{unquote(url) for url in links}
            require(not missing,f'{label} missing URLs {sorted(missing)[:3]}')
        require(all(u in ''.join(text.split()) for u in source_urls),'Missing reference in text')
    require((out/MANIFEST).read_text()==manifest(out),'Stale file manifest')
    with ZipFile(out/ARCHIVE) as z:
        require(z.testzip() is None, 'Distribution archive corrupted')
        require(z.namelist()==['survival-guide/'+name for name in (*FILES,MANIFEST)],'Unexpected ZIP manifest')
        for name in (*FILES,MANIFEST):
            require(z.read('survival-guide/'+name)==(out/name).read_bytes(),'Stale ZIP entry '+name)
    print('Checksums and seven ZIP members match.')

if __name__=='__main__':
    check(Path(sys.argv[1]).resolve())
