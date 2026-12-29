"""Build the separate A4 handout from the same HTML as the full guide."""
from pathlib import Path
import re
import sys
from weasyprint import HTML

out = Path(sys.argv[1])
guide = (out / 'survival-guide.html').read_text(encoding='utf-8')
css = Path(__file__).with_name('print.css').read_text(encoding='utf-8')
css += """
@page {
    margin: 15mm 17mm 16mm;
    @top-center {content: "WITHOUT CIVILISATION     /     FINLAND     ·     EMERGENCY 112";font: bold 9pt Arial;color:#1f4a3c}
    @bottom-center {content: "Revision 2, 29 December 2026     ·     Quick reference     /     " counter(page) " of 4";font:9pt Arial}
}
@page:first{@bottom-center{content:"Revision 2, 29 December 2026     ·     Quick reference     /     1 of 4";font:9pt Arial}}
body{font-size:10.4pt}
#s26-7 tr:nth-child(9) td:last-child{text-align:right}
.card {margin:2.2mm 0;padding:0 4mm 1mm;line-height:1.28}
.card h2 {margin-top:1.5mm}
.card td,.card th {padding:.6mm 1.6mm}
#s1-4,#s26-7 {break-before:auto}
#s1-8,#s1-12,#s26-7 {break-before:page}
#s26-7 h2{margin-top:0}
#s26-7 td{height:7mm}
.note {border-left:3pt solid #1f4a3c;background:#eef5f1;padding:2mm 4mm;margin-top:6mm}
"""
def section(id):
    start = guide.index(f'id="{id}"')
    start = guide.rindex('<div class="sec', 0, start)
    # The next section or end of chapter delimits the complete section, including tables.
    end = re.search(r'<div class="sec(?: card)?"|</section>', guide[start+1:]).start() + 1
    return re.sub(r'<a [^>]+>|</a>', '', guide[start:start+end])

cards = ''.join(section(f's1-{n}') for n in range(4,16))
signal = section('s1-2').split('<p>',1)[1].split('</p>',1)[0]
notes = f'''<div class="note"><p>{signal}</p>
<p><strong>When calling 112</strong> give the exact location, what happened, how many people need help and whether they are breathing normally. Follow dispatcher instructions.</p>
<p>Numbers in brackets refer to sections of the full guide. Keep this sheet with the household details on page 4. These AI-assisted notes have not had professional clinical review.</p></div>'''
page = f'<!doctype html><html lang="en"><title>Without Civilisation — Quick reference</title><style>{css}</style><body>{cards}{notes}{section("s26-7")}</body></html>'
doc = HTML(string=page).render()
if len(doc.pages) != 4:
    raise ValueError(f'Check handout pagination before publishing ({len(doc.pages)} pages)')
doc.write_pdf(out / 'survival-guide-quick-cards-A4.pdf')
