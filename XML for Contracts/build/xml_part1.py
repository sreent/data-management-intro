"""XML for Contracts code-along, Part 1 — Parse: one invoice, written as XML."""
import re

from kit import (CELLS, SECTIONS, slide_fn, md, code, block, step, expect, answer, blank_code,
                 fill_answer, filled, panel_code, panel_answer, panel_out, recap, lines, turn, run,
                 ASK, FILL, slide, esc, _highlight)
from xml_data import TEXT, lines_of, find_line

P1 = "Part 1 · Parse"
XML_LINES = len(TEXT["invoice.xml"].rstrip("\n").split("\n"))

SLIPS = '''
slips = """<PaymentMeans>
  <PaymentDueDate>2025-04-30</paymentDueDate>
  <Note>Rides & airport fees, March 2025</Note>
  <Amount currencyID=SGD>327.00</Amount>
</PaymentMeans>
"""
Path("slips.xml").write_text(slips)
%xpath slips.xml
'''

FIXED_PIECES = ["</PaymentDueDate>", "&amp;", '"SGD"']
FIXED = '''
fixed = """<PaymentMeans>
  <PaymentDueDate>2025-04-30</PaymentDueDate>
  <Note>Rides &amp; airport fees, March 2025</Note>
  <Amount currencyID="SGD">327.00</Amount>
</PaymentMeans>
"""
Path("fixed.xml").write_text(fixed)
%xpath fixed.xml
'''
FIXED_BLANKS = (FIXED.replace("2025-04-30</PaymentDueDate>", "2025-04-30___")
                .replace("Rides &amp; airport", "Rides ___ airport")
                .replace('currencyID="SGD">327', "currencyID=___>327"))

# The tree of the accepted invoice, drawn from invoice.xml's own elements and values
TREE = '''Invoice
├── InvoiceNumber   RL-2025-03-0042
├── IssueDate       2025-03-31
├── Supplier        Name · CompanyID · Address
├── Customer        Name · CompanyID · Address
├── InvoiceLines
│   ├── InvoiceLine   Standard rides · 12 · 180.00 SGD
│   ├── InvoiceLine   Premium rides · 3 · 90.00 SGD
│   ├── InvoiceLine   Airport surcharge · 2 · 12.00 SGD
│   └── InvoiceLine   Booking fee · 15 · 18.00 SGD
├── MonetaryTotal   300.00 · 27.00 · 327.00 SGD
├── PaymentMeans    30 · 2025-04-30
└── Note            Rides booked by Marina Bay Trading Co. staff, March 2025.'''
for value in ["RL-2025-03-0042", "2025-03-31", "Standard rides", "Premium rides", "Airport surcharge",
              "Booking fee", "180.00", "90.00", "12.00", "18.00", "300.00", "27.00", "327.00", "2025-04-30",
              "Rides booked by Marina Bay Trading Co. staff, March 2025."]:
    assert value in TEXT["invoice.xml"], value

