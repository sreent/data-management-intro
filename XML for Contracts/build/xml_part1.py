"""XML for Contracts code-along, Part 1 — Parse: one invoice, written as XML."""
import json
import re

from kit import (CELLS, SECTIONS, slide_fn, md, code, block, step, expect, answer, blank_code,
                 fill_answer, filled, panel_code, panel_answer, panel_out, recap, turn, run,
                 ASK, FILL, slide, esc, _highlight)
from xml_data import TEXT, lines_of, find_line

P1 = "Part 1 · Parse"
XML_LINES = len(TEXT["invoice.xml"].rstrip("\n").split("\n"))

# The invoice's values, read from the files, for the text below
BILL = json.loads(TEXT["invoice.json"])
FIRST_ITEM = BILL["lines"][0]["item"]
STALE_ITEM = "Technical support (hours)"
STALE_JSON = next(f'{l["amount"]:.2f}' for l in BILL["lines"] if l["item"] == STALE_ITEM)
STALE_XML = re.search(rf"<ItemName>{re.escape(STALE_ITEM)}</ItemName>\s*<Quantity>\d+</Quantity>\s*"
                      r'<UnitPrice currencyID="SGD">[\d.]+</UnitPrice>\s*'
                      r'<LineAmount currencyID="SGD">([\d.]+)</LineAmount>', TEXT["invoice.xml"]).group(1)
assert (STALE_JSON, STALE_XML) == ("650.00", "600.00"), (STALE_JSON, STALE_XML)

SLIPS = '''
slips = """<PaymentMeans>
  <PaymentDueDate>2026-12-30</paymentDueDate>
  <Note>Hosting & support, November 2026</Note>
  <Amount currencyID=SGD>2180.00</Amount>
</PaymentMeans>
"""
Path("slips.xml").write_text(slips)
%xpath slips.xml
'''

FIXED_PIECES = ["</PaymentDueDate>", "&amp;", '"SGD"']
FIXED = '''
fixed = """<PaymentMeans>
  <PaymentDueDate>2026-12-30</PaymentDueDate>
  <Note>Hosting &amp; support, November 2026</Note>
  <Amount currencyID="SGD">2180.00</Amount>
</PaymentMeans>
"""
Path("fixed.xml").write_text(fixed)
%xpath fixed.xml
'''
FIXED_BLANKS = (FIXED.replace("2026-12-30</PaymentDueDate>", "2026-12-30___")
                .replace("Hosting &amp; support", "Hosting ___ support")
                .replace('currencyID="SGD">2180', "currencyID=___>2180"))

# The tree of the accepted invoice, drawn from invoice.xml's own elements and values
TREE = '''Invoice
├── InvoiceNumber   KT-2026-0042
├── IssueDate       2026-11-30
├── Supplier        Name · CompanyID · Address
├── Customer        Name · CompanyID · Address
├── InvoiceLines
│   ├── InvoiceLine   Cloud hosting, November · 1 × 1200.00 = 1200.00
│   ├── InvoiceLine   Technical support (hours) · 5 × 120.00 = 600.00
│   ├── InvoiceLine   SSL certificates · 3 × 50.00 = 150.00
│   └── InvoiceLine   Domain renewals · 2 × 25.00 = 50.00
├── MonetaryTotal
│   ├── LineExtensionAmount   2000.00
│   ├── TaxAmount             180.00
│   └── PayableAmount         2180.00
├── PaymentMeans    30 · 2026-12-30
└── Note            Payment within 30 days of the invoice date.'''
for value in ["KT-2026-0042", "2026-11-30", "Cloud hosting, November", "Technical support (hours)",
              "SSL certificates", "Domain renewals", ">1200.00<", ">600.00<", ">150.00<", ">50.00<",
              ">120.00<", ">25.00<",
              ">2000.00<", ">180.00<", ">2180.00<", "2026-12-30", "Payment within 30 days of the invoice date.",
              "<LineExtensionAmount", "<TaxAmount", "<PayableAmount"]:
    assert value in TEXT["invoice.xml"], value

