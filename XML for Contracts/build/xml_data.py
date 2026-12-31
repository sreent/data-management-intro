"""The files the Topic 7 code-along uses, read from the course repository's resources/ folder.

The notebook's Setup cell writes the same files into Colab's working folder (helpers_files), so the
notebook needs no download, and the slides show the files' own lines (TEXT, lines_of).
"""
import re
import subprocess
import tempfile
import textwrap
from pathlib import Path

RES = Path(__file__).resolve().parents[2] / "resources"

# name in the notebook's folder -> the file in resources/
FILES = {
    "invoice.json": RES / "e-invoicing" / "kopitech" / "invoice.json",
    "first-try.xml": RES / "e-invoicing" / "kopitech" / "first-try.xml",
    "second-try.xml": RES / "e-invoicing" / "kopitech" / "second-try.xml",
    "invoice.xml": RES / "e-invoicing" / "kopitech" / "invoice.xml",
    "invoice.xsd": RES / "e-invoicing" / "kopitech" / "invoice.xsd",
    "invoice.dtd": RES / "e-invoicing" / "kopitech" / "invoice.dtd",
    "br-co-10.sch": RES / "e-invoicing" / "kopitech" / "br-co-10.sch",
    "invoice-ubl.xml": RES / "e-invoicing" / "kopitech" / "invoice-ubl.xml",
    "films.xml": RES / "movie-kg" / "films.xml",
    "castlist.xml": RES / "tei" / "castlist.xml",
    "castlist.rng": RES / "tei" / "castlist.rng",
}

TEXT = {name: path.read_text(encoding="utf-8") for name, path in FILES.items()}


def lines_of(name, first=1, last=None):
    """Lines first..last (1-based, inclusive) of one of the files, for a slide."""
    lines = TEXT[name].rstrip("\n").split("\n")
    return lines[first - 1:(last or len(lines))]


def find_line(name, text, start=1):
    """The 1-based number of the first line, from `start` on, that contains `text`."""
    lines = TEXT[name].split("\n")
    return next(i + 1 for i in range(start - 1, len(lines)) if text in lines[i])


def error_lines():
    """The lines of first-try.xml where the schema validator reports its five errors, in order: the
    date, the customer's Address (where CompanyID is missing), TaxAmount, PaymentMethodCode, Notes."""
    return [find_line("first-try.xml", "<IssueDate>"),
            find_line("first-try.xml", "<Address>", find_line("first-try.xml", "<Customer>")),
            find_line("first-try.xml", "<TaxAmount"),
            find_line("first-try.xml", "<PaymentMethodCode>"),
            find_line("first-try.xml", "<Notes>")]


def helpers_files():
    """Python source for the Setup cell: a FILES dictionary with each file's text."""
    out = ["FILES = {"]
    for name, text in TEXT.items():
        assert "'''" not in text and "\\" not in text, name
        out.append(f"    {name!r}: '''{text}''',")
    out.append("}")
    return "\n".join(out)


def xmllint(*args):
    """Run xmllint on copies of the files, as the notebook's folder holds them; return what it prints.
    For the opening slide, which shows the network's messages before Part 2 runs the same check."""
    with tempfile.TemporaryDirectory() as tmp:
        for name, text in TEXT.items():
            (Path(tmp) / name).write_text(text, encoding="utf-8")
        run = subprocess.run(["xmllint", *args], cwd=tmp, capture_output=True, text=True)
    return (run.stdout + run.stderr).strip()


def wrap(text, width):
    """Each line of `text` longer than `width` characters, cut at spaces; the cut-off part goes on
    under the line's own text, after its "line N: " prefix, so a slide shows the whole message."""
    out = []
    for line in text.split("\n"):
        if len(line) <= width:
            out.append(line)
            continue
        m = re.match(r"line \d+: ", line)
        hang = " " * (len(m.group(0)) if m else 2)
        out.extend(textwrap.wrap(line, width, subsequent_indent=hang,
                                 break_long_words=False, break_on_hyphens=False))
    return "\n".join(out)
