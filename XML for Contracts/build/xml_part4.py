"""XML for Contracts code-along, Part 4 — The real format: a Peppol invoice, and namespaces."""
from kit import (CELLS, SECTIONS, slide_fn, md, code, block, step, expect, answer, blank_code,
                 fill_answer, panel_code, panel_answer, panel_out, recap, turn, run, pill, ASK, FILL, slide, esc)
from xml_data import TEXT, lines_of, find_line

P4 = "Part 4 · The real format"


def turn_one(label):
    """The run-block cue for a block of one cell."""
    return pill("turn", f"Your turn: {label}", "Code")

# The cells with blanks, and what fills them
ID_DONE = "%%xpath --ns inv={INV} --ns cbc={CBC} invoice-ubl.xml\n/inv:Invoice/cbc:ID/text()"
ID_BLANKS = "%%xpath --ns ___ --ns cbc={CBC} invoice-ubl.xml\n/___/cbc:ID/text()"
ID_ANSWERS = ["inv={INV}", "inv:Invoice"]

ROLE_DONE = "%%xpath --ns tei={TEI} castlist.xml\n//tei:castItem/tei:role/text()"
ROLE_BLANKS = "%%xpath --ns tei={TEI} castlist.xml\n//___/___/text()"
ROLE_ANSWERS = ["tei:castItem", "tei:role"]

ITEM_BLANKS = ("%%writefile polonius.xml\n"
               '<castList xmlns="http://www.tei-c.org/ns/1.0">\n'
               "  <castItem>\n"
               "    ___\n"
               "  </castItem>\n"
               "</castList>")
ITEM_ANSWERS = ["<roleDesc>Lord Chamberlain</roleDesc>"]
ITEM_DONE = ITEM_BLANKS.replace("___", ITEM_ANSWERS[0])

# Excerpts of the files, as the files write them
ROOT = lines_of("invoice-ubl.xml", 2, 6) + ["  …"]
assert ROOT[0].startswith('<Invoice xmlns="urn:oasis:names:specification:ubl:schema:xsd:Invoice-2"'), ROOT
assert ROOT[3].strip() == "<cbc:ID>KT-2026-0042</cbc:ID>", ROOT

_total = find_line("invoice-ubl.xml", "<cac:LegalMonetaryTotal>")
_line = find_line("invoice-ubl.xml", "<cac:InvoiceLine>")
_line_end = find_line("invoice-ubl.xml", "</cac:InvoiceLine>", _line)
TOTAL_AND_LINE = [l[2:] for l in lines_of("invoice-ubl.xml", _total, _line_end)]
assert _line == _total + 4 and TOTAL_AND_LINE[-1] == "</cac:InvoiceLine>", TOTAL_AND_LINE
LINE = TOTAL_AND_LINE[4:]
assert LINE[0] == "<cac:InvoiceLine>" and any("<cbc:LineExtensionAmount" in l for l in LINE), LINE

CAST = TEXT["castlist.xml"].rstrip("\n").split("\n")[1:]
assert CAST[0] == '<castList xmlns="http://www.tei-c.org/ns/1.0">' and CAST[-1] == "</castList>", CAST
_ophelia = find_line("castlist.xml", '<role xml:id="Ophelia">') - 1
CAST_SLIDE = [CAST[0], "  …"] + lines_of("castlist.xml", _ophelia, _ophelia + 3) + ["  …"]
assert CAST_SLIDE[2].strip() == "<castItem>" and "<name>Polonius</name>" in CAST_SLIDE[4], CAST_SLIDE

RNG = TEXT["castlist.rng"].rstrip("\n").split("\n")
for _word in ("<oneOrMore>", "<optional>", "<zeroOrMore>", "<mixed>"):
    assert _word in TEXT["castlist.rng"], _word


def fence(lines):
    return "```xml\n" + "\n".join(lines) + "\n```"


