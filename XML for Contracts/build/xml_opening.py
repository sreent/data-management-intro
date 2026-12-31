"""XML for Contracts code-along — the notebook's title and setup cells, and the opening slides."""
import re

from kit import (CELLS, SECTIONS, slide_fn, md, code, expect, panel_code, panel_out, turn, ASK,
                 FILL, slide, esc)
from xml_data import helpers_files, lines_of, find_line, xmllint, wrap, FILES, TEXT
from xml_checks import CHECKS_SRC

NAME = "07-code-along-xml-for-contracts"
for _uri, _file in [("urn:oasis:names:specification:ubl:schema:xsd:Invoice-2", "invoice-ubl.xml"),
                    ("urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2", "invoice-ubl.xml"),
                    ("urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2", "invoice-ubl.xml"),
                    ("http://www.tei-c.org/ns/1.0", "castlist.xml")]:
    assert f'"{_uri}"' in TEXT[_file], (_uri, _file)
COLAB_URL = ("https://colab.research.google.com/github/sreent/data-management-intro/"
             f"blob/main/XML%20for%20Contracts/{NAME}.ipynb")

CELLS.extend([
    md(f'<a href="{COLAB_URL}" target="_parent"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open In Colab"/></a>'),
    md(r'''
# Topic 7 Code-Along — XML for Contracts: Kopi Tech's Invoice

This notebook goes with the XML for Contracts lecture. Each step on a slide has a number, such as **▶ 2.3**; the cell with the same heading here is the one to run. Run the cells in order, from the top.

**Kopi Tech** is a small Singapore company that sells cloud hosting and IT support. Every month it sends an invoice to its customer, Marina Bay Trading Co. Kopi Tech's billing service keeps each invoice as JSON, like the JSON documents in Topic 6. But Kopi Tech registered for GST in May 2026, and since then IRAS, Singapore's tax authority, requires its invoice data to go through InvoiceNow, Singapore's Peppol e-invoicing network. The network accepts only XML that meets a schema it publishes. Kopi Tech cannot change that schema; it has to follow it.

- **Part 1** reads the invoice as XML: elements, attributes and text, and the rules that every XML file must follow.
- **Part 2** checks it against the schema, an XSD: why the network rejected Kopi Tech's first try, and what a DTD would have missed.
- **Part 3** reads the invoice with XPath, and finds the error that the schema could not.
- **Part 4** reads the invoice in its real Peppol form, where every name is in a namespace; then a play in TEI, and its schema in RelaxNG.
- **The close** answers today's question and asks when to use XML or JSON. The **practice** after it, for after the lecture, has questions in the style of the past papers.

**How the code-along works**

- The slides tell the story. A few times in each part, a slide marked **Your turn** starts a short block of cells to run. Each block has a heading here, such as *Your turn: 1.1–1.2*, and each cell's heading matches the step number on the slide.
- Some cells ask a question under **Before you run**. Write your answer down, then run the cell.
- Some cells have blanks, `___`, under **Fill in the blanks**: the part of the XML or XPath that the step is about. Work it out, then run the cell; while a blank is left, the cell only prints a reminder. Stuck? The collapsed **Answer** under the cell has the completed code, and why.
- Under each cell, an **Expected** line or a collapsed **Answer** tells you what you should see. The slides show the results we discuss.

**If you fall behind, or Colab restarts:** run the two Setup cells again. They write every file the lecture uses, and no later cell changes those files, so you can go on from where the class is.

**Time budget:** Opening and setup ~10 min | Part 1 ~25 min | Part 2 ~35 min | Break 30 min | Part 3 ~35 min | Part 4 ~20 min | Close ~15 min | **Total 2 h 50 min, including the break** | After the lecture: Practice ~30 min

**Tools required:** Google Colab, with `xmllint` (through the `%%xpath` magic of `cellspell`) and Python's `lxml`

---

## Setup

Run these two cells now, while the opening slides are on. They take about a minute.

**Cell 1 — Install `xmllint` and the `%%xpath` magic:**
'''),
    code(r'''
# Topic 7 — XML for Contracts: Code-Along
!apt-get update -qq && apt-get install -y -qq libxml2-utils > /dev/null 2>&1
!pip install -q "cellspell[xpath] @ git+https://github.com/sreent/jupyter-query-magics.git" lxml
%load_ext cellspell.xpath
''', label="setup-1", test=r'''
%load_ext cellspell.xpath
'''),
    expect("`✓ xpath spell loaded — %xpath, %%xpath`"),
    md("**Cell 2 — Helpers** (run it once; you don't need to read it):"),
    code(r'''
#@title Cell 2 — Helpers (run once; no need to read)
from pathlib import Path

# The files the lecture uses, from the course repository's resources/ folder: e-invoicing/kopitech/,
# movie-kg/films.xml and tei/. Running this cell writes them afresh, into Colab's working folder.
''' + helpers_files() + r'''

for name, text in FILES.items():
    Path(name).write_text(text, encoding="utf-8")

# The namespaces of Part 4, so that a cell can write --ns cbc={CBC}
INV = "urn:oasis:names:specification:ubl:schema:xsd:Invoice-2"
CAC = "urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2"
CBC = "urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2"
TEI = "http://www.tei-c.org/ns/1.0"

# A cell that still has blanks (three underscores) prints a reminder instead of running
BLANK = "_" * 3

def _blanks_first(lines):
    if any(BLANK in line for line in lines):
        return [f"print('This cell still has blanks ({BLANK}). Fill them in, then run it again.')\n"]
    return lines

_shell = get_ipython()
_shell.input_transformers_cleanup[:] = [t for t in _shell.input_transformers_cleanup
                                        if getattr(t, "__name__", "") != "_blanks_first"]
_shell.input_transformers_cleanup.append(_blanks_first)
''' + CHECKS_SRC + r'''
print(f"Helpers ready: {len(FILES)} files written.")
''', label="setup-2", form=True),
    expect(f"`Helpers ready: {len(FILES)} files written.`"),
])

