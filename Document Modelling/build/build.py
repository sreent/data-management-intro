#!/usr/bin/env python3
"""Build the Topic 6 code-along notebook and its slides from content.py.

  python build.py nb     write the notebook (no outputs) beside this folder, and a test copy in out/test
  python build.py run    run the test copy against local MySQL and MongoDB servers; save outputs.json
  python build.py deck   write the slide files to out/deck/project, using outputs.json
  python build.py office write those slides as a PowerPoint file and a PDF beside the notebook

content.py holds every notebook cell and every slide. A numbered step such as
"1.2" is one code cell. Its slide shows that cell's code, C["1.2"], and the
output recorded by the last `run`, O["1.2"] from outputs.json, so no output on
a slide is typed by hand.

`run` needs MySQL 8.0 on localhost (user root, no password), MongoDB 4.4 on
localhost:27017, and the packages in requirements.txt. In the test copy, the
Colab install cells are replaced by the `test=` stand-ins in content.py.

The files in out/deck/project are the project/ folder of the Slides artifact.

`office` runs office/export.js with Node.js. It needs, once, `npm install` in
office/, and Playwright with Chromium. The PDF shows every click-to-reveal step;
the PowerPoint file reveals them on clicks, as the online deck does.
"""
import json
import re
import shutil
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

HERE = Path(__file__).resolve().parent
NB_PATH = HERE.parent / "06-code-along-document-modelling.ipynb"
OUTPUTS = HERE / "outputs.json"
TEST_DIR = HERE / "out" / "test"
DECK = HERE / "out" / "deck" / "project"

sys.path.insert(0, str(HERE))
import content  # noqa: E402

NB_META = {
    "colab": {"name": "Topic 6 Code-Along — Document Modelling", "provenance": []},
    "kernelspec": {"name": "python3", "display_name": "Python 3"},
    "language_info": {"name": "python"},
}

DECK_TITLE = "Topic 6 — Document Modelling (code-along lecture)"
CREATED_AT = "2026-12-03T08:38:06Z"
OCEAN = {"title": "Ocean", "namespace": "ocean",
         "artifact": "https://claude.ai/artifact/7yhTLKHVvpGbW3FwhiMbmV",
         "version": "1794763511-e85f", "copiedAt": "2026-12-03T08:38:06Z"}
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
            src = c["test"] if (test and c["test"]) else c["source"]
            cell = new_code_cell(src)
            if c["form"]:
                cell.metadata["cellView"] = "form"
            if c["label"]:
                labels[i] = c["label"]
        cell["id"] = f"cell-{i:03d}"
        nb.cells.append(cell)
    nbformat.validate(nb)
    return nb, labels


def cmd_nb():
    nb, _ = make_nb(test=False)
    nbformat.write(nb, NB_PATH)
    TEST_DIR.mkdir(parents=True, exist_ok=True)
    tnb, labels = make_nb(test=True)
    nbformat.write(tnb, TEST_DIR / "test.ipynb")
    (TEST_DIR / "labels.json").write_text(json.dumps(labels, indent=1))
    print(f"notebook: {len(nb.cells)} cells -> {NB_PATH.name}")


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


class _TableParser(HTMLParser):
    """Collects the text of each <th>/<td>, row by row."""

    def __init__(self):
        super().__init__()
        self.rows, self.row, self.cell = [], None, None

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.row = []
        elif tag in ("td", "th") and self.row is not None:
            self.cell = ""

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.cell is not None:
            self.row.append(self.cell.strip())
            self.cell = None
        elif tag == "tr" and self.row is not None:
            self.rows.append(self.row)
            self.row = None

    def handle_data(self, data):
        if self.cell is not None:
            self.cell += data


def cell_table(cell):
    """The last HTML table a cell displayed, which is how Colab shows a %%sql
    result, as {"header": [...], "rows": [[...], ...]}."""
    for o in reversed(cell.get("outputs", [])):
        page = o.get("data", {}).get("text/html", "")
        if "<table" in page:
            parser = _TableParser()
            parser.feed(page)
            if parser.rows:
                return {"header": parser.rows[0], "rows": parser.rows[1:]}
    return None


def cmd_run():
    from nbclient import NotebookClient
    nb = nbformat.read(TEST_DIR / "test.ipynb", as_version=4)
    client = NotebookClient(nb, timeout=300, kernel_name="python3",
                            resources={"metadata": {"path": str(TEST_DIR)}})
    try:
        client.execute()
    finally:
        nbformat.write(nb, TEST_DIR / "executed.ipynb")
    labels = json.loads((TEST_DIR / "labels.json").read_text())
    outputs = {}
    for i, label in labels.items():
        cell = nb.cells[int(i)]
        outputs[label] = cell_text(cell)
        table = cell_table(cell)
        if table:
            outputs[label + "#table"] = table
    OUTPUTS.write_text(json.dumps(outputs, indent=1, ensure_ascii=False) + "\n")
    for label, value in outputs.items():
        print(f"--- {label}\n{value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)}")


def lint(sid, html):
    tags = re.findall(r"<([a-zA-Z][\w-]*)", html)
    marks = sum(1 for t in tags if t in ("span", "b", "i", "u", "a"))
    widest = 0
    for block in re.findall(r'<p class="mono">(.*?)</p>', html, flags=re.S):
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
    print(f"{sid:16} elements {len(tags):3}  marks {marks:3}  div depth {max_depth}  "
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
    shutil.copy(HERE / "deck.css", DECK / "deck.css")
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


def cmd_office():
    if not (HERE / "office" / "node_modules").is_dir():
        sys.exit("office: run `npm install` in office/ first")
    subprocess.run(["node", str(HERE / "office" / "export.js"), *sys.argv[2:]], cwd=HERE, check=True)


if __name__ == "__main__":
    {"nb": cmd_nb, "run": cmd_run, "deck": cmd_deck, "office": cmd_office}[sys.argv[1]]()