CELLS.extend([
    md(r'''
---

## Part 4 — The real format: a Peppol invoice, and namespaces (~25 min)

The invoice in Parts 1 to 3 used short, simple names, so that the ideas came first. On the network, Kopi Tech's invoice is written in **UBL** (Universal Business Language), the XML format of Peppol invoices. `invoice-ubl.xml` is the same invoice in UBL, shortened: a real one has more elements.

In UBL, every element is in a **namespace**: a URI (Uniform Resource Identifier) that names a vocabulary, so that two vocabularies can use the same name without mixing them up. The root element declares the namespaces:

| In the root | Means |
|---|---|
| `xmlns:cbc="urn:...CommonBasicComponents-2"` | the names with `cbc:` are in this namespace: single values, such as `cbc:ID` |
| `xmlns:cac="urn:...CommonAggregateComponents-2"` | the names with `cac:` are in this namespace: groups of elements, such as `cac:InvoiceLine` |
| `xmlns="urn:...Invoice-2"` | the **default namespace**: the names with no prefix are in it |

A query must name the namespaces too. `%%xpath --ns prefix=URI file` binds a prefix to a namespace, for that query. The Helpers cell stored the URIs of this part as `INV`, `CAC`, `CBC` and `TEI`, so a cell can write `--ns cbc={CBC}`.
'''),
    block("4.1", "4.2", "The Peppol invoice"),
    step("4.1", "Find the invoice number",
         body="The start of `invoice-ubl.xml` (`!cat invoice-ubl.xml` shows all of it):\n\n" + fence(ROOT) + "\n\n"
              "`--ns cbc={CBC}` binds the prefix `cbc`, so that the path can name `cbc:ID`.",
         ask="Will `/Invoice/cbc:ID/text()` find the invoice number?"),
    code("%%xpath --ns cbc={CBC} invoice-ubl.xml\n/Invoice/cbc:ID/text()", label="4.1"),
    answer("**No:** `(no results)`. In the file, `Invoice` has no prefix, but the root's `xmlns=\"...\"` puts it in "
           "the default namespace. In XPath 1.0, which `xmllint` and `lxml` use, a name without a prefix means a name "
           "in *no* namespace. So `/Invoice` looks for an `Invoice` in no namespace, and the file has none."),
    step("4.2", "Give the default namespace a prefix",
         body="To reach an element in the default namespace, a query binds a prefix of its own to that namespace, and "
              "writes the prefix on the element's step. The prefix does not have to appear in the file; the URI has "
              "to match.",
         task="a binding for the default namespace, written like `cbc={CBC}`; then the path's first step, with your "
              "prefix."),
    blank_code(ID_BLANKS, label="4.2", answers=ID_ANSWERS, done=ID_DONE),
    fill_answer("4.2", ID_BLANKS, "xpath",
                "`inv={INV}` binds the prefix `inv` to UBL's Invoice namespace, the URI in the root's `xmlns=\"...\"`. "
                "Any name works if the path uses the same one: `--ns ubl={INV}` with `/ubl:Invoice` gives the same "
                "result. `inv:Invoice` is then the root, in that namespace."),
    expect("`KT-2026-0042`."),

    md("### 4.3 · A prefix on every element name\n\nIn class, the lecturer runs 4.3 on the screen. Run it too."),
    step("4.3", "BR-CO-10 on the real invoice",
         body="UBL calls a line's amount `cbc:LineExtensionAmount`, the same name as the total of the lines. This part "
              "of the file has both:\n\n" + fence(TOTAL_AND_LINE) + "\n\n"
              "Each element name in the path below has the prefix that the file gives that element, and the path "
              "keeps only the amounts inside the lines."),
    code("%%xpath --ns cac={CAC} --ns cbc={CBC} invoice-ubl.xml\nsum(//cac:InvoiceLine/cbc:LineExtensionAmount)",
         label="4.3"),
    expect("`2000`: the four lines add up to the total, 2000.00, so this invoice passes BR-CO-10. An attribute with "
           "no prefix, such as `currencyID`, is in no namespace, so its step takes no prefix: "
           "`//cac:InvoiceLine/cbc:LineExtensionAmount/@currencyID`."),
    md("**Before you run:** with the same `--ns` options, what will `sum(//cbc:LineExtensionAmount)` give? Try it in "
       "a new cell."),
    answer("**4000.** `//cbc:LineExtensionAmount` finds five elements: the four lines' amounts, and the total, which "
           "has the same name and adds the same 2000 again. So the path must say “inside an `InvoiceLine`”."),
    md("### Your turn: 4.4 · A play in TEI"),
    step("4.4", "A play in TEI",
         body="TEI (Text Encoding Initiative) is the XML that scholars use for texts such as plays, letters and "
              "manuscripts, and the past papers use it. `castlist.xml` lists three roles from *Hamlet*:\n\n" + fence(CAST) + "\n\n"
              "Like `invoice-ubl.xml`, the file has a default namespace. `--ns tei={TEI}` binds the prefix `tei` to "
              "it. Write a path that finds the name of each role.",
         task="the two steps of the path."),
    blank_code(ROLE_BLANKS, label="4.4", answers=ROLE_ANSWERS, done=ROLE_DONE),
    fill_answer("4.4", ROLE_BLANKS, "xpath",
                "`tei:castItem` and `tei:role`. Each element name needs the prefix, though the file has none: the elements are "
                "in TEI's default namespace. Without the prefixes, `//castItem/role/text()` finds nothing. The April "
                "2021 mock paper asked why a stylesheet that matched `castItem` in a TEI cast list did not work: the "
                "namespace prefix was missing.\n\n**In the exam:** past papers often write paths without prefixes on "
                "files like this one, and their model answers give what the path is meant to select (September "
                "2022). Give that answer, and add in one line that XPath 1.0 needs a bound prefix. A namespace "
                "declaration, `xmlns=\"...\"`, is written like an attribute, and the April 2021 mock paper counts it as "
                "one; in XPath it is not an attribute node. So if a question asks for the attributes of such an "
                "element, list the others, and add in one line that `xmlns` declares a namespace, which XPath does "
                "not count as an attribute."),
    expect("`Hamlet`, `Ophelia` and `Laertes`. In the file, a `roleDesc` such as `daughter to <name>Polonius</name>` "
           "mixes text and an element. That is **mixed content**: common in documents, and awkward in JSON."),

    md("### After the lecture: 4.5–4.6 · A schema for the cast list\n\n"
       "In class, Part 4 ends at 4.4. Do these two steps after the lecture: they use a third schema language, RelaxNG."),
    step("4.5", "A castItem that the schema rejects",
         body="TEI's schemas are written in **RelaxNG**, a third schema language. `castlist.rng` is the schema for the "
              "cast list:\n\n" + fence(RNG) + "\n\n"
              "Read it as you read the DTD in Part 2: an element's children are listed in order, and `oneOrMore`, "
              "`optional` and `zeroOrMore` say how many. Polonius is missing from the cast list. Write a `castItem` "
              "for him that `castlist.rng` rejects: past papers ask for an element that a schema would not accept.",
         task="the inside of Polonius's `castItem`, with one mistake."),
    blank_code(ITEM_BLANKS, label="4.5", answers=ITEM_ANSWERS, done=ITEM_DONE),
    fill_answer("4.5", ITEM_BLANKS, "xml",
                "One answer: `<roleDesc>Lord Chamberlain</roleDesc>`, with no `role`. Any `castItem` that breaks a rule "
                "is a right answer; 4.6 shows whether yours does."),
    expect("`Writing polonius.xml` (`Overwriting polonius.xml` if you run it again)."),
    step("4.6", "Check it against the schema",
         body="`%xpath --rng` checks a file against a RelaxNG schema, as `--xsd` and `--dtd` did in Part 2. If it "
              "says `✗ Could not read the file`, `polonius.xml` was never written: run 4.5 first.",
         ask="Which rule in `castlist.rng` does your `castItem` break?"),
    code("%xpath --rng castlist.rng polonius.xml", label="4.6"),
    answer("For the `castItem` in 4.5's Answer: `✗ Validation failed`, with `Did not expect element roleDesc there` "
           "on line 3. In `castlist.rng`, `role` comes first in a `castItem` and has no `optional` around it, so it "
           "must be there. The validator says where the file stopped matching, not which rule it broke: you must work "
           "out which rule. Other mistakes that the schema rejects: two `role` elements, a `roleDesc` before the `role` (the "
           "order is fixed), two `roleDesc` (`optional` means zero or one), or an attribute that it does not name, "
           "such as `id` instead of `xml:id`. If yours passed, it met every rule: read the schema again. If the "
           "check says `✗ Not well-formed`, the parser stopped before the schema was used: fix the tags first."),
    md(r'''
### What Part 4 showed

- **A namespace** is a URI that names a vocabulary. A prefix stands for it in the file (`cbc:ID`), and the default namespace (`xmlns="..."`) covers the names that have no prefix.
- **In XPath 1.0, a name without a prefix means no namespace.** To reach an element in a default namespace, bind a prefix of your own to its URI (`--ns inv={INV}`) and write it on every element name. An attribute with no prefix is in no namespace and takes none: `@currencyID`. The prefix is yours to choose; the URI must match the file's.
- **In the exam,** paths on namespaced files are often written without prefixes: say what the path is meant to select, and add in one line that XPath 1.0 needs a bound prefix.
- **Real formats use namespaces:** UBL for Peppol invoices (`cac:` for groups, `cbc:` for single values), and TEI for plays and other texts.
- **RelaxNG is a third schema language.** Its `oneOrMore`, `optional` and `zeroOrMore` say what a DTD's `+`, `?` and `*` say, and an XSD's `minOccurs` and `maxOccurs`. Text with elements inside it, **mixed content** such as `roleDesc`, is `(#PCDATA | name)*` in a DTD, `mixed="true"` in an XSD, and `<mixed>` in RelaxNG. Every schema checks a file only after the parser has found it well-formed.
'''),
])

