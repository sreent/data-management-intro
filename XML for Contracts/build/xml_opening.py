"""XML for Contracts code-along — the notebook's title and setup cells, and the opening slides."""
import re

from kit import (CELLS, SECTIONS, slide_fn, md, code, expect, panel_code, panel_out, turn, ASK,
                 FILL, slide, esc)
from xml_data import helpers_files, lines_of, xmllint, wrap, FILES
from xml_checks import CHECKS_SRC

NAME = "07-code-along-xml-for-contracts"
COLAB_URL = ("https://colab.research.google.com/github/sreent/data-management-intro/"
             f"blob/main/XML%20for%20Contracts/{NAME}.ipynb")

CELLS.extend([
    md(f'<a href="{COLAB_URL}" target="_parent"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open In Colab"/></a>'),
    md(r'''
# Topic 7 Code-Along — XML for Contracts: RideLink's Invoice

This notebook goes with the XML for Contracts lecture. Each step on a slide has a number, such as **▶ 2.3**; the cell with the same heading here is the one to run. Run the cells in order, from the top.

**RideLink**, the super-app from Topic 6, sends Marina Bay Trading Co. a monthly invoice for its staff's rides. Inside RideLink, the billing service keeps that invoice as JSON, as the app's other services keep their data. But the invoice leaves through InvoiceNow, Singapore's Peppol e-invoicing network, which accepts only XML that passes a schema published in advance. RideLink cannot change that contract; it has to meet it.

- **Part 1** reads the invoice as XML: elements, attributes and text, and the rules every parser checks first.
- **Part 2** checks it against the contract, an XSD: why the network rejected RideLink's first try, and what a DTD would have missed.
- **Part 3** reads the invoice with XPath, and finds the error that the schema could not.
- **Part 4** queries the invoice in its real Peppol form, where every name is in a namespace.

**How the code-along works**

- The slides tell the story. A few times in each part, a slide marked **Your turn** starts a short block of cells to run. Each block has a heading here, such as *Your turn: 1.1–1.2*, and each cell's heading matches the step number on the slide.
- Some cells ask a question under **Before you run**. Write your answer down, then run the cell.
- Some cells have blanks, `___`, under **Fill in the blanks**: the part of the XML or XPath that the step is about. Work it out, then run the cell; while a blank is left, the cell only prints a reminder. Stuck? The collapsed **Answer** under the cell has the completed code, and why.
- Under each cell, an **Expected** line or a collapsed **Answer** tells you what you should see. The slides show the results we discuss.

**If you fall behind, or Colab restarts:** run the two Setup cells again. They write every file the lecture uses, and no later cell changes those files, so you can go on from where the class is.

**Time budget:** Opening and setup ~10 min | Part 1 ~25 min | Part 2 ~35 min | Break 30 min | Part 3 ~35 min | Part 4 ~20 min | Close ~15 min | **Total 2 h 50 min, including the break**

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

# The files the lecture uses, from the course repository's resources/ folder: e-invoicing/ridelink/,
# movie-kg/films.xml and tei/. Running this cell writes them afresh, into Colab's working folder.
''' + helpers_files() + r'''

for name, text in FILES.items():
    Path(name).write_text(text, encoding="utf-8")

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

SECTIONS["s0"] = {"description": "Opening: RideLink's rejected invoice, where XML is used now, and the plan",
                  "start": "cover"}


@slide_fn
def cover(C, O):
    first_line = [line[4:] for line in lines_of("invoice.xml", 16, 20)]
    assert first_line[0] == "<InvoiceLine>", first_line
    body = f'''
<div class="cover-grid">
<div class="cover-text">
<div class="bar"></div>
<p class="eyebrow">Data Models · Topic 7 · Code-along lecture</p>
<h1>XML for Contracts</h1>
<p class="sub">RideLink’s invoice has to pass a schema it does not own: write it, check it against the contract, and read it</p>
<p class="byline">Tarapong Sreenuch</p>
</div>
{panel_code(first_line, lang="xml", cls="cover-code")}
</div>'''
    return slide("cover", body=body, cls="opener", footer=False, notes="""
RideLink, the super-app from Topic 6, again. Inside, its services speak JSON. Today one document leaves the company: the monthly invoice to a corporate client, which goes through a national e-invoicing network that accepts only XML meeting a published schema. On the right, one line of that invoice. Today: what XML is, how a schema checks it, how XPath reads it, and the real format with its namespaces.""")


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
    return slide("how", eyebrow="Before we start", title="Today you code along in Colab", body=body, notes="""
Give them a minute for Setup: cell 1 installs xmllint and the %%xpath magic, cell 2 writes the files: the invoice in JSON and in XML, the schema, and a few more.

The rhythm is Topic 6’s: story on the slides, a short block of cells, then we talk about what came out. Today more cells have blanks than in Topic 6, and the blanks are the point of each step: the tag, the rule, the path. If someone’s Colab fails, they can follow from the slides, which show each result we talk about.""")


@slide_fn
def question(C, O):
    body = '''
<div class="cols">
<div class="grow stack">
<p class="eyebrow">Last week</p>
<p class="lede">Inside RideLink, the teams wrote their own contract for the user profile, in JSON Schema, and changed it in steps. They owned the shape.</p>
</div>
<div class="card quote">
<p class="label">Last week’s close</p>
<p class="quote-text">“In Topic 7, RideLink follows a contract it cannot change”</p>
</div>
</div>
<p class="eyebrow">Today’s question</p>
<h2 class="statement">The invoice format belongs to someone else. How does RideLink find out what the contract demands, and get every invoice accepted?</h2>'''
    return slide("question", body=body, cls="opener", notes="""
Last week the contract was RideLink’s own: the profile team wrote it, and could change it in steps with the teams that read the profile. Today RideLink is the one that has to adapt. Its corporate clients want their invoices through InvoiceNow, and the network publishes the schema: RideLink cannot ask for a change, or a delay.

Parts 1 and 2 answer the first half: what XML is, and how to read the schema that says what is allowed. Parts 3 and 4 the second: reading invoices with XPath, in the real format.""")


@slide_fn
def rejected(C, O):
    # The same check that Part 2 runs (2.2), on the same files, by the same tool
    raw = xmllint("--noout", "--schema", "invoice.xsd", "first-try.xml")
    messages = [re.sub(r"^first-try\.xml:(\d+): element \w+: Schemas validity error : ", r"line \1: ", line)
                for line in raw.split("\n") if "validity error" in line]
    assert len(messages) == 5, raw
    body = f'''
<p class="lede">RideLink’s export code turns the March invoice into XML and sends it through InvoiceNow, Singapore’s Peppol network. The network checks every invoice against the schema it publishes, and sends back:</p>
{panel_out(wrap(chr(10).join(messages), 104), label="Rejected: invoice RL-2025-03-0042")}
<p class="note">Every tag in the file is closed: it is well-formed XML. What it fails is the contract.</p>'''
    return slide("rejected", eyebrow="The problem", title="31 March: the network rejects RideLink’s invoice",
                 body=body, notes="""
These are the messages that a schema validator prints for RideLink’s first file; we run the same check in Part 2. Five errors, and none of them is a typo in the XML syntax: a date in the wrong form, a missing company number, two amounts in the wrong order, a payment code the network does not know, and an element it does not expect.

Don’t explain them yet. By the end of Part 2, each one will have a name, a rule in the schema, and a cause back in RideLink’s JSON.""")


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
            '<p class="note">Where a law or a standard fixes the format, the schema is published in advance, and every sender must meet it.</p>')
    return slide("where", eyebrow="Where XML is now", title="JSON for apps; XML where a standard fixes the format",
                 body=body, notes="""
Most new APIs and apps send JSON, as RideLink’s services do. XML holds on where a regulator or an industry standard fixed the format, and changing it means changing it for everyone at once.

Payments: ISO 20022 is XML. Swift ended the old message format for cross-border payments on 22 November 2025; it reported that 97% of payment instructions were already ISO 20022 the day before. E-invoices: Peppol uses UBL, which is XML. Singapore’s IRAS has required InvoiceNow for new voluntary GST registrants since November 2025 and April 2026, and is extending it to every GST-registered business by April 2031. Belgium made Peppol invoices mandatory for B2B from 1 January 2026.

Documents: every .docx, .xlsx and .pptx is a zip of XML files. The past exam papers use document XML: TEI cast lists, MEI music, MARC library records in XML.""")


@slide_fn
def plan(C, O):
    rows = [
        ("1", "Parse: one invoice, written as XML", "25"),
        ("2", "Validate: why the network rejected it, and the contract that says so", "35"),
        ("", "Break", "30"),
        ("3", "Extract: read the invoice with XPath, and find what the schema missed", "35"),
        ("4", "The real format: Peppol’s invoice, and namespaces", "20"),
        ("", "Close: XML or JSON, and where each check belongs", "15"),
    ]
    trs = []
    for part, q, mins in rows:
        cls = ' class="band"' if q == "Break" else ""
        trs.append(f"<tr{cls}><td>{part}</td><td>{esc(q)}</td><td>{mins}</td></tr>")
    body = ('<table class="t">'
            '<tr class="thead"><th style="width:10%">Part</th><th style="width:76%">What</th>'
            '<th style="width:14%;text-align:right">Minutes</th></tr>'
            + "".join(trs) + "</table>")
    return slide("plan", eyebrow="Plan", title="Parse, validate, extract, then the real format", body=body, notes="""
The parts follow what any system does with a document from outside: parse it, validate it against the contract, then extract what it needs. Part 4 does it all again on the real Peppol format, where namespaces are the new difficulty. The minutes are estimates; Parts 2 and 3 are the ones to protect.""")
