#!/usr/bin/env python3
"""Build the Topic 7 code-along notebook (XML for Contracts) and its slides from xml_content.py.

  python build_xml.py nb      write the notebook (no outputs) beside this folder, and a test copy in
                              out/test
  python build_xml.py run     run the test copy (needs xmllint, cellspell[xpath] and lxml); save
                              xml-outputs.json
  python build_xml.py deck    write the slide files to out/deck/project, using xml-outputs.json
  python build_xml.py office  write those slides as a PowerPoint file and a PDF beside the notebook
  python build_xml.py notes   write the lecture notes beside the notebook: a PDF for reading (A4) and a
                              Word file for editing, from xml_notes.md, checked against the data and
                              xml-outputs.json. A Word file saved since the last build is kept, not
                              written over, unless you add --overwrite-docx

It uses the kit of the Topic 6 decks (kit.py, deck.css and office/export.js in
Document Modelling/build), in a process of its own, so the three decks share one look. A numbered
step such as "2.3" is one code cell; its slide shows that cell's code, C["2.3"], and the output
recorded by the last `run`, O["2.3"], so no output on a slide is typed by hand.

The data comes from resources/ (e-invoicing/kopitech, movie-kg/films.xml and tei/): the Setup
cell writes the same files, so the notebook needs no download. In the test copy, the Colab install
cell is replaced by its `test=` stand-in, and each cell with blanks runs its completed code.

The files in out/deck/project are the project/ folder of the Slides artifact.
"""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

HERE = Path(__file__).resolve().parent
TOOLKIT = HERE.parent.parent / "Document Modelling" / "build"   # kit.py, deck.css, office/
NAME = "07-code-along-xml-for-contracts"
NB_PATH = HERE.parent / f"{NAME}.ipynb"
OUTPUTS = HERE / "xml-outputs.json"
NOTES = "07-lecture-notes-xml-for-contracts.pdf"
NOTES_DOCX = "07-lecture-notes-xml-for-contracts.docx"
DOCX_MARK = "build_xml.py notes"     # the Word file's "last modified by" until someone saves it in Word
TEST_DIR = HERE / "out" / "test"
DECK = HERE / "out" / "deck" / "project"

sys.path.insert(0, str(TOOLKIT))
sys.path.insert(0, str(HERE))
import kit  # noqa: E402

kit.TOPIC = "Topic 7 · XML for Contracts"
import xml_content as content  # noqa: E402

NB_META = {
    "colab": {"name": "Topic 7 Code-Along — XML for Contracts", "provenance": []},
    "kernelspec": {"name": "python3", "display_name": "Python 3"},
    "language_info": {"name": "python"},
}

DECK_TITLE = "Topic 7 — XML for Contracts (code-along lecture)"
CREATED_AT = "2026-12-31T11:23:41Z"
OCEAN = {"title": "Ocean", "namespace": "ocean",
         "artifact": "https://claude.ai/artifact/7yhTLKHVvpGbW3FwhiMbmV",
         "version": "1794763511-e85f", "copiedAt": "2026-12-31T11:24:07Z"}
FACES = {
    "ibm-plex-sans": {"family": "IBM Plex Sans",
                      "href": "https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&display=swap"},
    "ibm-plex-mono": {"family": "IBM Plex Mono",
                      "href": "https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&display=swap"},
}


def make_nb(test):
    nb = new_notebook(metadata=NB_META)
    labels = {}
    for c in content.CELLS:
        if c.get("test_only") and not test:
            continue
        i = len(nb.cells)
        if c["type"] == "markdown":
            cell = new_markdown_cell(c["source"])
        else:
            cell = new_code_cell(c["test"] if (test and c["test"]) else c["source"])
            if c["form"]:
                cell.metadata["cellView"] = "form"
            if c["label"]:
                labels[i] = c["label"]
        cell["id"] = f"cell-{i:03d}"
        nb.cells.append(cell)
    nbformat.validate(nb)
    return nb, labels


def cell_text(cell):
    text = ""
    for o in cell.get("outputs", []):
        if o["output_type"] == "stream":
            text += o["text"]
        elif o["output_type"] in ("execute_result", "display_data"):
            text += o["data"].get("text/plain", "") + "\n"
        elif o["output_type"] == "error":
            text += f'{o["ename"]}: {o["evalue"]}\n'
    return text.rstrip("\n")


def cmd_nb():
    nb, _ = make_nb(test=False)
    nbformat.write(nb, NB_PATH)
    TEST_DIR.mkdir(parents=True, exist_ok=True)
    tnb, labels = make_nb(test=True)
    nbformat.write(tnb, TEST_DIR / "test.ipynb")
    (TEST_DIR / "labels.json").write_text(json.dumps(labels, indent=1))
    print(f"notebook: {len(nb.cells)} cells -> {NB_PATH.name}")


