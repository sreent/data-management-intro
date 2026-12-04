#!/usr/bin/env python3
"""Build the JSON and MongoDB code-along notebook and its slides from foundation_content.py.

  python build_foundation.py nb     write the notebook (no outputs) beside this folder, and a test copy
                                    in out/foundation-test
  python build_foundation.py run    run the test copy against a local MongoDB server; save
                                    foundation-outputs.json
  python build_foundation.py deck   write the slide files to out/foundation-deck/project, using
                                    foundation-outputs.json
  python build_foundation.py office write those slides as a PowerPoint file and a PDF beside the notebook

The code-along of the week before Topic 6's Document Modelling code-along (build.py), on the
shop from Topics 2 to 5 as documents. It uses the same kit (kit.py), in a process of its own.
A numbered step such as "2.3" is one code cell; its slide shows that cell's code, C["2.3"],
and the output recorded by the last `run`, O["2.3"], so no output on a slide is typed by hand.

`run` needs MongoDB 4.4 on localhost:27017 and the packages in requirements.txt. In the test
copy, the Colab install cell is replaced by its `test=` stand-in, and each cell with blanks
runs its completed code.

The files in out/foundation-deck/project are the project/ folder of the Slides artifact.
`office` runs office/export.js, as build.py does, with this deck's folder and file name.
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
NAME = "06a-code-along-json-and-mongodb"
NB_PATH = HERE.parent / f"{NAME}.ipynb"
OUTPUTS = HERE / "foundation-outputs.json"
TEST_DIR = HERE / "out" / "foundation-test"
DECK = HERE / "out" / "foundation-deck" / "project"

sys.path.insert(0, str(HERE))
import kit  # noqa: E402

kit.TOPIC = "Topic 6 · JSON and MongoDB"
import foundation_content as content  # noqa: E402

NB_META = {
    "colab": {"name": "Topic 6 Code-Along — JSON and MongoDB", "provenance": []},
    "kernelspec": {"name": "python3", "display_name": "Python 3"},
    "language_info": {"name": "python"},
}

DECK_TITLE = "Topic 6 — JSON and MongoDB (code-along lecture)"
CREATED_AT = "2026-12-04T06:21:50Z"
OCEAN = {"title": "Ocean", "namespace": "ocean",
         "artifact": "https://claude.ai/artifact/7yhTLKHVvpGbW3FwhiMbmV",
         "version": "1794763511-e85f", "copiedAt": "2026-12-04T06:21:50Z"}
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
    env = dict(os.environ, DECK_PROJECT=str(DECK), DECK_OUT=str(HERE.parent / NAME))
    subprocess.run(["node", str(HERE / "office" / "export.js"), *sys.argv[2:]], cwd=HERE, env=env, check=True)


if __name__ == "__main__":
    {"nb": cmd_nb, "run": cmd_run, "deck": cmd_deck, "office": cmd_office}[sys.argv[1]]()
