"""Checked release identity and section addresses shared by all exports."""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
EDITION = "Revision 3 · 29 December 2026"
READERS = {
    "html": "Use Contents, the Directory, or the A to Z index. Search accepts section numbers, symptoms, some Finnish words and spelling suggestions. Check the original query and the heading before acting.",
    "epub": "Use your reading app’s contents, Find and the A to Z section index. Search features vary by reader.",
    "print": "Use the printed Directory and A to Z index for page numbers. Keep the four-page handout with your household plan.",
    "text": "Use the Directory, section index and your reader’s Find command. This edition replaces drawings with text.",
}
HANDOUT = (
    ("bleeding", "breathing", "choking", "cold"),
    ("water", "fluids", "poison", "fallout"),
    ("chemical", "fire", "carbon", "ice"),
)
TARGETS = dict(zip(sum(HANDOUT, ()), (
    "s1-4","s1-5","s1-6","s1-7","s1-8","s1-9",
    "s1-10","s1-11","s1-12","s1-13","s1-14","s1-15"
), strict=True))
TARGETS.update(warning="s1-2", form="s26-7")

def headings(files):
    result = {}
    for number, name in enumerate(files, 1):
        path = Path(name)
        if path.stem != f"{number:02}":
            raise ValueError(f"Unexpected chapter {path}")
        for k, title in enumerate(re.findall(r"^## (.+)$", path.read_text(), re.M), 1):
            result[f"s{number}-{k}"] = title
    return result

def check_headings(files):
    actual = headings(files)
    known = json.loads((HERE / "sections.json").read_text())
    changed = [key for key in known.keys() | actual.keys() if actual.get(key) != known.get(key)]
    if changed:
        raise ValueError(f"Check section identities, inbound references and translations before updating sections.json: {sorted(changed)}")