SECTIONS["s4"] = {"description": "Part 4: the real format — the UBL invoice and its namespaces, then a TEI play",
                  "start": "p4-title"}


@slide_fn
def p4_title(C, O):
    body = '''
<p class="eyebrow">Part 4 · 25 min</p>
<h1>The real format: a Peppol invoice, and namespaces</h1>
<p class="lede">On the network, Kopi Tech’s invoice is written in UBL (Universal Business Language). Every tag name in it is in a namespace: a long name, a URI (Uniform Resource Identifier), for a set of tag names. Then a play in TEI, as the past papers use it.</p>
''' + recap("Part 3", "A path walks down the tree, a predicate keeps the nodes that match, and count() and "
                      "sum() work on what a path finds. Peppol’s business rules are XPath tests.")
    return slide("p4-title", body=body, cls="opener", notes="""
Parts 1 to 3 used a shortened copy of the format, with short names, so that the ideas came first, as slide 4 said. The network’s own format is UBL. The ideas are the same; the new difficulty is namespaces. A namespace lets two formats use the same tag name without mixing them up: UBL’s ID and another format’s ID have different URIs. The part ends with a TEI play, which the past papers use to test namespaces; RelaxNG, TEI’s schema language, is left for 4.5 and 4.6 after the lecture.""")