def cmd_run():
    from nbclient import NotebookClient
    nb = nbformat.read(TEST_DIR / "test.ipynb", as_version=4)
    # Start from a clean folder, as a student's Colab does: files that an earlier run wrote would turn
    # "Writing" into "Overwriting"
    for old in TEST_DIR.iterdir():
        if old.is_file() and old.name not in ("test.ipynb", "labels.json"):
            old.unlink()
    client = NotebookClient(nb, timeout=300, kernel_name="python3",
                            resources={"metadata": {"path": str(TEST_DIR)}})
    try:
        client.execute()
    finally:
        nbformat.write(nb, TEST_DIR / "executed.ipynb")
    labels = json.loads((TEST_DIR / "labels.json").read_text())
    outputs = {label: cell_text(nb.cells[int(i)]) for i, label in labels.items()}
    OUTPUTS.write_text(json.dumps(outputs, indent=1, ensure_ascii=False) + "\n")
    for label, value in outputs.items():
        print(f"--- {label}\n{value}")


def lint(sid, html):
    tags = re.findall(r"<([a-zA-Z][\w-]*)", html)
    marks = sum(1 for t in tags if t in ("span", "b", "i", "u", "a"))
    widest = 0
    for block in re.findall(r'<p class="mono[^"]*"[^>]*>(.*?)</p>', html, flags=re.S):
        for line in block.split("<br>"):
            plain = re.sub(r"<[^>]+>", "", line).replace("&#160;", " ")
            plain = re.sub(r"&\w+;|&#\d+;", "x", plain)
            widest = max(widest, len(plain))
    depth = max_depth = 0
    for m in re.finditer(r"<(/?)div\b", html):
        depth += -1 if m.group(1) else 1
        max_depth = max(max_depth, depth)
    flags = []
    if len(tags) > 200:
        flags.append("TOO MANY ELEMENTS")
    if marks > 100:
        flags.append("TOO MANY INLINE MARKS")
    if max_depth > 15:
        flags.append("TOO DEEP")
    print(f"{sid:18} elements {len(tags):3}  marks {marks:3}  div depth {max_depth}  "
          f"widest mono line {widest:3} chars ({widest * 14.4:.0f}px)  {' '.join(flags)}")


def cmd_deck():
    C = {c["label"]: c["source"] for c in content.CELLS if c.get("label")}
    O = json.loads(OUTPUTS.read_text())
    slides_dir = DECK / "slides"
    if slides_dir.exists():
        shutil.rmtree(slides_dir)
    slides_dir.mkdir(parents=True)
    order = []
    for sid, fn in content.SLIDES:
        html = fn(C, O)
        assert f'<section id="{sid}"' in html, sid
        (slides_dir / f"{sid}.html").write_text(html)
        order.append(sid)
        lint(sid, html)
    shutil.copy(TOOLKIT / "deck.css", DECK / "deck.css")
    index = {
        "v": 5,
        "createdOnFiles": {"v": 1, "at": CREATED_AT},
        "lists": "css",
        "format": {"v": 1, "shared": ["project/deck.css"]},
        "title": DECK_TITLE,
        "cover": "cover",
        "order": order,
        "sections": content.SECTIONS,
        "faces": FACES,
        "designSystems": [OCEAN],
    }
    (DECK / "deck.json").write_text(json.dumps(index, indent=1, ensure_ascii=False))
    print(f"deck: {len(order)} slides -> {DECK}")


A4 = (595.276, 841.89)      # ISO A4, 210 x 297 mm, in points


def heading_titles(page):
    """The notes' headings in order, as their bookmarks should read: a chapter with a part label reads
    "Part 1 · Parse: ...", as in the contents."""
    from copy import deepcopy
    from lxml import html as lhtml
    titles = []
    for h in lhtml.parse(str(page)).getroot().xpath("//h1|//h2"):
        h = deepcopy(h)
        part = h.find('span[@class="part"]')
        label = " ".join(part.text_content().split()) if part is not None else None
        if part is not None:
            part.drop_tree()
        text = " ".join(h.text_content().split())
        titles.append(f"{label} · {text}" if label else text)
    return titles


