# Building Without Civilisation

Revision 3 was built with Python 3.12, Pandoc 3.9, WeasyPrint 70.0, Pango 1.56.3, lxml 6.1.1 and PyMuPDF 1.26.6. Use compatible native libraries, the Liberation Sans and DejaVu Sans fonts and Pandoc on PATH. Fonts can change pagination.

From the repository root, in a Python environment, run

~~~sh
python3 -m pip install weasyprint==70.0 lxml==6.1.1 pymupdf==1.26.6
python3 source/release.py .
~~~

The release command stages all five editions in a temporary directory, copies the canonical readme from source, writes SHA256SUMS and creates the USB ZIP. It checks the staged files before replacing the eight root files. To preview elsewhere, replace the final dot with a different destination. For a fast HTML-only preview, run from the source directory with an absolute output path.

~~~sh
python3 build.py /tmp/guide-preview html
~~~

## Reviewing an edition

- Edit the numbered Markdown in src. The existing public section addresses are locked to their headings in sections.json. If a heading changes, review inbound references, card identities in edition.py and search routes in app.js, then update the corresponding entries explicitly. Do not blanket-renumber sections.
- Keep the twelve emergency cards, the tagged public warning and the private form in their source sections. quick_cards.py reads the built HTML and checks which card starts on each page. The full book and browser printout may paginate differently.
- The HTML, print, EPUB and plain-text introductions are selected in edition.py. Give meaningful figures an equivalent in prose or in build.py. Species entries use seven pipe-separated fields. The original photographs are outside the reading editions pending identification and licence review. See photos/REVIEW.md.
- Use source/verify.py to check existing output, including the heading register, checklist IDs, selected cross-links, handout text, EPUB resources, links to authorities, page bounds and archive contents. Verification checks integrity and consistency. It cannot certify medical advice, food safety, species identities or fitness for a particular site.
- For release testing, install Playwright and its Chromium build or set CHROMIUM_PATH to an installed Chromium. check_reader.py works offline with a fresh browser profile. It tests emergency ranking, checklist persistence, mobile controls and browser print selection. It does not send print jobs.

~~~sh
python3 source/verify.py .
python3 -m pip install playwright==1.62.0
python3 -m playwright install chromium
python3 source/check_reader.py .
~~~

Inspect the PDF directory, sample chapters, references, index and each page of the handout. Test the final package on the devices and printers you will actually use. Replace all distributed copies together. Read REVIEW.md for the editorial record and pending specialist checks.
