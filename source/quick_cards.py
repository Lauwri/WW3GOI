"""Generate and validate the four-page A4 handout from the offline edition."""
from copy import deepcopy
from pathlib import Path
import sys
from lxml import html
from weasyprint import HTML
from edition import EDITION, HANDOUT, TARGETS

out = Path(sys.argv[1])
guide = html.fromstring((out / 'survival-guide.html').read_text(encoding='utf-8'))
css = Path(__file__).with_name('print.css').read_text(encoding='utf-8')
css += """
@page {
    margin: 14mm 16mm 15mm;
    @top-center {content: "WITHOUT CIVILISATION     /     FINLAND     ·     EMERGENCY 112";font: bold 9pt "Liberation Sans";color:#1f4a3c}
    @bottom-center {content: "EDITION     ·     No clinical sign-off     /     " counter(page) " of 4";font:9pt "Liberation Sans"}
}
@page:first{@bottom-center{content:"EDITION     ·     No clinical sign-off     /     1 of 4";font:9pt "Liberation Sans"}}
body{font-size:10.4pt}
.sheet + .sheet{break-before:page}
.card{margin:2mm 0;padding:0 3mm 1mm;line-height:1.28}
.card h2{margin-top:1.5mm;font-size:12pt}
.card li{margin:.65mm 0}
.card td,.card th{padding:.6mm 1.6mm}
#s1-4,#s26-7{break-before:auto}
#s26-7 h2{margin-top:0}
#s26-7 td{height:6.5mm}
.note{border-left:3pt solid #1f4a3c;background:#eef5f1;padding:1mm 3mm;margin-top:3mm}
""".replace("EDITION",EDITION)

def section(key):
    node = deepcopy(guide.get_element_by_id(TARGETS[key]))
    for link in list(node.iterlinks()):
        link[0].drop_tag()
    return html.tostring(node, encoding='unicode', with_tail=False)

expected = [TARGETS[key] for group in HANDOUT for key in group]
if [s.get('id') for s in guide.find_class('card')] != expected:
    raise ValueError('Card identities or order changed')
warning, = guide.get_element_by_id(TARGETS['warning']).find_class('public-warning')
signal = html.tostring(warning, encoding='unicode', with_tail=False)
sheets = [''.join(map(section, group)) for group in HANDOUT]
sheets[-1] += f'''<div class="note">{signal}
<p><strong>Calling 112?</strong> Give the exact location, what happened, how many people need help and whether they are breathing normally. Follow the dispatcher.</p>
<p>Numbers in brackets refer to the full guide. Keep the form on page 4 private.</p></div>'''
sheets.append(section('form'))
page = f'<!doctype html><html lang="en"><title>Without Civilisation — {EDITION} · Quick reference</title><style>{css}</style><body>'
page += ''.join(f'<div class="sheet">{content}</div>' for content in sheets) + '</body></html>'
doc = HTML(string=page).render()
actual = [sorted(set(p.anchors) & set(expected + [TARGETS["form"]])) for p in doc.pages]
wanted = [sorted(TARGETS[key] for key in group) for group in (*HANDOUT, ("form",))]
if actual != wanted:
    raise ValueError(f'Check handout pagination before publishing. Sections per page: {actual}')
doc.write_pdf(out / 'survival-guide-quick-cards-A4.pdf')