def finish_pdf(pdf, titles):
    """Two fixes to the notes as Chromium prints them. It rounds a page to 1/300 inch, so its A4 is
    210.2 x 297.4 mm, which a viewer or a printer may take for another size: set every page to exactly
    210 x 297 mm. Chromium draws each page from its top left corner, so the exact box trims 0.35 mm of
    margin at the top and 0.23 mm at the right, and nothing on the page moves. And its bookmarks repeat
    some of their text ("Three mistakesThree mistakes"): give each the text of its heading, in order."""
    import io
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import NameObject, RectangleObject, TextStringObject
    writer = PdfWriter(clone_from=PdfReader(io.BytesIO(Path(pdf).read_bytes())))
    for n, page in enumerate(writer.pages, 1):
        box = page.mediabox
        top = page.get_contents().get_data().split(b"\n", 1)[0].split()      # "a 0 0 -a 0 <top> cm"
        assert (box.left, box.bottom) == (0, 0) and 0 <= box.width - A4[0] < 1 and 0 <= box.height - A4[1] < 1.5, \
            f"page {n}: {box} is not Chromium's A4"
        assert top[-1] == b"cm" and float(top[-2]) == float(box.top), f"page {n} is not drawn from the top: {top}"
        for name in ("/MediaBox", "/CropBox", "/BleedBox", "/TrimBox", "/ArtBox"):
            if name == "/MediaBox" or name in page:
                page[NameObject(name)] = RectangleObject([0, 0, *A4])
    squash = lambda t: "".join(t.split()).lower()
    left = iter(titles)

    def retitle(node):                  # the bookmarks in order: a chapter, then its sections
        item = node.get("/First")
        while item is not None:
            item = item.get_object()
            title = next(left, None)
            assert title and squash(title.split(" · ")[-1]) in squash(str(item["/Title"])), \
                f"bookmark {str(item['/Title'])!r} is not the heading {title!r}"
            item[NameObject("/Title")] = TextStringObject(title)
            retitle(item)
            item = item.get("/Next")
    retitle(writer.root_object["/Outlines"].get_object())
    assert next(left, None) is None, "a heading has no bookmark"
    writer.write(pdf)


def place_docx(new, dest, overwrite):
    """Put the Word notes in place, without the ZIP's folder entries (Word has refused a file that has
    them, opened through a co-editing service). Keep the file there instead if it was saved since the
    last build: Word writes its user's name as "last modified by", where the build writes DOCX_MARK.
    Return why it was kept, or None."""
    import zipfile
    if dest.exists() and not overwrite:
        with zipfile.ZipFile(dest) as z:
            by = re.search(r"<cp:lastModifiedBy>([^<]*)</cp:lastModifiedBy>", z.read("docProps/core.xml").decode())
        if not by or by.group(1) != DOCX_MARK:
            return (f"{dest.name} was saved in Word (or another editor) after the last build, so it is kept as it is. "
                    "Make the same edits in xml_notes.md, or add --overwrite-docx to replace it.")
    tmp = dest.with_name(dest.name + ".tmp")
    with zipfile.ZipFile(new) as src, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as out:
        for info in src.infolist():
            if not info.filename.endswith("/"):
                out.writestr(info, src.read(info.filename))
    tmp.replace(dest)
    return None


def cmd_notes():
    """The lecture notes, a PDF for reading: xml_notes.md, its blocks checked against the data and
    the notebook's run, then printed by Chromium (NODE_PATH must find playwright, as for office) and
    set to exactly A4, with bookmarks that read as the headings (needs pypdf); and the same page as a Word
    file, with docx from office/."""
    import xml_notes
    C = {c["label"]: c["source"] for c in content.CELLS if c.get("label")}
    O = json.loads(OUTPUTS.read_text())
    page = HERE / "out" / "notes" / "notes.html"
    stats = xml_notes.build(C, O, content.CELLS, page)
    pdf = HERE.parent / NOTES
    subprocess.run(["node", str(HERE / "notes_pdf.js"), str(page), str(pdf)], check=True)
    finish_pdf(pdf, heading_titles(page))
    print(f"notes: {stats['chapters']} chapters, about {stats['words']} words, "
          f"{stats['checked']} blocks checked against the data -> {pdf.name} (A4)")
    word = HERE / "out" / "notes" / "notes.docx"
    paths = [str(TOOLKIT / "office" / "node_modules"), os.environ.get("NODE_PATH", "")]
    env = dict(os.environ, NODE_PATH=os.pathsep.join(p for p in paths if p))
    subprocess.run(["node", str(HERE / "notes_docx.js"), str(page), str(word), DOCX_MARK], check=True, env=env)
    kept = place_docx(word, HERE.parent / NOTES_DOCX, "--overwrite-docx" in sys.argv[2:])
    print(f"notes: {kept}" if kept else f"notes: -> {NOTES_DOCX}")


def cmd_office():
    if not (TOOLKIT / "office" / "node_modules").is_dir():
        sys.exit("office: run `npm install` in Document Modelling/build/office first")
    env = dict(os.environ, DECK_PROJECT=str(DECK), DECK_OUT=str(HERE.parent / NAME))
    subprocess.run(["node", str(TOOLKIT / "office" / "export.js"), *sys.argv[2:]], cwd=TOOLKIT, env=env, check=True)


if __name__ == "__main__":
    {"nb": cmd_nb, "run": cmd_run, "deck": cmd_deck, "office": cmd_office, "notes": cmd_notes}[sys.argv[1]]()