CELLS.extend([
    md(r'''
---

## Part 1 — Parse: one invoice, written as XML (~25 min)

Kopi Tech's billing service keeps the November invoice as JSON. The network wants XML. This part puts the two side by side, then checks the first thing every XML parser checks: that the file is **well-formed**.

| In XML | Looks like | In the invoice |
|---|---|---|
| **Element**: a start tag, its content, an end tag | `<Quantity>5</Quantity>` | `Invoice`, `Customer`, `InvoiceLine`, ... |
| **Attribute**: a name and a quoted value, inside a start tag | `currencyID="SGD"` | the currency of every amount |
| **Text**: the content between tags | `SSL certificates` | names, quantities, amounts, dates |
| **Empty element**: a start tag that closes itself | `<Paid/>` | none in this invoice |

Elements nest, so the whole document is one tree under one **root** element, `Invoice`. The children of an element keep their order, unlike the fields of a JSON object, and Part 2's schema sets that order.
'''),
    block("1.1", "1.2", "The same invoice in two formats"),
    step("1.1", "The invoice, as Kopi Tech's billing service keeps it",
         body="`!cat` prints a file. This is the JSON that Kopi Tech's billing service keeps for the November "
              "invoice, like the JSON documents in Topic 6."),
    code("!cat invoice.json", label="1.1"),
    expect("The November invoice as one JSON object: the `customer`, four `lines` (each with an item, a quantity, "
           "a price and an amount), the `totals`, the `currency`, a `paymentMethod` and `notes`."),

    step("1.2", "The same invoice, as the network wants it",
         body="The invoice as the network finally accepted it, after the fixes that Parts 2 and 3 make, in "
              "today's shortened format. Find the same four lines and the totals, and compare them with 1.1. One "
              "amount is different. Which line? Part 3 comes back to it. The XML also has a `Supplier`: Kopi Tech "
              "itself, whose details the export code adds."),
    code("!cat invoice.xml", label="1.2"),
    expect(f"The same invoice in {XML_LINES} lines of XML. The root, `Invoice`, holds `Supplier`, `Customer`, "
           "`InvoiceLines` with four `InvoiceLine` elements, `MonetaryTotal`, `PaymentMeans` and a `Note`. Each "
           "amount has its currency as an attribute, `currencyID=\"SGD\"`."),
    answer(f"**The technical support line:** {STALE_XML} here, and {STALE_JSON} in the JSON. Part 3 shows how the "
           f"network found the {STALE_JSON}."),
    md("The invoice as a tree, from the root down; the slides show it too. Part 3's paths follow these names.\n\n"
       "```\n" + TREE + "\n```"),

    block("1.3", "1.5", "Does it parse?"),
    step("1.3", "Is the invoice well-formed?",
         body="A parser reads the file into a tree. If anything breaks the rules of XML, there is no tree: the "
              "file is not XML. `%xpath` followed by a file name runs `xmllint` on the file. With no schema given, "
              "it checks only that the file parses. (From Part 3 on, `%%xpath`, with two `%`, runs the XPath "
              "written below it.)"),
    code("%xpath invoice.xml", label="1.3"),
    expect("`✓ Well-formed`: the file parses. Whether it also meets a schema, and so is **valid**, "
           "is Part 2's question."),

    step("1.4", "Three mistakes",
         body="Kopi Tech's first export code built its XML by joining strings. This small file has three "
              "mistakes of that kind: an end tag in the wrong case, an `&` in the text, and an attribute value "
              "without quotes. The cell writes the file, then checks it.",
         ask="Three mistakes: how many messages will the parser print?"),
    code(SLIPS, label="1.4"),
    answer("**Seven.** The first two mistakes give one message each: `Opening and ending tag mismatch` (names "
           "are case-sensitive, so `</paymentDueDate>` does not close `<PaymentDueDate>`) and "
           "`xmlParseEntityRef: no name` (a bare `&` starts an entity reference, such as `&amp;`). The missing "
           "quotes confuse the parser: it reports the attribute, then cannot find the end of the start tag, then "
           "finds tags that do not match and content after the end. Fix the mistake that the first message names, "
           "then run the check again: after a broken tag, later messages can come from the same mistake."),

    step("1.5", "Fix the mistakes",
         body="The rules: an end tag repeats its start tag's name exactly; in text, `&` is written `&amp;` and "
              "`<` is written `&lt;`; an attribute's value is always in quotes.",
         task="the end tag, the `&` written so that the parser reads it as text, and the attribute's value."),
    blank_code(FIXED_BLANKS, label="1.5", answers=FIXED_PIECES, done=FIXED),
    fill_answer("1.5", FIXED_BLANKS, "py",
                "The end tag is `</PaymentDueDate>`, because names are case-sensitive. `&amp;` is an entity "
                "reference that the parser turns back into `&`. The value needs quotes, double or single. A "
                "library that builds the tree and writes the file, such as Python's `lxml`, does all three. That "
                "is why export code should not build XML by joining strings."),
    expect("`✓ Well-formed`: the file parses."),
    md(r'''
### What Part 1 showed

- **An XML document is one tree** under one root element. Elements nest, and the children of an element keep their order.
- **Element, attribute, text.** An attribute is a name and a quoted value inside a start tag. An element cannot have the same attribute twice, and an attribute cannot hold elements.
- **Well-formed** means the file parses: one root, every element closed and properly nested, end tags that match their start tags exactly, attribute values in quotes, and `&` and `<` written as `&amp;` and `&lt;` in text. If a file breaks a rule, there is no tree. Fix the mistake that the first message names, then check again: later messages can come from the same mistake.
- **The same invoice in JSON and XML.** An attribute becomes a field, repeated elements become an array, and in XML every value is text until a schema says otherwise. That is Part 2. In an exam answer, keep the XML's names: `<Quantity>5</Quantity>` becomes `"Quantity": 5`.
'''),
])

