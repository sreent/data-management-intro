"""XML for Contracts code-along, Part 2 — Validate: why the network rejected the invoice, and the
schema that says so."""
import re

from kit import (CELLS, SECTIONS, slide_fn, md, code, block, step, expect, answer, blank_code,
                 fill_answer, fill, panel_code, panel_out, recap, turn, run, pill, ASK, FILL,
                 slide, esc, _highlight)
from xml_data import TEXT, lines_of, find_line, wrap
from xml_checks import CARD_ANSWERS, CHECK_ANSWERS, ERRORS

L_DATE, L_ADDRESS, L_TAX, L_CODE, L_NOTES = ERRORS
LINES_TEXT = ", ".join(str(n) for n in ERRORS[:-1]) + f" and {ERRORS[-1]}"

P2 = "Part 2 · Validate"


def turn_one(label):
    """The run-block cue for a block of one cell."""
    return pill("turn", f"Your turn: {label}", "Code")


# The second try: the first try with its five errors fixed. It is the accepted invoice except for
# the technical support line, still at the old rate (650.00): valid, and wrong (Part 3). Setup writes
# it as second-try.xml, which Part 3 reads. Step 2.6 writes the student's own second try to a file of
# its own, my-second-try.xml, so that nothing a student does in 2.6 changes Part 3's results.
FIRST = TEXT["first-try.xml"]
STALE, RIGHT = ">650.00<", ">600.00<"
assert TEXT["invoice.xml"].count(RIGHT) == 1 and FIRST.count(STALE) == 1
SECOND = TEXT["second-try.xml"]
assert SECOND == TEXT["invoice.xml"].replace(RIGHT, STALE), "second-try.xml must be invoice.xml at 650.00"
_TAX = '    <TaxAmount currencyID="SGD">180.00</TaxAmount>\n'
_LINES = '    <LineExtensionAmount currencyID="SGD">2000.00</LineExtensionAmount>\n'
_fixed = (FIRST.replace("30/11/2026", "2026-11-30")
          .replace("<Name>Marina Bay Trading Co.</Name>\n",
                   "<Name>Marina Bay Trading Co.</Name>\n    <CompanyID>200512345M</CompanyID>\n")
          .replace(_TAX + _LINES, _LINES + _TAX)
          .replace("bank_transfer", "30")
          .replace("<Notes>", "<Note>").replace("</Notes>", "</Note>"))
assert _fixed == SECOND, "the five fixes must turn the first try into the second"

# 2.3: the element contract card for PaymentMethodCode
CARD_SRC = '''
card = {
    "Name":         "PaymentMethodCode",
    "Parent":       "___",
    "Compositor":   "___",
    "Cardinality":  "___",
    "Type":         "___",
    "Children":     "none",
    "Restrictions": "___",
    "Attributes":   "none",
}
check_card(card)
'''

# 2.5: the check each of the five errors fails
CHECKS_CELL = f'''
# For each line the validator names: "name", "order", "how many" or "value"
checks = {{
    {L_DATE}:  "___",   # IssueDate
    {L_ADDRESS}: "___",   # Address, where the schema expects CompanyID
    {L_TAX}: "___",   # TaxAmount
    {L_CODE}: "___",   # PaymentMethodCode
    {L_NOTES}: "___",   # Notes
}}
check_checks(checks)
'''


def _short(output, name):
    """xmllint's messages with "<file>:<line>: element X: ... error : " cut to "line N: "."""
    return [re.sub(rf"^{re.escape(name)}:(\d+): (?:element \w+: )?(?:Schemas )?validity error : ", r"line \1: ", l)
            for l in output.split("\n") if "validity error" in l]