CELLS.extend([
    md(r'''
---

## Part 1 — Parse: one invoice, written as XML (~25 min)

RideLink's billing service keeps the March invoice as JSON. The network wants XML. This part puts the two side by side, then checks what every XML parser checks first: that the file is **well-formed**.

| In XML | Looks like | In the invoice |
|---|---|---|
| **Element**: a start tag, its content, an end tag | `<Quantity>12</Quantity>` | `Invoice`, `Customer`, `InvoiceLine`, ... |
| **Attribute**: a name and a quoted value, inside a start tag | `currencyID="SGD"` | the currency of every amount |
| **Text**: the content between tags | `Standard rides` | names, quantities, amounts, dates |
| **Empty element**: a start tag that closes itself | `<Paid/>` | none in this invoice |

Elements nest, so the whole document is one tree under one **root** element, `Invoice`. Unlike the fields of a JSON object, the order of an element's children is kept, and Part 2's contract fixes it.
'''),
    block("1.1", "1.2", "The same invoice, two formats"),
    step("1.1", "The invoice, as RideLink's billing service keeps it",
         body="`!cat` prints a file. This is the JSON that RideLink's billing service keeps for the March invoice, "
              "as RideLink's other services keep their data (Topic 6)."),
    code("!cat invoice.json", label="1.1"),
    expect("The March invoice as one JSON object: the `customer`, four `lines`, the `totals`, the `currency`, a "
           "`paymentMethod` and `notes`."),

    step("1.2", "The same invoice, as the network wants it",
         body="The invoice that the network accepted, as XML. Find the same four lines and the totals, and "
              "compare them with 1.1: one amount is not the same. Which line? Part 3 comes back to it."),
    code("!cat invoice.xml", label="1.2"),
    expect(f"The same invoice in {XML_LINES} lines of XML. The root, `Invoice`, holds `Supplier`, `Customer`, "
           "`InvoiceLines` with four `InvoiceLine` elements, `MonetaryTotal`, `PaymentMeans` and a `Note`. Each "
           "amount carries its currency as an attribute, `currencyID=\"SGD\"`. The Premium rides line says "
           "90.00 here and 96.00 in the JSON: Part 3 shows how the network caught the 96.00."),

    block("1.3", "1.5", "Does it parse?"),
    step("1.3", "Is the invoice well-formed?",
         body="A parser reads the file into a tree, and stops at the first thing that breaks the rules of XML. "
              "`%xpath` with only a file name runs `xmllint` on it: with no schema given, it checks only that the "
              "file parses."),
    code("%xpath invoice.xml", label="1.3"),
    expect("`✓ Valid`. With no schema given, the magic's word *Valid* means only that the file parsed: it is "
           "**well-formed**. Whether it meets the contract is Part 2's question."),

    step("1.4", "Three slips",
         body="RideLink's export code once built its XML by joining strings together. This small file has three "
              "slips of that kind: an end tag in the wrong case, an `&` in the text, and an attribute value "
              "without quotes. The cell writes the file, then checks it.",
         ask="Three slips: how many errors will the parser report?"),
    code(SLIPS, label="1.4"),
    answer("**Seven, for three slips.** The first two slips are reported once each: `Opening and ending tag "
           "mismatch` (names are case-sensitive, so `</paymentDueDate>` does not close `<PaymentDueDate>`) and "
           "`xmlParseEntityRef: no name` (a bare `&` starts an entity reference, such as `&amp;`). The missing "
           "quotes lose the parser its place: it reports the attribute, then cannot find the end of the start "
           "tag, then sees tags that do not match and content after the end. Fix the first error a parser "
           "reports, then run it again: the messages after a broken tag can be knock-on effects."),

    step("1.5", "Fix the slips",
         body="The rules: an end tag repeats its start tag's name exactly; in text, `&` is written `&amp;` and "
              "`<` is written `&lt;`; an attribute's value is always in quotes.",
         task="the end tag, the `&` written so that the parser reads it as text, and the attribute's value."),
    blank_code(FIXED_BLANKS, label="1.5", answers=FIXED_PIECES, done=FIXED),
    fill_answer("1.5", FIXED_BLANKS, "py",
                "The end tag is `</PaymentDueDate>`: names are case-sensitive. `&amp;` is an entity reference "
                "that the parser turns back into `&`. The value needs quotes, double or single. A library that "
                "builds the tree and writes the file, such as Python's `lxml`, does all three, which is why an "
                "export should not build XML by joining strings."),
    expect("`✓ Valid`: the file parses."),
    md(r'''
### What Part 1 showed

- **An XML document is one tree** under one root element. Elements nest, and the order of an element's children is kept.
- **Element, attribute, text.** An attribute is a name and a quoted value inside a start tag; it cannot repeat in one element, and cannot hold elements.
- **Well-formed** means the file parses: one root, every element closed and properly nested, end tags matching their start tags exactly, attribute values quoted, `&` and `<` written as `&amp;` and `&lt;` in text. A parser stops at the first error; the messages after it can be knock-on effects.
- **The same invoice in JSON and XML.** An attribute becomes a field, repeated elements become an array, and in XML every value is text until a schema says otherwise: that is Part 2.
'''),
])

SECTIONS["s1"] = {"description": "Part 1: parse — one invoice, written as XML", "start": "p1-title"}


@slide_fn
def p1_title(C, O):
    body = '''
<p class="eyebrow">Part 1 · 25 min</p>
<h1>Parse: one invoice, written as XML</h1>
<p class="lede">Elements, attributes and text; one tree, in order; and the rules every parser checks first.</p>
''' + recap("Last week", "RideLink keeps its data as JSON documents: objects with fields, and arrays, in "
                         "MongoDB. Its teams write the contract themselves, and change it in steps.")
    return slide("p1-title", body=body, cls="opener", notes="""
Part 1 is about reading XML before any schema: what the pieces are, and what makes a file parse at all. The invoice is small on purpose: 4 lines, 300.00 plus 9% GST, 327.00. Every value students will meet today can be checked against it by hand.""")


def _json_one_per_line(raw):
    """One line of invoice.json's `lines`, {"item": ..., "qty": ..., "amount": ...}, with one key
    per line, as the file's own text (no number is re-printed)."""
    inner = raw.strip().rstrip(",")[1:-1]
    parts = inner.split(', "')
    parts = [parts[0]] + ['"' + q for q in parts[1:]]
    return ["{"] + [f"  {q}," for q in parts[:-1]] + [f"  {parts[-1]}", "}"]