SECTIONS["s1"] = {"description": "Part 1: parse — one invoice, written as XML", "start": "p1-title"}


@slide_fn
def p1_title(C, O):
    body = '''
<p class="eyebrow">Part 1 · 25 min</p>
<h1>Parse: one invoice, written as XML</h1>
<p class="lede">Elements, attributes and text, and the rules that every XML file must follow.</p>
''' + recap("Last week", "Apps kept their data as JSON documents in MongoDB, and the teams wrote a contract "
                         "for those documents in JSON Schema.")
    return slide("p1-title", body=body, cls="opener", notes="""
Part 1 is about reading XML before any schema: what the parts are, and what makes a file parse. The invoice is small on purpose: four lines, 2000.00, plus 9% GST of 180.00, 2180.00 to pay. Students can check every value by hand.""")


def _json_one_per_line(raw):
    """One line of invoice.json's `lines`, {"item": ..., "qty": ..., "amount": ...}, with one key
    per line, as the file's own text (no number is re-printed)."""
    inner = raw.strip().rstrip(",")[1:-1]
    parts = inner.split(', "')
    parts = [parts[0]] + ['"' + q for q in parts[1:]]
    return ["{"] + [f"  {q}," for q in parts[:-1]] + [f"  {parts[-1]}", "}"]


@slide_fn
def p1_two(C, O):
    raw = lines_of("invoice.json", find_line("invoice.json", f'"{FIRST_ITEM}"'))[0]
    json_lines = _json_one_per_line(raw)
    assert len(json_lines) == 6, json_lines
    start = find_line("invoice.xml", "<InvoiceLine>")
    xml_lines = [l[4:] for l in lines_of("invoice.xml", start, start + 5)]
    assert xml_lines[0] == "<InvoiceLine>" and xml_lines[-1] == "</InvoiceLine>", xml_lines
    body = f'''
<div class="cols">
<div class="stack grow">
<p class="label">invoice.json · Kopi Tech’s billing service</p>
{panel_code(json_lines, lang="json")}
</div>
<div class="stack grow">
<p class="label">invoice.xml · as the network finally accepted it</p>
{panel_code(xml_lines, lang="xml")}
</div>
</div>
<p class="note">The same line in both files. JSON gives each value a field name. XML puts each value between a start tag and an end tag, and gives the price and the amount their currency as an attribute.</p>'''
    return slide("p1-two", eyebrow=P1, tags=[turn("1.1", "1.2"), run("1.2")],
                 title="The invoice in JSON and in XML", body=body, notes=f"""
Your turn: 1.1 and 1.2, about three minutes. Two files, the same invoice. 1.1 is the JSON that Kopi Tech’s billing service keeps, with each invoice line on one line of the file; on the slide it has one key per line, to line up with the XML. 1.2 is the invoice as the network finally accepted it, after the fixes of Parts 2 and 3, {XML_LINES} lines, in today’s shortened format.

JSON names a value once, with a field name. XML puts it between a start tag and an end tag with the same name. The currency is one field of the whole invoice in the JSON, and an attribute of each amount in the XML.

1.2 asks them to find the one amount that is different: technical support, {STALE_JSON} in the JSON, {STALE_XML} in the accepted XML. Do not explain it yet. Part 3 shows how the network found it.""")