CELLS.extend([
    md(r'''
---

## Part 2 — Validate: why the network rejected the invoice (~40 min)

The network does more than parse Kopi Tech's invoice. It checks the invoice against a schema that it publishes in advance, an **XSD** (XML Schema Definition). A file that parses *and* meets its schema is **valid**. Until Part 4 we use `invoice.xsd`, a shortened copy of that schema with the same short names as `invoice.xml`.

| An XSD says | Written as | In `invoice.xsd` |
|---|---|---|
| Which elements, by name | `<xs:element name="...">` | `IssueDate`, `Customer`, ... |
| In what order | `<xs:sequence>` (also `<xs:choice>`: one of; `<xs:all>`: any order) | `Supplier` before `Customer` |
| How many | `minOccurs`, `maxOccurs`: both 1 if not written | `Note` 0 or 1; `InvoiceLine` 1 or more |
| What kind of value | `type="..."`, or a restriction: a pattern, a list of codes | `xs:date`; payment codes 30, 42, 48 |
| Which attributes | `<xs:attribute ... use="required">` | `currencyID` on every amount |
'''),
    md("### 2.1–2.2 · The schema\n\nIn class, the lecturer runs these two cells on the screen. Run them too: "
       "2.3 needs the schema that 2.1 prints."),
    step("2.1", "Read the schema",
         body="A shortened copy of the schema that the network publishes. Find the children of the root element, "
              "in order. Then find the codes that `PaymentMethodCode` allows."),
    code("!cat invoice.xsd", label="2.1"),
    expect(f"The {len(TEXT['invoice.xsd'].rstrip().splitlines())} lines of `invoice.xsd`. `Invoice` is an "
           "`xs:sequence` of eight elements, from `InvoiceNumber` to `Note` (the only one with `minOccurs=\"0\"`). "
           "Named types follow: `PartyType`; `AmountType`, a complex type with simple content: its text is an "
           "`xs:decimal`, and `xs:extension` adds the `currencyID` attribute; and `PaymentMethodCodeType`, with the "
           "codes 30, 42 and 48."),
    step("2.2", "Is the accepted invoice valid?",
         body="`--xsd` gives the magic a schema. Now it checks that the file is valid, not only that it parses."),
    code("%xpath --xsd invoice.xsd invoice.xml", label="2.2"),
    expect("`✓ Valid`, then xmllint's own line, `invoice.xml validates`."),

    md("### Your turn: 2.3 · Read one declaration"),
    step("2.3", "An element contract card for `PaymentMethodCode`",
         body="A contract card collects, in eight fields, what the XSD says about one element. Fill it in for "
              "`PaymentMethodCode` from `invoice.xsd` (2.1); two fields are done. `check_card`, from the Helpers "
              "cell, says which fields match the schema, with a hint for the others. Put a guess in every blank: "
              "while a blank is left, the cell only prints a reminder. Write the cardinality as (min, max).",
         task="Parent, Compositor, Cardinality, Type and Restrictions."),
    blank_code(CARD_SRC, label="2.3", answers=CARD_ANSWERS, done=fill(CARD_SRC.strip("\n"), CARD_ANSWERS)),
    fill_answer("2.3", CARD_SRC, "py",
                "`PaymentMethodCode` is declared in `PaymentMeansType`, the type of `PaymentMeans`, inside an "
                "`xs:sequence`. Its `xs:element` has no `minOccurs` or `maxOccurs`, so it must appear exactly once: "
                "(1, 1). Its type, `PaymentMethodCodeType`, is a simple type: text with a restriction, a list of "
                "codes (an enumeration): 30, 42 or 48. A simple type has no children and no attributes."),
    expect("`8 of 8 fields match the contract.`"),

    md("### Your turn: 2.4 · The first try"),
    step("2.4", "Check Kopi Tech's first try against the schema",
         body="`first-try.xml` is the XML that Kopi Tech's export code first wrote from `invoice.json`: the file "
              "the network rejected."),
    code("%xpath --xsd invoice.xsd first-try.xml", label="2.4"),
    expect(f"`✗ Validation failed:`, then five messages, at lines {LINES_TEXT} of `first-try.xml`, and "
           "`first-try.xml fails to validate`. Each message names one element. Here each of the five errors "
           "gave one message. But a validator can also hide errors: once an element is out of place, it may skip "
           "the rest of its parent. So, as with Part 1's parser, fix what it reports, then check again until it "
           "says Valid."),
    md("### If you have time, or after the lecture: 2.5 · Which check does each error fail?\n\n"
       "In class, slide 21 asks this as a show of hands."),
    step("2.5", "Which check does each error fail?",
         body="Name the check that each message reports: `name` (an element the schema does not declare), "
              "`order` (an element in the wrong place in an `xs:sequence`), `how many` (too few or too many of an "
              "element) or `value` (the wrong kind of value). Read each message with `first-try.xml` and the "
              "schema open. To see the file with line numbers, run `!cat -n first-try.xml` in a new cell. Put a "
              "guess in every blank: while a blank is left, the cell only prints a reminder; with a guess in each, "
              "`check_checks` marks every line.",
         task="one word, or two, for each line."),
    blank_code(CHECKS_CELL, label="2.5", answers=CHECK_ANSWERS, done=fill(CHECKS_CELL.strip("\n"), CHECK_ANSWERS)),
    fill_answer("2.5", CHECKS_CELL, "py",
                f"Line {L_DATE} is `value`: `30/11/2026` is not an `xs:date`, which is written 2026-11-30. Line {L_ADDRESS} is "
                "`how many`: the message names `Address`, but `Address` is correct. `Customer` has no `CompanyID`, "
                "and the schema needs exactly one. A validator reports where it noticed a problem, which is not "
                f"always where the problem is. Line {L_TAX} is `order`: `TaxAmount` comes before `LineExtensionAmount`. "
                f"Line {L_CODE} is `value`: `bank_transfer` is not one of the codes. Line {L_NOTES} is `name`: the schema "
                "declares `Note`, not `Notes`."),
    expect("`5 of 5 right.`"),

    block("2.6", "2.7", "Fix it"),
    step("2.6", "Write the second try",
         body="This cell writes `my-second-try.xml`, your own second try. At the start it is a copy of the first "
              "try. Edit it so that the file meets the schema: fix what the five messages report, and leave the "
              "amounts as they are. Then run it and 2.7. Marina Bay Trading's UEN, which was missing from Kopi "
              "Tech's customer record, is `200512345M`. The validator gives line numbers in the file. In this "
              "cell, line 1 is `%%writefile`, so line 4 of the file is line 5 of the cell. Part 3 uses "
              "`second-try.xml`, the second try as Kopi Tech sent it, which Setup wrote: your file does not change it."),
    code("%%writefile my-second-try.xml\n" + FIRST.rstrip("\n"), label="2.6",
         test="%%writefile my-second-try.xml\n" + SECOND.rstrip("\n")),
    answer("Five fixes, one for each message, on six lines: the two totals swap places.\n\n```xml\n"
           "  <IssueDate>2026-11-30</IssueDate>\n"
           "    <CompanyID>200512345M</CompanyID>          <!-- added after the Customer's Name -->\n"
           "    <LineExtensionAmount currencyID=\"SGD\">2000.00</LineExtensionAmount>\n"
           "    <TaxAmount currencyID=\"SGD\">180.00</TaxAmount>    <!-- now after LineExtensionAmount -->\n"
           "    <PaymentMethodCode>30</PaymentMethodCode>\n"
           "  <Note>Payment within 30 days of the invoice date.</Note>\n"
           "```\n\n"
           "`bank_transfer` is a credit transfer, code 30 in the list that Peppol uses. Code 42, payment to a "
           "bank account, also passes the schema, so Kopi Tech must decide which code it means, once, in its "
           "export code. Did you also change the technical support line's 650.00? The schema does not ask for "
           "that change. Keep the thought for the end of Part 2.\n\nThe whole corrected cell:\n\n```xml\n"
           "%%writefile my-second-try.xml\n" + SECOND.rstrip("\n") + "\n```"),
    step("2.7", "Is your second try valid?"),
    code("%xpath --xsd invoice.xsd my-second-try.xml", label="2.7"),
    expect("`✓ Valid` and `my-second-try.xml validates`. If you see 2.4's five messages again, 2.6 still holds the "
           "first try: edit it, then run 2.6 and 2.7 again. If you see fewer, fix the line that the first message "
           "names, and run both again. If it says `✗ Could not read the file`, run 2.6 first."),

    md("### If you have time, or after the lecture: 2.8–2.9 · What a DTD can say\n\n"
       "In class, the slides ask the question in 2.9 and show the result. Run these two cells if you have time, "
       "or after the lecture."),
    step("2.8", "The same structure as a DTD",
         body="A DTD (Document Type Definition) is an older kind of schema for XML. In a DTD, `,` means in this "
              "order, `|` one of, `?` 0 or 1, `*` 0 or more, `+` 1 or more, and no mark exactly 1. `#PCDATA` is "
              "text. `<!ATTLIST>` declares an element's attributes."),
    code("!cat invoice.dtd", label="2.8"),
    expect(f"{len(TEXT['invoice.dtd'].rstrip().splitlines())} lines: an `<!ELEMENT>` for each element, "
           "and an `<!ATTLIST>` for each amount's `currencyID`, `(SGD | MYR | USD) #REQUIRED`."),
    step("2.9", "Check the first try against the DTD",
         body="`--dtd` checks the file against a DTD.",
         ask="The XSD found five errors in the first try. Which of them will the DTD find?"),
    code("%xpath --dtd invoice.dtd first-try.xml", label="2.9"),
    answer("**Three of the five.** It finds `Notes` (in two messages: as content that `Invoice` does not allow, "
           "and as an element with no declaration), the missing `CompanyID` in `Customer`, and the order in "
           "`MonetaryTotal`. It misses `30/11/2026` and `bank_transfer`: to a DTD, the content of an element is "
           "`#PCDATA`, any text. A DTD can list the values that an *attribute* may take, as it does for "
           "`currencyID`, but not the text of an element, and it has no dates or numbers. That is why XSD "
           "replaced DTDs for data like this."),
    md(r'''
### Valid, and still wrong

The second try is valid: yours, in `my-second-try.xml`, and Kopi Tech's, in `second-try.xml`, which Part 3 uses. Now add up the four `LineAmount` values of `second-try.xml` and compare the sum with `LineExtensionAmount`: 1200.00 + 650.00 + 150.00 + 50.00 = 2050.00, but the total says 2000.00. The technical support line says 5 hours at a `UnitPrice` of 120.00, but its amount is 650.00: the amount that Kopi Tech's billing service calculated at last month's rate of 130.00. The billing service took the total from the quantities and prices, but left this line's own amount at the old rate. Every value has the right type, so the XSD accepts the file. The network rejected the second try anyway, because of a Peppol business rule, **BR-CO-10**: the line amounts must add up to the total. A schema checks the form of each value, one element at a time. It does not add values up. Part 3 finds the 650.00 with XPath, as that rule does.
'''),
    md(r'''
### What Part 2 showed

- **Valid** means well-formed *and* meeting a schema. The network checks every invoice against an XSD that it publishes, and Kopi Tech cannot change it.
- **An XSD says** which elements, in what order (`xs:sequence`; `xs:choice`, `xs:all`), how many (`minOccurs`, `maxOccurs`, both 1 if not written: the (min, max) pairs of Topic 2), what kind of value (built-in types, patterns, code lists) and which attributes (`use="required"`).
- **The element contract card** reads the declaration of one element into eight fields. Topic 8 reads an ontology with the same kind of card.
- **A validator can hide errors.** Here each of the five errors gave one message, but once an element is out of place, a validator may skip the rest of its parent. Fix what it reports, then check again until it says Valid. A message names the place where it noticed the error, which is not always the cause (the missing `CompanyID`).
- **Each error came from the JSON**: a date written for people, a field that Kopi Tech did not have, fields whose order meant nothing, and the billing app's own code and name.
- **A DTD** checks names, order and how many, but not kinds of value: the text of an element is `#PCDATA`.
- **Valid is not correct**: a schema checks the form of each value, not that the values add up.
'''),
])