SECTIONS["s0"] = {"description": "Opening: Kopi Tech's rejected invoice, where XML is used today, and the plan",
                  "start": "cover"}


@slide_fn
def cover(C, O):
    start = find_line("invoice.xml", "<InvoiceLine>")
    first_line = [line[4:] for line in lines_of("invoice.xml", start, start + 5)]
    assert first_line[0] == "<InvoiceLine>" and first_line[-1] == "</InvoiceLine>", first_line
    body = f'''
<div class="cover-grid">
<div class="cover-text">
<div class="bar"></div>
<p class="eyebrow">Data Models · Topic 7 · Code-along lecture</p>
<h1>XML for Contracts</h1>
<p class="sub">Write an invoice in XML, check it against a schema, and read it with XPath</p>
<p class="byline">Tarapong Sreenuch</p>
</div>
{panel_code(first_line, lang="xml", cls="cover-code")}
</div>'''
    return slide("cover", body=body, cls="opener", footer=False, notes="""
Today’s case is Kopi Tech, a small company that sells cloud hosting and IT support, and its monthly invoice to Marina Bay Trading Co. Inside Kopi Tech, the invoice is JSON. To send it, Kopi Tech must use XML that meets a schema published by the e-invoicing network. On the right is one line of that invoice. Today: what XML is, how a schema checks it, how XPath reads it, and the real format with its namespaces.""")


@slide_fn
def how(C, O):
    body = f'''
<p class="note">Open <b>{NAME}.ipynb</b> in Colab now and run the two Setup cells. They take about a minute.</p>
<div class="cards four">
<div class="card">{turn("1.1", "1.2")}<h3>Run in short blocks</h3><p class="body">A “Your turn” slide starts a block: a few cells to run. ▶ 1.2 is the cell headed ▶ 1.2. Between blocks, just listen.</p></div>
<div class="card">{ASK}<h3>Answer, then run</h3><p class="body">Some cells ask a question first. Write your answer down, then run the cell and compare.</p></div>
<div class="card">{FILL}<h3>Work it out, then run</h3><p class="body">Some cells have blanks, ___: the XML or XPath the step is about. Stuck? Open the Answer under the cell.</p></div>
<div class="card"><h3>Fell behind?</h3><p class="body">Run the Setup cells again: they write every file the lecture uses. The slides show each block’s results too.</p></div>
</div>'''
    return slide("how", eyebrow="Before we start", title="How the code-along works", body=body, notes="""
Give them a minute for Setup: cell 1 installs xmllint and the %%xpath magic, cell 2 writes the files: the invoice in JSON and in XML, the schema, and a few more.

It works as in Topic 6: the slides, then a short block of cells, then we talk about the results. Today more cells have blanks than in Topic 6, and each blank is the point of its step: a tag, a rule, a path. If someone’s Colab fails, they can follow the slides, which show each result we talk about.""")


@slide_fn
def question(C, O):
    body = '''
<div class="cols">
<div class="grow stack">
<p class="eyebrow">Last week</p>
<p class="lede">RideLink’s teams wrote their own contract for the user profile, in JSON Schema, and could change it when they needed to.</p>
</div>
<div class="card quote">
<p class="label">Last week’s last slide</p>
<p class="quote-text">“Then Topic 7: contracts between companies, written in XML.”</p>
</div>
</div>
<p class="eyebrow">Today’s question</p>
<h2 class="statement">Kopi Tech must send its invoices in a format that someone else sets. How does it find out what the format requires, and check each invoice before it sends it?</h2>'''
    return slide("question", body=body, cls="opener", notes="""
Last week the contract belonged to the company: RideLink’s profile team wrote it and could change it, step by step, with the teams that read the profile. Today the company does not own the format. Kopi Tech’s invoices must go through InvoiceNow, and the network publishes the schema. Kopi Tech cannot ask for a change.

Parts 1 and 2 answer the first half of the question: what XML is, and how to read the schema that says what is allowed. Parts 3 and 4 answer the second half: reading and checking invoices with XPath, in the real format.""")


