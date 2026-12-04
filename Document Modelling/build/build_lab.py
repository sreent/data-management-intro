#!/usr/bin/env python3
"""Build the Topic 6 lab notebook from lab_content.py.

  python build_lab.py nb    write the lab notebook (no outputs) beside this folder, and a test copy in out/lab-test
  python build_lab.py run   run the test copy against a local MongoDB server; save lab-outputs.json and print it

The lab uses the code-along's kit (kit.py) and data (seed.py), in a process of its
own: build.py builds the code-along. In the test copy, each cell with blanks runs
its completed code, the Colab install cell is replaced by a stand-in, and check
cells test that each checkpoint rebuilds what the steps before it built.

`run` needs MongoDB 4.4 on localhost:27017 and the packages in requirements.txt.
"""
import json
import sys
from pathlib import Path

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

HERE = Path(__file__).resolve().parent
NB_PATH = HERE.parent / "06-lab-document-modelling.ipynb"
OUTPUTS = HERE / "lab-outputs.json"
TEST_DIR = HERE / "out" / "lab-test"

sys.path.insert(0, str(HERE))
import lab_content  # noqa: E402

NB_META = {
    "colab": {"name": "Topic 6 Lab — Document Modelling", "provenance": []},
    "kernelspec": {"name": "python3", "display_name": "Python 3"},
    "language_info": {"name": "python"},
}


def make_nb(test):
    nb = new_notebook(metadata=NB_META)
    labels = {}
    for c in lab_content.CELLS:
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
    print(f"lab notebook: {len(nb.cells)} cells -> {NB_PATH.name}")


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


if __name__ == "__main__":
    {"nb": cmd_nb, "run": cmd_run}[sys.argv[1]]()