SECTIONS["s2"] = {"description": "Part 2: validate — the XSD, the first try's five errors, and what a DTD misses",
                  "start": "p2-title"}


@slide_fn
def p2_title(C, O):
    body = '''
<p class="eyebrow">Part 2 · 40 min</p>
<h1>Validate: why the network rejected the invoice</h1>
<p class="lede">The schema is an XSD (XML Schema Definition). It says which elements an invoice has, in what order, how many of each, and what kind of value each one holds.</p>
''' + recap("Part 1", "An XML document is a tree of elements, attributes and text. Well-formed means it "
                      "parses. Until a schema says otherwise, every value is text.")
    return slide("p2-title", body=body, cls="opener", notes="""
Part 2 explains the five messages from the opening. By the end, each one has a name (the check it fails), a rule in the schema, and a cause in Kopi Tech’s JSON. Then a DTD, the older kind of schema, which the past papers still ask about.""")


@slide_fn
def p2_contract(C, O):
    start = find_line("invoice.xsd", '<xs:element name="Invoice">')
    xsd = [l[2:] for l in lines_of("invoice.xsd", start, start + 13)]
    assert xsd[-1] == "</xs:element>", xsd
    body = f'''
<div class="cols">
{panel_code(xsd, lang="xml")}
<div class="stack grow">
<p class="note"><b>Names:</b> each xs:element is an element the invoice may hold.</p>
<p class="note"><b>Order:</b> xs:sequence sets the order.</p>
<p class="note"><b>How many:</b> minOccurs and maxOccurs. Both are 1 if not written, so only Note is optional.</p>
<p class="note"><b>Kind of value:</b> the type, here or in a named type further down.</p>
{panel_code(C["2.2"].split(chr(10)), lang="xpath")}
{panel_out(O["2.2"], cls="fragment")}
</div>
</div>'''
    return slide("p2-contract", eyebrow=P2, tags=[run("2.2")],
                 title="The network’s schema, shortened: invoice.xsd", body=body, notes="""
Run 2.1 and 2.2 yourself, on the screen, about three minutes: they need nothing from students, and it saves a switch to Colab. 2.1 prints the whole XSD: ask the class to find the eight children of the root, in order, and the payment codes. Students run 2.1 themselves in the next block, for the card.

This is the root of the schema, in the shortened copy that we use until Part 4; the real Peppol schema has the same ideas and far more elements. An XSD is itself written in XML: xs:element declares an element, and xs:sequence says that its children come in this order. minOccurs and maxOccurs say how many; if they are not written, both are 1, so every element here must appear exactly once, except Note. The types point further down the file, to named types such as PartyType.

2.2 gives the magic a schema with --xsd. Now valid means more than well-formed: the file meets the schema. The accepted invoice passes.""")