@slide_fn
def p4_trap(C, O):
    assert O["4.1"].strip() == "(no results)", O["4.1"]
    body = f'''
<p class="label">invoice-ubl.xml · the start</p>
{panel_code(ROOT, lang="xml")}
<div class="cols">
<div class="stack grow">
{panel_code(C["4.1"].split(chr(10)), lang="xpath")}
{panel_out(O["4.1"], cls="fragment")}
</div>
<p class="note fragment" style="width:720px">Invoice has no prefix, but xmlns="…" puts it in the default namespace. In XPath 1.0, a name without a prefix means no namespace, so /Invoice does not match.</p>
</div>'''
    return slide("p4-trap", eyebrow=P4, tags=[turn("4.1", "4.2"), run("4.1"), ASK],
                 title="Will /Invoice/cbc:ID find the invoice number?", body=body, notes="""
Your turn: 4.1 and 4.2, about six minutes. In 4.1, answer the question first; 4.2 has blanks.

The root declares three namespaces. Ask students to name them, as the March 2023 paper asked for the namespaces of an OpenDocument file. cbc, the common basic components, are single values; cac, the common aggregate components, are groups; xmlns on its own sets the default namespace.

The xs: in Part 2’s schema is a prefix too: it stands for the XML Schema namespace.

Then the question. Most say yes: the file has an Invoice with a cbc:ID child, and the path gives cbc where the file has it. The answer is no. Invoice has no prefix in the file, but it is in a namespace, and in XPath 1.0 a name without a prefix means no namespace.""")