@slide_fn
def p1_two(C, O):
    raw = lines_of("invoice.json", find_line("invoice.json", '"Standard rides"'))[0]
    json_lines = _json_one_per_line(raw)
    start = find_line("invoice.xml", "<InvoiceLine>")
    xml_lines = [l[4:] for l in lines_of("invoice.xml", start, start + 4)]
    assert xml_lines[0] == "<InvoiceLine>" and xml_lines[-1] == "</InvoiceLine>", xml_lines
    body = f'''
<div class="cols">
<div class="stack grow">
<p class="label">invoice.json · RideLink’s billing service</p>
{panel_code(json_lines, lang="json")}
</div>
<div class="stack grow">
<p class="label">invoice.xml · what the network accepts</p>
{panel_code(xml_lines, lang="xml")}
</div>
</div>
<p class="note">The same line, the same values. JSON names each value with a key; XML puts it between a start tag and an end tag, and gives the amount its currency as an attribute.</p>'''
    return slide("p1-two", eyebrow=P1, tags=[turn("1.1", "1.2"), run("1.2")],
                 title="The same invoice, twice: JSON inside, XML at the edge", body=body, notes=f"""
Your turn: 1.1 and 1.2, about three minutes. Two files, the same invoice. 1.1 is the JSON that RideLink’s billing service keeps, with each invoice line on one line of the file; here it is with one key per line, to line up with the XML. 1.2 is the XML that the network accepted, {XML_LINES} lines.

JSON names a value once, with a key; XML wraps it in a start tag and an end tag with the same name. The currency is one field of the whole invoice in the JSON, and an attribute of each amount in the XML.

1.2 asks them to find the one amount that differs: Premium rides, 96.00 in the JSON, 90.00 in the accepted XML. Don’t resolve it: Part 3 shows how the network caught the 96.00.""")


@slide_fn
def p1_tree(C, O):
    body = f'''
<div class="cols">
{panel_code(TREE.split(chr(10)), lang="", cls="grow")}
<div class="stack" style="width:520px">
<p class="note">One root, Invoice. Every other element sits inside exactly one parent.</p>
<p class="note">The order of children is kept: the four lines come out in the order they went in.</p>
<p class="note">A JSON object’s fields have no order that means anything; a JSON array’s elements do.</p>
</div>
</div>'''
    return slide("p1-tree", eyebrow=P1, title="One document, one tree, in order", body=body, notes="""
Read the tree from the root down. Supplier and Customer have the same three children; InvoiceLines holds four InvoiceLine elements, each with a name, a quantity and an amount.

The order point matters today. In the JSON and MongoDB code-along, an object’s fields had no order that meant anything, and an array’s elements did. In XML, the order of every element’s children is kept, and a schema can require one order. That is one of the five errors on the rejected invoice.""")


@slide_fn
def p1_rules(C, O):
    rules = [
        ("One root", "one element holds all the others"),
        ("Closed and nested", "every start tag has its end tag, inside the same parent"),
        ("Exact names", "</Note> closes <Note>, not <note>: names are case-sensitive"),
        ("Quoted values", 'currencyID="SGD", never currencyID=SGD'),
        ("Escaped text", "& is written &amp;, and < is written &lt;"),
    ]
    trs = "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td></tr>" for a, b in rules)
    body = f'''
<div class="cols">
<table class="t grow"><tr class="thead"><th style="width:34%">Rule</th><th>So</th></tr>{trs}</table>
<div class="stack" style="width:520px">
{panel_code(C["1.3"].split(chr(10)), lang="xpath")}
{panel_out(O["1.3"], cls="fragment")}
<p class="note warn fragment">With no schema given, “Valid” here means only that the file parses: well-formed.</p>
</div>
</div>'''
    return slide("p1-rules", eyebrow=P1, tags=[turn("1.3", "1.5"), run("1.3")],
                 title="Well-formed: the rules every parser checks first", body=body, notes="""
Your turn: 1.3 to 1.5, about seven minutes. 1.3 runs as it is; answer 1.4’s question before running it; 1.5 has blanks.

These rules are XML itself, the same for every document, whatever the schema. A parser that meets a break stops: there is no “mostly XML”. The past papers ask exactly this: why is this fragment not well-formed?

The magic prints “Valid” for a file that only parsed. Say it plainly: well-formed is the first check, valid is the second, and Part 2 is about the second.""")