@slide_fn
def p2_types(C, O):
    def xsd_line(text):
        return lines_of("invoice.xsd", find_line("invoice.xsd", text))[0].strip()

    date = xsd_line('name="IssueDate"')
    pattern = xsd_line("<xs:pattern")
    code30 = xsd_line('<xs:enumeration value="30"/>')
    attr = xsd_line('<xs:attribute name="currencyID"')
    attr_lines = ['<xs:attribute name="currencyID"', '    type="CurrencyType" use="required"/>']
    assert attr == '<xs:attribute name="currencyID" type="CurrencyType" use="required"/>', attr
    rules = [
        ("A built-in type", [date], "A date is written 2026-11-30: year, month, day. Other types here: xs:decimal, xs:positiveInteger, xs:string."),
        ("A pattern", [pattern], "A company number (UEN): nine digits, then a capital letter."),
        ("A list of codes", [code30], "Only 30, 42 or 48. The codes come from UNCL4461, the list that Peppol uses."),
        ("A required attribute", attr_lines, "Every amount says its currency: SGD, MYR or USD. The amount is an xs:decimal; xs:extension adds the attribute."),
    ]
    cards = "".join(
        f'<div class="card"><h3>{esc(h)}</h3>'
        + "".join(f'<p class="mono">{_highlight(l, "xml")}</p>' for l in ls)
        + f'<p class="body">{esc(b)}</p></div>'
        for h, ls, b in rules)
    body = f'''
<div class="cards two">{cards}</div>
<p class="note">A simple type holds only text, with rules; a complex type has child elements or attributes. A value of the wrong kind fails even in the right place: two of the first try’s errors are like this.</p>'''
    return slide("p2-types", eyebrow=P2, title="Types, patterns and code lists", body=body, notes="""
In Part 1 every value was text. The schema gives each value a kind. A built-in type: xs:date is always year-month-day, so 30/11/2026 fails. A pattern, a regular expression: a UEN is nine digits and a letter. A list of codes: Peppol uses code lists kept by the UN, here UNCL4461 for how an invoice is paid. And attributes: every amount must say its currency, from a list of three.

The amount itself is an xs:decimal with an attribute; in XSD this is called a simple content extension. The past papers ask about use="required": an attribute that must be there.""")


