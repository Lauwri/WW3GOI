# Building Without Civilisation

Safety revision 2 of 29 December 2026 was built with Python 3.13, Pandoc 3.9 and WeasyPrint 70.0 with Pango 1.58.3. Put Pandoc on PATH and use a Python environment with WeasyPrint and its native libraries available. Use a single compatible GLib and Pango installation. Font differences can affect pagination.

Run these commands from the directory containing this file.

```sh
python3 build.py ../output
python3 quick_cards.py ../output
```

The first command produces the standalone HTML, full PDF, EPUB and plain text. The second uses that HTML to build the four-page A4 handout. To distribute, place the five files and README.txt in a folder named survival-guide and zip that folder.

Edit the numbered Markdown files in src. Each level-two heading receives a sequential section number. Keep existing numbers stable and check cross-references after edits. The handout uses sections 1.4 through 1.15, the public warning in 1.2 and the form in 26.7. Review pagination, the printed directory and index, the EPUB links and the offline HTML search after building.