@slide_fn
def p1_tree(C, O):
    body = f'''
<div class="cols">
{panel_code(TREE.split(chr(10)), lang="", cls="grow")}
<div class="stack" style="width:520px">
<p class="note">One root element, Invoice. Every other element is inside exactly one parent.</p>
<p class="note">The children keep their order: the four lines come out in the order they went in.</p>
<p class="note">In JSON, the order of an object’s fields means nothing; the order of an array’s elements does.</p>
</div>
</div>'''
    return slide("p1-tree", eyebrow=P1, title="An XML document is a tree", body=body, notes="""
Read the tree from the root down. Supplier and Customer have the same three children. InvoiceLines holds four InvoiceLine elements, each with a name, a quantity, a unit price and an amount: the amount is the quantity times the price.

The order matters today. In the JSON and MongoDB code-along, the order of an object’s fields meant nothing, and the order of an array’s elements did. In XML, every element’s children keep their order, and a schema can require one order. One of the five errors in the rejected invoice is an order error.""")


@slide_fn
def p1_rules(C, O):
    rules = [
        ("One root", "one element holds all the others"),
        ("Closed and nested", "every start tag has its end tag, inside the same parent"),
        ("Exact names", "</Note> closes <Note>, not <note>: names are case-sensitive"),
        ("Quoted values", 'currencyID="SGD", never currencyID=SGD'),
        ("Escaped text", "& is written &amp;, and < is written &lt;"),
        ("Empty elements", "a start tag that closes itself, <Paid/>, needs no end tag"),
    ]
    trs = "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td></tr>" for a, b in rules)
    body = f'''
<div class="cols">
<table class="t grow"><tr class="thead"><th style="width:34%">Rule</th><th>What it means</th></tr>{trs}</table>
<div class="stack" style="width:520px">
{panel_code(C["1.3"].split(chr(10)), lang="xpath")}
{panel_out(O["1.3"], cls="fragment")}
<p class="note fragment">Well-formed: the file parses. Valid (Part 2): it also meets a schema.</p>
<p class="note">%xpath followed by a file name checks the file. From Part 3, %%xpath runs the XPath written below it.</p>
</div>
</div>'''
    return slide("p1-rules", eyebrow=P1, tags=[turn("1.3", "1.5"), run("1.3")],
                 title="The rules for well-formed XML", body=body, notes="""
Your turn: 1.3 to 1.5, about seven minutes. 1.3 runs as it is. In 1.4, answer the question before running the cell. 1.5 has blanks. Before they start, ask slide 11’s question (three mistakes: how many messages will the parser print?) and take a few answers; reveal the output on slide 11 when the block ends.

These rules are part of XML itself. They are the same for every document, whatever the schema. The films and the schemas use empty elements, such as <director … />, so the last row matters later. A parser that finds a break gives no tree: a file is XML or it is not. The past papers ask this: why is this fragment not well-formed?

The magic says “Well-formed”, not “Valid”. Well-formed is the first check and valid is the second. Part 2 is about the second.""")


@slide_fn
def p1_slips(C, O):
    xml = C["1.4"].split('"""')[1].rstrip("\n").split("\n")
    msgs = [re.sub(r"^slips\.xml:(\d+): parser error : ", r"line \1: ", l)
            for l in O["1.4"].split("\n") if "parser error" in l]
    assert len(msgs) == 7, msgs
    body = f'''
{panel_code(xml, lang="xml")}
<div class="cols">
{panel_out(chr(10).join(msgs), cls="grow fragment", label=f"Output · {len(msgs)} parser messages, shortened")}
<p class="note fragment" style="width:400px">Fix the mistake that the first message names, then run again. After a broken tag, later messages can come from the same mistake.</p>
</div>'''
    return slide("p1-slips", eyebrow=P1, tags=[run("1.4"), ASK],
                 title="Three mistakes: how many messages will the parser print?", body=body, notes="""
Ask for a number before you show the output. Most say three. The wrong case on line 2 and the bare & on line 3 give one message each. The missing quotes on line 4 confuse the parser: it reports the attribute, then cannot find the end of the start tag, then finds tags that do not match, and on line 5 content after the end.

What to do: read the first message, fix it, and run again. These mistakes come from building XML by joining strings. A library that writes XML puts in the quotes, the escapes and the end tags for you.""")