@slide_fn
def p2_card(C, O):
    rows = [
        ("Name", "xs:element name=\"…\"", "InvoiceLine"),
        ("Parent", "the element whose type declares it", "InvoiceLines"),
        ("Compositor: the order rule", "xs:sequence, xs:choice or xs:all around it", "xs:sequence"),
        ("Cardinality: how many", "minOccurs, maxOccurs: both 1 if not written", "(1, unbounded)"),
        ("Type", "type=\"…\", or a type written inside", "InvoiceLineType, complex"),
        ("Children", "the elements its type declares", "ItemName, Quantity, UnitPrice, LineAmount"),
        ("Restrictions", "a simple type’s pattern or list of values", "none: a complex type"),
        ("Attributes", "xs:attribute in its type", "none"),
    ]
    xsd = TEXT["invoice.xsd"]
    for needle in ['name="InvoiceLine" type="InvoiceLineType" maxOccurs="unbounded"', 'name="ItemName"',
                   'name="Quantity"', 'name="UnitPrice"', 'name="LineAmount"']:
        assert needle in xsd, needle
    trs = "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td><td>{esc(c)}</td></tr>" for a, b, c in rows)
    body = ('<table class="t"><tr class="thead"><th style="width:25%">Field</th>'
            '<th style="width:41%">Where to find it in the XSD</th><th style="width:34%">InvoiceLine</th></tr>'
            + trs + "</table>")
    return slide("p2-card", eyebrow=P2, title="The element contract card", body=body, notes="""
A contract card is a way to read a long schema: one element at a time, eight questions, each answered from one place in the XSD. Here it is filled in for InvoiceLine. Its cardinality is Topic 2’s (min, max): (1, unbounded), at least one line and no upper limit.

Real schemas are long; the Peppol invoice schema has thousands of lines. Nobody reads them from top to bottom. You read the card for the element you are writing or checking. In Topic 8, you read an ontology with the same kind of card, the property card.""")