@slide_fn
def p1_slips(C, O):
    xml = C["1.4"].split('"""')[1].rstrip("\n").split("\n")
    msgs = [re.sub(r"^slips\.xml:(\d+): parser error : ", r"line \1: ", l)
            for l in O["1.4"].split("\n") if "parser error" in l]
    assert len(msgs) == 7, msgs
    body = f'''
{panel_code(xml, lang="xml")}
<div class="cols">
{panel_out(chr(10).join(msgs), cls="grow fragment", label=f"Output · {len(msgs)} parser errors")}
<p class="note fragment" style="width:400px">Fix the first error, then run again: after a broken tag, messages can be knock-on effects.</p>
</div>'''
    return slide("p1-slips", eyebrow=P1, tags=[run("1.4"), ASK],
                 title="Three slips: how many errors will the parser report?", body=body, notes="""
Ask for a number before revealing. Most say three. The case mismatch, line 2, and the bare &, line 3, are reported once each. The unquoted attribute on line 4 loses the parser its place: it reports the attribute, then cannot find the end of the start tag, then sees tags that do not match, and on line 5 content after the end.

The working rule: read the first message, fix it, run again. And the design lesson: these slips come from building XML by joining strings. A library that writes XML for you quotes, escapes and closes everything.""")


@slide_fn
def p1_fix(C, O):
    assert all(p in filled(C, "1.5") for p in FIXED_PIECES)
    body = f'''
{panel_code(C["1.5"].split(chr(10)), lang="py")}
<div class="cols">
{panel_answer([("</PaymentDueDate>", "the end tag repeats the start tag’s name exactly"),
               ("&amp;", "& in text, written as an entity reference"),
               ('"SGD"', "attribute values are always quoted")], cls="grow fragment")}
{panel_out(O["1.5"], cls="fragment")}
</div>'''
    return slide("p1-fix", eyebrow=P1, tags=[FILL, run("1.5")], title="Fix the slips", body=body, notes="""
Fill in the blanks: about two minutes. Each blank is one of the rules on the earlier slide. Reveal the answers, then the output.

&amp; surprises people: the parser reads it back as a plain &, so the note’s text is unchanged. In a real system none of this is done by hand: the export code should build the tree with a library and let it write the file.""")


@slide_fn
def p1_attributes(C, O):
    rows = [
        ("An attribute", "one value about its element: a currency, an id, a unit, a language",
         "cannot repeat in one element, cannot hold elements"),
        ("An element", "content: a value, a list, a part with parts of its own",
         "can repeat, can nest, keeps its order"),
    ]
    trs = "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td><td>{esc(c)}</td></tr>" for a, b, c in rows)
    amount = lines_of("invoice.xml", find_line("invoice.xml", "<LineAmount"))[0].strip()
    body = f'''
{panel_code([amount], lang="xml")}
<table class="t"><tr class="thead"><th style="width:18%"></th><th style="width:44%">Holds</th><th>So it</th></tr>{trs}</table>
<p class="note">The schema decides which is which: the network’s contract makes currencyID an attribute of every amount.</p>'''
    return slide("p1-attributes", eyebrow=P1, title="Element or attribute?", body=body, notes="""
The amount is content; the currency is a fact about the amount, so it is an attribute. The rule of thumb: if it can repeat, nest, or be long, make it an element; if it is one small value about its element, an attribute.

In a contract like this one, the choice is already made, by whoever wrote the schema. The past papers ask the reverse too: list the attributes in a fragment. xml:id is an attribute, though it has a colon.""")


@slide_fn
def p1_json(C, O):
    # Cards, not a table: a table cell cannot have a font of its own, so XML and JSON would lose
    # their monospace in the viewer
    rules = [
        ("An element with text becomes a field", "<ItemName>Standard rides</ItemName>", '"item": "Standard rides"'),
        ("An attribute becomes a field too", 'currencyID="SGD"', '"currency": "SGD"'),
        ("Repeated elements become an array", "<InvoiceLine> … four times", '"lines": [ … ]'),
        ("Text in XML, a number in JSON", "<Quantity>12</Quantity>", '"qty": 12'),
    ]
    for _, x, j in rules:   # each pair as the two files write it
        assert x.split(" …")[0] in TEXT["invoice.xml"], x
        assert j.split(" …")[0].rstrip(" [") in TEXT["invoice.json"], j
    cards = "".join(
        f'<div class="card"><h3>{esc(rule)}</h3>'
        f'<p class="mono">{_highlight(x, "xml")}</p><p class="mono">{_highlight(j, "json")}</p></div>'
        for rule, x, j in rules)
    body = f'''
<div class="cards two">{cards}</div>
<p class="note">JSON has no attributes, and tells a number from text by its quotes. In XML every value is text, until a schema says it is a number or a date: that is Part 2.</p>'''
    return slide("p1-json", eyebrow=P1, title="The same invoice in both formats: what changes", body=body, notes="""
This is the mapping RideLink’s export code has to get right, and what the past papers ask when they say: write this XML fragment as JSON. An element with text: a field. An attribute: also a field, by some convention, because JSON has no attributes; here the currency is one field of the whole invoice. Repeated elements: an array. And values: JSON tells a number from text by its quotes; XML does not, so 12 is the text “12” until a schema says Quantity is a positive integer.

The JSON and MongoDB code-along said: in XML every value is text, unless a schema, an XSD, says otherwise. Part 2 is that schema.""")