@slide_fn
def p1_fix(C, O):
    assert all(p in filled(C, "1.5") for p in FIXED_PIECES)
    body = f'''
{panel_code(C["1.5"].split(chr(10)), lang="py")}
<div class="cols">
{panel_answer([("</PaymentDueDate>", "the end tag repeats the start tag’s name exactly"),
               ("&amp;", "& in text, written as an entity reference"),
               ('"SGD"', "attribute values are always in quotes")], cls="grow fragment")}
{panel_out(O["1.5"], cls="fragment")}
</div>'''
    return slide("p1-fix", eyebrow=P1, tags=[FILL, run("1.5")], title="Fix the mistakes", body=body, notes="""
Fill in the blanks: about two minutes. Each blank is one of the rules from the earlier slide. Show the answers, then the output.

&amp; often surprises students: the parser reads it back as a plain &, so the text of the note does not change. In a real system nobody fixes this by hand. The export code builds the tree with a library, and the library writes the file.""")


@slide_fn
def p1_attributes(C, O):
    rows = [
        ("An attribute", "one value about its element: a currency, an id, a unit, a language",
         "cannot appear twice in one element, and cannot hold elements"),
        ("An element", "content: a value, a list, or a part with its own parts",
         "can repeat, can nest, and keeps its order"),
    ]
    trs = "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td><td>{esc(c)}</td></tr>" for a, b, c in rows)
    amount = lines_of("invoice.xml", find_line("invoice.xml", "<LineAmount"))[0].strip()
    body = f'''
{panel_code([amount], lang="xml")}
<table class="t"><tr class="thead"><th style="width:18%"></th><th style="width:44%">Holds</th><th>So it</th></tr>{trs}</table>
<p class="note">The schema decides which is which. This schema makes currencyID an attribute of every amount.</p>'''
    return slide("p1-attributes", eyebrow=P1, title="Element or attribute?", body=body, notes="""
The amount is content. The currency is a fact about the amount, so it is an attribute. A rule of thumb: if it can repeat, nest or be long, make it an element; if it is one small value about its element, make it an attribute.

In a schema like this one, someone else has already made the choice. The past papers also ask the other way round: list the attributes in a fragment. xml:id is an attribute, even though it has a colon.""")


@slide_fn
def p1_json(C, O):
    # Cards, not a table: a table cell cannot have a font of its own, so XML and JSON would lose
    # their monospace in the viewer
    rules = [
        ("An element with text becomes a field", f"<ItemName>{FIRST_ITEM}</ItemName>", f'"ItemName": "{FIRST_ITEM}"'),
        ("An attribute also becomes a field", 'currencyID="SGD"', '"currencyID": "SGD"'),
        ("Repeated elements become an array", "<InvoiceLine> … four times", '"InvoiceLine": [ … ]'),
        ("In XML, 5 is text; in JSON, 5 is a number", "<Quantity>5</Quantity>", '"Quantity": 5'),
    ]
    for _, x, j in rules:   # the XML as the file writes it; the JSON keeps its name
        assert x.split(" …")[0] in TEXT["invoice.xml"], x
        key = j.split('"')[1]
        assert f"<{key}>" in x or f"{key}=" in x, (key, x)
    cards = "".join(
        f'<div class="card"><h3>{esc(rule)}</h3>'
        f'<p class="mono">{_highlight(x, "xml")}</p><p class="mono">{_highlight(j, "json")}</p></div>'
        for rule, x, j in rules)
    body = f'''
<div class="cards two">{cards}</div>
<p class="note">JSON has no attributes, and in JSON, quotes mark text: "5" is text, 5 is a number. In XML every value is text until a schema says it is a number or a date. That is Part 2.</p>
<p class="note">In an exam answer, keep the XML’s names. Kopi Tech’s own JSON (1.1) uses names of its own, and one currency for the whole invoice.</p>'''
    return slide("p1-json", eyebrow=P1, title="How XML maps to JSON", body=body, notes="""
Kopi Tech’s export code has to get this mapping right, and the past papers ask for it: the September 2021 paper, Q3(c)(i), for 5 marks, asked for an element of a music file as JSON. Its model answer keeps the names, makes the attributes properties, makes the repeated elements an array, and writes numbers without quotes; the cards do the same. An element with text becomes a field. An attribute also becomes a field, because JSON has no attributes. An element with both, such as LineAmount, becomes an object: "LineAmount": {"currencyID": "SGD", "value": 1200.00}. Repeated elements become an array. Kopi Tech’s own JSON, in 1.1, uses its own field names and one currency for the whole invoice: that is a business choice, not the plain mapping. And values: JSON tells a number from text by its quotes, but XML does not, so 5 is the text “5” until a schema says that Quantity is a positive whole number.

The JSON and MongoDB code-along said that in XML every value is text, unless a schema, an XSD, says otherwise. Part 2 is that schema.""")