@slide_fn
def p2_card_run(C, O):
    assert O["2.3"].strip().endswith("8 of 8 fields match the contract."), O["2.3"]
    body = f'''
<div class="cols">
{panel_code(C["2.3"].split(chr(10)), lang="py")}
{panel_out(O["2.3"], cls="grow fragment", label="Output · the answers")}
</div>
<p class="note fragment">A simple type is text with rules. It has no children and no attributes.</p>'''
    return slide("p2-card-run", eyebrow=P2, tags=[turn_one("2.3"), FILL, run("2.3")],
                 title="Fill in the card for PaymentMethodCode", body=body, notes="""
Your turn: 2.3, about four minutes. Fill in the card for PaymentMethodCode, from the XSD that 2.1 prints. check_card says which fields match, with a hint for the ones that do not. Tell them to put a guess in every blank: while one is left, the cell only prints a reminder, with no hints.

Show the answers. The parent is PaymentMeans: its type, PaymentMeansType, declares PaymentMethodCode. There is no minOccurs or maxOccurs, so (1, 1). The type is a named simple type, and its restriction is the list of codes. This card already shows the first try’s error in PaymentMethodCode: bank_transfer is not in the list.""")


@slide_fn
def p2_first(C, O):
    msgs = _short(O["2.4"], "first-try.xml")
    assert len(msgs) == 5, msgs
    assert [m.split(":")[0] for m in msgs] == [f"line {n}" for n in ERRORS], msgs
    body = f'''
{panel_code(C["2.4"].split(chr(10)), lang="xpath")}
{panel_out(wrap(chr(10).join(msgs), 104), cls="fragment", label="Output · 5 messages, shortened, then “first-try.xml fails to validate”")}
<p class="note fragment">Here each of the five errors gives one message. But a validator can hide errors: once an element is out of place, it may skip the rest of its parent. Fix, then check again.</p>
<p class="note fragment">Atomic type: a simple type that holds one value, not a list, such as xs:date. Facet ‘enumeration’: a list of allowed values.</p>'''
    return slide("p2-first", eyebrow=P2, tags=[turn_one("2.4"), run("2.4")],
                 title="The first try against the schema", body=body, notes="""
Your turn: 2.4, about three minutes. It runs the same check as the network; the messages are the ones from the opening. The next slide asks, as a show of hands, which check each message reports; step 2.5 is for after the lecture.

Point out the difference from Part 1. A parser that finds a broken tag loses its place, so one mistake can cause several messages. A validator works on a tree that has already parsed, so a broken tag cannot confuse it, and here each error gives one message. But a validator can hide errors: if IssueDate were missing, xmllint would print one message, at Supplier, and nothing about the other four errors, because it skips the rest of Invoice’s children. So the habit is the same as in Part 1: fix, then check again until it says Valid.

Two words in the messages: an atomic type is a simple type that holds one value, not a list: built in, such as xs:date, or derived from one, such as PaymentMethodCodeType; a facet is one rule of a simple type, here the enumeration, its list of codes.""")


@slide_fn
def p2_checks(C, O):
    assert O["2.5"].strip().endswith("5 of 5 right."), O["2.5"]
    rows = [
        (str(L_DATE), "IssueDate", "value", "\"issueDate\": \"30/11/2026\", a date written for people to read"),
        (str(L_ADDRESS), "Customer’s CompanyID", "how many", "the customer record has no UEN"),
        (str(L_TAX), "TaxAmount", "order", "\"totals\" lists tax first; the order of JSON fields means nothing"),
        (str(L_CODE), "PaymentMethodCode", "value", "\"paymentMethod\": \"bank_transfer\", the billing app’s own code"),
        (str(L_NOTES), "Notes", "name", "the field \"notes\""),
    ]
    j = TEXT["invoice.json"]
    for needle in ['"issueDate": "30/11/2026"', '"paymentMethod": "bank_transfer"', '"notes"', '"tax": 180.00']:
        assert needle in j, needle
    assert '"customer"' in j and "200512345M" not in j
    assert j.index('"tax"') < j.index('"lines": 2000.00')
    trs = "".join(f"<tr><td>{a}</td><td>{esc(b)}</td><td>{esc(c)}</td><td>{esc(d)}</td></tr>" for a, b, c, d in rows)
    names = ["IssueDate", "Address", "TaxAmount", "PaymentMethodCode", "Notes"]
    msgs = _short(O["2.4"], "first-try.xml")
    assert [f"line {n}: Element '{e}'" for n, e in zip(ERRORS, names)] == [m.split(":")[0] + ":" + m.split(":")[1] for m in msgs], msgs
    listed = " · ".join(f"line {n} {e}" for n, e in zip(ERRORS, names))
    body = (f'<p class="note">The five messages: {listed}. The four checks: name, order, how many, value.</p>'
            '<table class="t fragment"><tr class="thead"><th style="width:8%">Line</th>'
            '<th style="width:26%">Element</th><th style="width:15%">Check</th>'
            '<th style="width:51%">Where it came from in invoice.json</th></tr>' + trs + "</table>"
            f'<p class="note fragment">The message at line {L_ADDRESS} names Address, but Address is correct. A validator reports '
            'where it noticed the error, which is not always where the error is.</p>')
    return slide("p2-checks", eyebrow=P2,
                 title="Which check does each error fail?", body=body, notes="""
A show of hands, no cells: about three minutes. Take the five messages one at a time and ask which of the four checks each fails; then show the table. Step 2.5 is for after the lecture: students fill in the checks, and check_checks marks them.

The check column holds the four checks. The last column shows where each error came from: Kopi Tech’s JSON, turned into XML by export code that did not follow the schema. A date written for people. A field that Kopi Tech never stored. Fields in whatever order the code wrote them, because in JSON the order means nothing. And the billing app’s own payment code and field name.

The customer’s CompanyID is the one most students get wrong. The message is about Address, because the validator expected CompanyID there. The error is the missing CompanyID, so the check is how many.""")