@slide_fn
def p4_prefix(C, O):
    assert O["4.2"].strip() == "KT-2026-0042", O["4.2"]
    body = f'''
{panel_code(C["4.2"].split(chr(10)), lang="xpath")}
<div class="cols">
{panel_answer([("inv={INV}", "a prefix of your own, bound to the default namespace"),
               ("inv:Invoice", "the root, in that namespace")], cls="grow fragment")}
{panel_out(O["4.2"], cls="fragment")}
</div>
<p class="note">The prefix is yours to choose; the URI must match the file’s.</p>
<p class="note">{{INV}} stands for the URI of the Invoice namespace, which Setup stored; so do {{CAC}}, {{CBC}} and {{TEI}}.</p>'''
    return slide("p4-prefix", eyebrow=P4, tags=[FILL, run("4.2")], title="Give the default namespace a prefix",
                 body=body, notes="""
The fix has two halves: bind a prefix to the default namespace’s URI, and write that prefix on the step. Students choose the prefix; inv is only an example. Ask someone who chose another name to read theirs out: it works the same, because only the URI connects the query to the file.

The same fix works for any file with a default namespace, which is most real XML: UBL, TEI, XHTML, the XML inside Office files.""")


@slide_fn
def p4_sum(C, O):
    assert O["4.3"].strip() == "2000", O["4.3"]
    assert "<cbc:LineExtensionAmount" in LINE[3], LINE
    shown = [LINE[0], "  …"] + LINE[3:]      # the amount, the item and the price; its ID and quantity left out
    body = f'''
<p class="label">invoice-ubl.xml · the first line of the invoice, shortened</p>
{panel_code(shown, lang="xml")}
<div class="cols">
{panel_code(C["4.3"].split(chr(10)), lang="xpath", cls="grow")}
{panel_out(O["4.3"], cls="fragment")}
</div>
<p class="note">In UBL, a line’s amount and the total have the same name. An attribute with no prefix, such as currencyID, is in no namespace: its step takes no prefix.</p>'''
    return slide("p4-sum", eyebrow=P4, tags=[run("4.3")],
                 title="BR-CO-10 on the real invoice: a prefix on every element name", body=body, notes="""
Run 4.3 yourself, on the screen, about two minutes: it needs nothing from students.

This is how the network’s rule BR-CO-10 reads the real file. Every element name has its own prefix: cac for InvoiceLine, a group of elements; cbc for LineExtensionAmount, a single value. Forgetting the prefix on one element is the commonest mistake with namespaces. An attribute is different: currencyID has no prefix in the file, so it is in no namespace, and //cac:InvoiceLine/cbc:LineExtensionAmount/@currencyID finds it; @cbc:currencyID finds nothing.

Ask: what would //cbc:LineExtensionAmount find? Five elements: the four lines’ amounts and the total, which has the same name. sum() of them gives 4000. So the path must say “inside an InvoiceLine”.""")