@slide_fn
def rejected(C, O):
    # The same check that Part 2 runs (2.2), on the same files, by the same tool
    raw = xmllint("--noout", "--schema", "invoice.xsd", "first-try.xml")
    messages = [re.sub(r"^first-try\.xml:(\d+): element \w+: Schemas validity error : ", r"line \1: ", line)
                for line in raw.split("\n") if "validity error" in line]
    assert len(messages) == 5, raw
    body = f'''
<p class="lede">Kopi Tech registered for GST in May 2026. Since then, IRAS requires its invoice data to go through InvoiceNow, Singapore’s Peppol network, which checks each invoice against a schema it publishes. Kopi Tech’s first invoice came back with these messages:</p>
{panel_out(wrap(chr(10).join(messages), 104), label="Rejected: invoice KT-2026-0042")}
<p class="note">Every tag in the file is closed, so the file is well-formed XML. It fails the schema.</p>'''
    return slide("rejected", eyebrow="The problem", title="The network rejects Kopi Tech’s invoice",
                 body=body, notes="""
These are the messages that a schema validator prints for Kopi Tech’s first file; we run the same check in Part 2. There are five errors, and none of them is a mistake in XML syntax: a date in the wrong form, a missing company number, two amounts in the wrong order, a payment code the network does not know, and an element it does not expect.

The rule behind the story is real: IRAS has required InvoiceNow for new voluntary GST registrants since April 2026 (newly incorporated companies since November 2025), and is extending it to every GST-registered business by April 2031. Strictly, the rule is about sending the invoice data to IRAS; the e-invoice to the customer goes through the same network.

Do not explain the messages yet. By the end of Part 2, each one has a name, a rule in the schema, and a cause in Kopi Tech’s JSON.""")


@slide_fn
def where(C, O):
    rows = [
        ("Bank payments", "ISO 20022", "Swift moved cross-border payments to it on 22 November 2025"),
        ("E-invoices", "Peppol (UBL)", "Singapore: InvoiceNow, for GST-registered businesses step by step to 2031. "
                                       "Belgium: every B2B invoice from 2026"),
        ("Filings and health records", "XBRL, HL7 CDA", "The regulator or standards body publishes the schema"),
        ("Documents", "Office files, SVG, EPUB; TEI, MARCXML", "A .docx is a zip of XML files; scholarly editions use TEI, and library catalogues MARCXML"),
        ("APIs and apps", "JSON (Topic 6)", "What new services and apps send each other"),
    ]
    trs = "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td><td>{esc(c)}</td></tr>" for a, b, c in rows)
    body = ('<table class="t">'
            '<tr class="thead"><th style="width:24%">Where</th><th style="width:26%">Format</th>'
            '<th style="width:50%">Now</th></tr>' + trs + "</table>"
            '<p class="note">Where a law or a standard sets the format, the schema is published in advance, and every sender must follow it.</p>')
    return slide("where", eyebrow="Background", title="Where XML is used today",
                 body=body, notes="""
Most new APIs and apps send JSON. XML stays where a regulator or an industry standard set the format, because changing it would mean changing it for everyone at once.

Payments: ISO 20022 is XML. Swift ended the old message format for cross-border payments on 22 November 2025; it reported that 97% of payment instructions were already ISO 20022 the day before. E-invoices: Peppol uses UBL, which is XML. Singapore’s IRAS has required InvoiceNow for newly incorporated companies that register for GST voluntarily since November 2025, for all new voluntary registrants since April 2026, and is extending it to every GST-registered business by April 2031. Belgium made Peppol invoices mandatory for B2B from 1 January 2026.

Documents: every .docx, .xlsx and .pptx is a zip of XML files. The past exam papers use document XML: TEI cast lists, MEI music, MARC library records in XML.""")


@slide_fn
def plan(C, O):
    rows = [
        ("1", "Parse: one invoice, written as XML", "25"),
        ("2", "Validate: why the network rejected the invoice, and the schema that says so", "35"),
        ("", "Break", "30"),
        ("3", "Extract: read the invoice with XPath, and find the error the schema missed", "35"),
        ("4", "The real format: a Peppol invoice, and namespaces", "20"),
        ("", "Close: when to use XML or JSON, and where each check belongs", "15"),
    ]
    trs = []
    for part, q, mins in rows:
        cls = ' class="band"' if q == "Break" else ""
        trs.append(f"<tr{cls}><td>{part}</td><td>{esc(q)}</td><td>{mins}</td></tr>")
    body = ('<table class="t">'
            '<tr class="thead"><th style="width:10%">Part</th><th style="width:76%">What</th>'
            '<th style="width:14%;text-align:right">Minutes</th></tr>'
            + "".join(trs) + "</table>")
    return slide("plan", eyebrow="Plan", title="Plan for today", body=body, notes="""
The parts follow what any system does with a document it receives: parse it, check it against the schema, then take out what it needs. Part 4 reads and checks two real formats, a Peppol invoice and a TEI play, where namespaces are the new difficulty. The minutes are estimates; Parts 2 and 3 matter most.""")