@slide_fn
def p2_fix(C, O):
    lines = SECOND.split("\n")
    cust = lines.index("    <Name>Marina Bay Trading Co.</Name>") + 1
    wanted = [next(l for l in lines if "<IssueDate>" in l), lines[cust],
              next(l for l in lines if "<LineExtensionAmount" in l), next(l for l in lines if "<TaxAmount" in l),
              next(l for l in lines if "<PaymentMethodCode>" in l), next(l for l in lines if "<Note>" in l)]
    assert "CompanyID" in wanted[1]
    shown = [l.strip() for l in wanted]
    body = f'''
<div class="cols">
<div class="stack fragment">
<p class="label">my-second-try.xml · the six lines that changed</p>
{panel_code(shown, lang="xml")}
</div>
{panel_out(O["2.7"], cls="grow fragment")}
</div>
<p class="note">In a real system, you fix the code that writes the XML, once, not each invoice.</p>'''
    return slide("p2-fix", eyebrow=P2, tags=[turn("2.6", "2.7"), run("2.6"), run("2.7")],
                 title="Fix the first try", body=body, notes="""
Your turn: 2.6 and 2.7, eight minutes at most, then show the six lines, whether or not everyone has finished; the notebook’s Answer has the whole corrected cell. 2.6 writes my-second-try.xml, the student’s own second try. At the start it is a copy of the first try, and they edit it until 2.7 says Valid. The UEN they need, 200512345M, is in the step’s text: Kopi Tech’s customer record never had it. Part 3 reads second-try.xml, which Setup wrote, so a student who also changes the 650.00 does not change Part 3’s results.

Two points about the fixes. The payment code: bank_transfer is a credit transfer, code 30, but 42 also passes, so the company must decide once which code it means. And in a real system nobody fixes a file by hand: the export code changes, and every later invoice is right.""")


@slide_fn
def p2_dtd(C, O):
    all_lines = lines_of("invoice.dtd", 1, len(TEXT["invoice.dtd"].rstrip().split("\n")))
    pick = lambda start: next(l for l in all_lines if l.startswith(start))
    # The declarations that the five errors need: Notes, the date, CompanyID, the order in MonetaryTotal, the code
    dtd = (all_lines[:2] + [pick("<!ELEMENT IssueDate"), pick("<!ELEMENT Customer"), "…",
           pick("<!ELEMENT MonetaryTotal"), "…", pick("<!ELEMENT PaymentMethodCode")])
    assert dtd[0].startswith("<!ELEMENT Invoice") and dtd[-1] == "<!ELEMENT PaymentMethodCode (#PCDATA)>", dtd
    rows = [
        ("comma (,) and bar (|)", "in this order; one of"),
        ("? * + (no mark)", "0 or 1; 0 or more; 1 or more; exactly 1"),
        ("#PCDATA", "text: any text at all"),
    ]
    trs = "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td></tr>" for a, b in rows)
    body = f'''
{panel_code(dtd, lang="xml")}
<table class="t"><tr class="thead"><th style="width:34%">In a DTD</th><th>Means</th></tr>{trs}</table>'''
    return slide("p2-dtd", eyebrow=P2,
                 title="A DTD: which of the five errors will it find?", body=body, notes="""
A show of hands, no cells: about two minutes. Ask the question and take a show of hands for each of the five errors; the next slide shows the result. Students can run 2.8 and 2.9 if they have time, or after the lecture.

A DTD is the older kind of schema, written in its own syntax, not in XML. The past papers use DTD fragments with these marks: a question mark for optional, a star for any number, a plus for at least one. A DTD can say names, order and how many, and it can list the values of an attribute. It cannot say what kind of text an element holds: #PCDATA is any text.""")