@slide_fn
def p4_tei(C, O):
    roles = [l for l in O["4.4"].split("\n") if l.strip()]
    assert roles == ["Hamlet", "Ophelia", "Laertes"], roles
    body = f'''
{panel_code(CAST_SLIDE, lang="xml")}
<div class="cols">
<div class="stack grow">
{panel_code(C["4.4"].split(chr(10)), lang="xpath")}
{panel_answer([("tei:castItem", "castItem, in TEI’s namespace"), ("tei:role", "role, in the same namespace")],
              cls="fragment")}
</div>
<div class="stack" style="width:640px">
{panel_out(O["4.4"], cls="fragment")}
<p class="note fragment">In the exam, say what the path is meant to select; add that XPath 1.0 needs a prefix.</p>
</div>
</div>'''
    return slide("p4-tei", eyebrow=P4, tags=[turn_one("4.4"), FILL, run("4.4")],
                 title="Exam practice: a play in TEI, in another default namespace",
                 body=body, notes="""
Your turn: 4.4, about four minutes. It has blanks.

TEI, the Text Encoding Initiative, is how scholars encode plays, letters and manuscripts; the past papers use TEI cast lists, poems and manuscript descriptions. Its elements are in a default namespace of their own, with TEI’s URI, so it has the trap of 4.1: without a prefix on each element name, //castItem/role finds nothing. The April 2021 mock paper asked exactly this, about a stylesheet for a cast list.

The exam point: the September 2022 paper’s model answers give results for paths written without prefixes on a TEI file. In an exam answer, say what the path is meant to select, and add one line on the namespace. The mock paper also counts xmlns as an attribute; in XPath it is not an attribute node.

Point at roleDesc: “daughter to” is text, and Polonius is an element inside it: mixed content. Documents mix text and markup like this all the time. Ask how they would write it in JSON: there is no natural way, which is one reason documents stay in XML.""")


@slide_fn
def p4_schemas(C, O):
    rows = [
        ("In this order", "(role, roleDesc?)", "xs:sequence", "children listed in order"),
        ("Exactly one", "role", "the default: no minOccurs or maxOccurs", "<element> on its own"),
        ("One or more", "castItem+", 'maxOccurs="unbounded"', "<oneOrMore>"),
        ("Zero or one", "roleDesc?", 'minOccurs="0"', "<optional>"),
        ("Zero or more, with text", "(#PCDATA | name)*", 'minOccurs="0" maxOccurs="unbounded", with mixed="true"', "<zeroOrMore> inside <mixed>"),
    ]
    trs = "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td><td>{esc(c)}</td><td>{esc(d)}</td></tr>"
                  for a, b, c, d in rows)
    body = f'''
<table class="t"><tr class="thead"><th style="width:17%">Rule</th><th style="width:18%">DTD</th>
<th style="width:38%">XSD</th><th style="width:27%">RelaxNG</th></tr>{trs}</table>
<p class="note">roleDesc holds text and elements mixed. A DTD can say that only as (#PCDATA | name)*: name* alone would reject the text.</p>
<p class="note">A schema checks a file only after the parser has found it well-formed.</p>'''
    return slide("p4-schemas", eyebrow=P4, title="Three schema languages, the same rules", body=body, notes="""
The past papers give a schema in any of the three languages and ask whether a document is valid, or for an element that is not. The ideas are the same in all three: which children, in what order, and how many. A DTD uses marks, an XSD uses attributes on xs:element, and RelaxNG uses elements named for the rule. The last row is mixed content: roleDesc holds text with name elements inside it. A DTD can declare that only as (#PCDATA | name)*, with #PCDATA first; an XSD marks the type mixed="true"; RelaxNG wraps it in <mixed>.

The last line answers another past-paper question (March 2023): a RelaxNG schema does not check whether a file is well-formed. The parser does that first; the schema then checks the tree it built.

Steps 4.5 and 4.6, after the lecture, have students read castlist.rng and write a cast entry that it rejects.""")