@slide_fn
def p2_dtd_out(C, O):
    msgs = [re.sub(r"^first-try\.xml:(\d+): element \w+: validity error : ", r"line \1: ", l)
            for l in O["2.9"].split("\n") if "validity error" in l]
    assert len(msgs) == 4, O["2.9"]
    body = f'''
{panel_out(wrap(chr(10).join(msgs), 104), label="Output of 2.9 · 4 messages for 3 errors, shortened")}
<div class="cols">
<p class="note good grow fragment">Finds: Notes (twice), the missing CompanyID, and the order in MonetaryTotal.</p>
<p class="note bad grow fragment">Misses: 30/11/2026 and bank_transfer. To a DTD, the text of an element is #PCDATA, any text.</p>
</div>'''
    return slide("p2-dtd-out", eyebrow=P2,
                 title="The DTD finds three of the five errors", body=body, notes="""
Three of five. The DTD finds the structure errors: Notes gives two messages, once as content that Invoice does not allow and once as an element with no declaration. It misses both value errors, because a DTD has no types for the content of an element: no dates, no numbers, no code lists. It can limit an attribute to a list, as it does for currencyID, but not the text of an element.

That is why XSD replaced DTDs for data like invoices. DTDs are still used for documents, where the content is mostly text.""")


@slide_fn
def p2_correct(C, O):
    from lxml import etree, isoschematron

    sch = isoschematron.Schematron(etree.fromstring(TEXT["br-co-10.sch"].encode()), store_report=True)
    assert not sch.validate(etree.fromstring(SECOND.encode()))
    svrl = {"svrl": "http://purl.oclc.org/dsdl/svrl"}
    texts = [" ".join(t.split()) for t in sch.validation_report.xpath("//svrl:failed-assert/svrl:text/text()",
                                                                       namespaces=svrl)]
    rule_id = sch.validation_report.xpath("string(//svrl:failed-assert/@id)", namespaces=svrl)
    assert rule_id == "BR-CO-10" and len(texts) == 1, (rule_id, texts)
    amounts = [l.strip() for l in SECOND.split("\n") if "<LineAmount" in l]
    total = next(l.strip() for l in SECOND.split("\n") if "<LineExtensionAmount" in l)
    values = [float(re.search(r">([\d.]+)<", a).group(1)) for a in amounts]
    assert values == [1200.0, 650.0, 150.0, 50.0] and abs(sum(values) - 2050) < 1e-9, values
    body = f'''
{panel_code(amounts + ["…", total], lang="xml")}
<p class="note fragment">1200.00 + 650.00 + 150.00 + 50.00 = 2050.00, but the total says 2000.00.</p>
{panel_out(f"[{rule_id}] {texts[0]}", cls="fragment", label="The second try: rejected again · message shortened")}
<p class="note fragment">A schema checks the form of each value. It does not add values up. Peppol checks business rules after the schema: that is Part 3.</p>'''
    return slide("p2-correct", eyebrow=P2, title="The second try is valid. Is it correct?", body=body, notes="""
Ask before you show the answer: it is valid, so will the network accept it? Most say yes. Then add the four lines on the slide: 2050.00, but the total says 2000.00. The technical support line says 5 hours at 120.00, but its amount, 650.00, was calculated at last month’s rate of 130.00. Some students saw this difference in Part 1. Every value has the right type, so the XSD accepts the file.

The network rejects it again, because of a business rule: BR-CO-10, the line amounts must add up to the total. Peppol writes rules like this in Schematron, as XPath tests that run after the XSD. That is Part 3: XPath, and how this rule finds the 650.00.""")


@slide_fn
def p2_break(C, O):
    rows = [
        ("Names, order, how many", "yes", "yes"),
        ("Kind of value: a date, a code list", "yes", "no: text is #PCDATA"),
        ("That the values add up", "no", "no"),
    ]
    trs = "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td><td>{esc(c)}</td></tr>" for a, b, c in rows)
    body = f'''
<table class="t"><tr class="thead"><th style="width:44%">Does it check…</th><th style="width:20%">XSD</th><th style="width:36%">DTD</th></tr>{trs}</table>
<p class="note">After the break, Part 3 reads the invoice with XPath and finds the 650.00. If Colab disconnects, run the two Setup cells again.</p>'''
    return slide("p2-break", eyebrow="Break · 30 min", title="What the XSD and the DTD check", body=body, notes="""
Leave this slide up during the break. Valid means the file meets its schema. It says nothing about whether the numbers in the file are right. Part 3 starts from there.""")
