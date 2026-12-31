"""XML for Contracts code-along, Part 2 — Validate: why the network rejected it, and the contract
that says so."""
import re

from kit import (CELLS, SECTIONS, slide_fn, md, code, block, step, expect, answer, blank_code,
                 fill_answer, filled, fill, panel_code, panel_out, recap, turn, run, pill, ASK, FILL,
                 slide, esc, _highlight)
from xml_data import TEXT, lines_of, find_line, wrap
from xml_checks import CARD_ANSWERS, CHECK_ANSWERS

P2 = "Part 2 · Validate"


def turn_one(label):
    """The run-block cue for a block of one cell."""
    return pill("turn", f"Your turn: {label}", "Code")


# The second try: the first try with its five errors fixed. It is the accepted invoice except for
# the Premium rides line, still 96.00: valid, and wrong (Part 3).
FIRST = TEXT["first-try.xml"]
SECOND = TEXT["invoice.xml"].replace(">90.00<", ">96.00<")
assert TEXT["invoice.xml"].count(">90.00<") == 1
_TAX = '    <TaxAmount currencyID="SGD">27.00</TaxAmount>\n'
_LINES = '    <LineExtensionAmount currencyID="SGD">300.00</LineExtensionAmount>\n'
_fixed = (FIRST.replace("31/03/2025", "2025-03-31")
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
CHECKS_CELL = '''
# For each line the validator names: "name", "order", "how many" or "value"
checks = {
    4:  "___",   # IssueDate
    12: "___",   # Address, where the contract expects CompanyID
    37: "___",   # TaxAmount
    42: "___",   # PaymentMethodCode
    45: "___",   # Notes
}
check_checks(checks)
'''


def _short(output, name):
    """xmllint's messages with "<file>:<line>: element X: ... error : " cut to "line N: "."""
    msgs = [re.sub(rf"^{re.escape(name)}:(\d+): (?:element \w+: )?(?:Schemas )?validity error : ", r"line \1: ", l)
            for l in output.split("\n") if "validity error" in l]
    return msgs


CELLS.extend([
    md(r'''
---

## Part 2 — Validate: why the network rejected it, and the contract that says so (~35 min)

The network does not only parse RideLink's invoice. It checks it against a contract that it publishes in advance, an **XSD** (XML Schema Definition). A file that parses *and* meets its schema is **valid**.

| An XSD says | Written as | In `invoice.xsd` |
|---|---|---|
| Which elements, by name | `<xs:element name="...">` | `IssueDate`, `Customer`, ... |
| In what order | `<xs:sequence>` (also `<xs:choice>`: one of; `<xs:all>`: any order) | `Supplier` before `Customer` |
| How many | `minOccurs`, `maxOccurs`: both 1 when left out | `Note` 0 or 1; `InvoiceLine` 1 or more |
| What kind of value | `type="..."`, or a restriction: a pattern, a list of codes | `xs:date`; payment codes 30, 42, 48 |
| Which attributes | `<xs:attribute ... use="required">` | `currencyID` on every amount |
'''),
    block("2.1", "2.2", "The contract"),
    step("2.1", "Read the contract",
         body="The network publishes this file. Find the root element's children, in order; then find the codes "
              "that `PaymentMethodCode` allows."),
    code("!cat invoice.xsd", label="2.1"),
    expect(f"The {len(TEXT['invoice.xsd'].rstrip().splitlines())} lines of `invoice.xsd`. `Invoice` is an "
           "`xs:sequence` of eight elements, from `InvoiceNumber` to `Note` (the only one with `minOccurs=\"0\"`). "
           "Named types follow: `PartyType`, `AmountType`, `PaymentMethodCodeType` with the codes 30, 42 and 48."),
    step("2.2", "Is the accepted invoice valid?",
         body="`--xsd` gives the magic a schema: it now checks that the file is valid, not only that it parses."),
    code("%xpath --xsd invoice.xsd invoice.xml", label="2.2"),
    expect("`✓ Valid`, then xmllint's own line, `invoice.xml validates`."),

    md("### Your turn: 2.3 · Read one declaration"),
    step("2.3", "An element contract card for `PaymentMethodCode`",
         body="A contract card collects, for one element, what the XSD says about it, in eight fields. Fill it in "
              "for `PaymentMethodCode` from `invoice.xsd` (2.1); two fields are done. `check_card`, from the "
              "Helpers cell, says which fields match the contract, with a hint for the others. Cardinality is "
              "written (min, max).",
         task="Parent, Compositor, Cardinality, Type and Restrictions."),
    blank_code(CARD_SRC, label="2.3", answers=CARD_ANSWERS, done=fill(CARD_SRC.strip("\n"), CARD_ANSWERS)),
    fill_answer("2.3", CARD_SRC, "py",
                "`PaymentMethodCode` is declared in `PaymentMeansType`, the type of `PaymentMeans`, inside an "
                "`xs:sequence`. Its `xs:element` has no `minOccurs` or `maxOccurs`, so it must appear exactly once: "
                "(1, 1). Its type, `PaymentMethodCodeType`, is a simple type, text restricted to an enumeration: "
                "30, 42 or 48. A simple type has no children and no attributes."),
    expect("`8 of 8 fields match the contract.`"),

    block("2.4", "2.5", "The first try"),
    step("2.4", "Check RideLink's first try against the contract",
         body="`first-try.xml` is the XML that RideLink's export code first wrote from `invoice.json`, the file "
              "the network rejected."),
    code("%xpath --xsd invoice.xsd first-try.xml", label="2.4"),
    expect("`✗ Validation failed:`, then five messages, at lines 4, 12, 37, 42 and 45 of `first-try.xml`, and "
           "`first-try.xml fails to validate`. Each message names one element. Unlike Part 1's parser, the "
           "validator has the whole tree, so one problem does not set off others."),
    step("2.5", "Which check does each fail?",
         body="Name the check that each message reports: `name` (an element the contract does not declare), "
              "`order` (an element out of its place in an `xs:sequence`), `how many` (too few or too many of an "
              "element) or `value` (the wrong kind of value). Read each message with `first-try.xml` and the "
              "contract open: `!cat -n first-try.xml` in a new cell shows its line numbers.",
         task="one word, or two, for each line."),
    blank_code(CHECKS_CELL, label="2.5", answers=CHECK_ANSWERS, done=fill(CHECKS_CELL.strip("\n"), CHECK_ANSWERS)),
    fill_answer("2.5", CHECKS_CELL, "py",
                "Line 4 is `value`: `31/03/2025` is not an `xs:date`, which is written 2025-03-31. Line 12 is "
                "`how many`: the message names `Address`, but `Address` is fine; `Customer` has no `CompanyID`, and "
                "the contract needs exactly one. A validator reports where it noticed a problem, which is not "
                "always where the problem is. Line 37 is `order`: `TaxAmount` comes before `LineExtensionAmount`. "
                "Line 42 is `value`: `bank_transfer` is not one of the codes. Line 45 is `name`: the contract "
                "declares `Note`, not `Notes`."),
    expect("`5 of 5 right.`"),

    block("2.6", "2.7", "Fix it"),
    step("2.6", "Write the second try",
         body="This cell writes `second-try.xml`: as it stands, a copy of the first try. Edit it so that the "
              "file meets the contract, then run it and 2.7. Marina Bay Trading's UEN, which RideLink's client "
              "record lacked, is `200512345M`. A message's line number is the file's: in this cell, it is one "
              "line further down, below `%%writefile`."),
    code("%%writefile second-try.xml\n" + FIRST.rstrip("\n"), label="2.6",
         test="%%writefile second-try.xml\n" + SECOND.rstrip("\n")),
    answer("Five changes, one for each message:\n\n```xml\n"
           "  <IssueDate>2025-03-31</IssueDate>\n"
           "    <CompanyID>200512345M</CompanyID>          <!-- added after Customer's Name -->\n"
           "    <LineExtensionAmount currencyID=\"SGD\">300.00</LineExtensionAmount>\n"
           "    <TaxAmount currencyID=\"SGD\">27.00</TaxAmount>    <!-- now after LineExtensionAmount -->\n"
           "    <PaymentMethodCode>30</PaymentMethodCode>\n"
           "  <Note>Rides booked by Marina Bay Trading Co. staff, March 2025.</Note>\n"
           "```\n\n"
           "`bank_transfer` is a credit transfer, code 30 in the list that Peppol uses; 42, payment to a bank "
           "account, also passes the schema, so which code RideLink means is a decision it writes down once, in "
           "the export code. Did you also change Premium rides' 96.00? The contract does not ask for it: keep "
           "that thought for the end of Part 2."),
    step("2.7", "Is the second try valid?"),
    code("%xpath --xsd invoice.xsd second-try.xml", label="2.7"),
    expect("`✓ Valid` and `second-try.xml validates`. Not yet? Fix the first line that the first message names, "
           "then run 2.6 and 2.7 again."),

    block("2.8", "2.9", "What a DTD can say"),
    step("2.8", "The same structure as a DTD",
         body="A DTD (Document Type Definition) is XML's older kind of schema. In a DTD, `,` means in this order, "
              "`|` one of, `?` 0 or 1, `*` 0 or more, `+` 1 or more, and no mark exactly 1. `#PCDATA` is text. "
              "`<!ATTLIST>` declares an element's attributes."),
    code("!cat invoice.dtd", label="2.8"),
    expect(f"{len(TEXT['invoice.dtd'].rstrip().splitlines())} lines: an `<!ELEMENT>` for each element, "
           "and an `<!ATTLIST>` for each amount's `currencyID`, `(SGD | MYR | USD) #REQUIRED`."),
    step("2.9", "Check the first try against the DTD",
         body="`--dtd` validates against a DTD.",
         ask="The XSD found five problems in the first try. Which of them will the DTD find?"),
    code("%xpath --dtd invoice.dtd first-try.xml", label="2.9"),
    answer("**Three of the five.** It finds `Notes` (twice: as content `Invoice` does not allow, and as an element "
           "with no declaration), the missing `CompanyID` in `Customer`, and the order in `MonetaryTotal`. It "
           "misses `31/03/2025` and `bank_transfer`: to a DTD, an element's content is `#PCDATA`, any text at "
           "all. A DTD can list the values an *attribute* may take, as it does for `currencyID`, but not an "
           "element's text, and it has no dates or numbers. That is why XSD replaced DTDs for data like this."),
    md(r'''
### Valid, and still wrong

`second-try.xml` is valid. Add up its four `LineAmount` values, and compare the sum with `LineExtensionAmount`: 180.00 + 96.00 + 12.00 + 18.00 = 306.00, but the total says 300.00. The Premium rides line still has the stale 96.00 from RideLink's billing JSON (step 1.2). Every value has the right type, so the XSD is satisfied; the network rejected the second try all the same, with Peppol's business rule **BR-CO-10**: the lines must add up to the total. A schema checks each value's form, one element at a time; it does not add values up. Part 3 finds the 96.00 with XPath, as that rule does.
'''),
    md(r'''
### What Part 2 showed

- **Valid** means well-formed *and* meeting a schema. The network checks every invoice against an XSD that it publishes, and RideLink cannot change.
- **An XSD says** which elements, in what order (`xs:sequence`; `xs:choice`, `xs:all`), how many (`minOccurs`, `maxOccurs`, both 1 when left out: the (min, max) pairs of Topic 2), what kind of value (built-in types, patterns, code lists) and which attributes (`use="required"`).
- **The element contract card** reads one element's declaration into eight fields. Topic 8 reads an ontology with the same kind of card.
- **A validator reports each problem once**: the file parsed, so it checks every element. A message names where it noticed the problem, which is not always the cause (line 12).
- **Each error was a JSON habit**: a date written for people, a field RideLink did not have, keys whose order meant nothing, the app's own codes and names.
- **A DTD** checks names, order and how many, not kinds of value: an element's text is `#PCDATA`.
- **Valid is not correct**: a schema checks each value's form, not that the values add up.
'''),
])

SECTIONS["s2"] = {"description": "Part 2: validate — the XSD, the first try's five errors, and what a DTD misses",
                  "start": "p2-title"}


@slide_fn
def p2_title(C, O):
    body = '''
<p class="eyebrow">Part 2 · 35 min</p>
<h1>Validate: why the network rejected it</h1>
<p class="lede">The contract is an XSD: names, order, how many, and what kind of value. Read it, check the first try against it, and fix the first try.</p>
''' + recap("Part 1", "An XML document is one tree of elements, attributes and text, in order. Well-formed "
                      "means it parses; until a schema says otherwise, every value is text.")
    return slide("p2-title", body=body, cls="opener", notes="""
Part 2 explains the five messages from the opening. By the end, each one has a name (the check it fails), a rule in the contract, and a cause back in RideLink's JSON. Then a DTD, the older kind of schema, which the past papers still ask about.""")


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
<p class="note"><b>Order:</b> xs:sequence fixes it.</p>
<p class="note"><b>How many:</b> minOccurs and maxOccurs, both 1 unless written. Note is optional.</p>
<p class="note"><b>Kind of value:</b> type, here or in a named type further down.</p>
{panel_out(O["2.2"], cls="fragment")}
</div>
</div>'''
    return slide("p2-contract", eyebrow=P2, tags=[turn("2.1", "2.2"), run("2.2")],
                 title="The contract: an XSD that the network publishes", body=body, notes="""
Your turn: 2.1 and 2.2, about three minutes. 2.1 prints the whole XSD; ask them to find the root's eight children in order, and the payment codes.

This is the root of the contract. The XSD is itself XML: xs:element declares an element, xs:sequence says its children come in this order. minOccurs and maxOccurs say how many; left out, both are 1, so every element here must appear exactly once, except Note. The types point further down the file, to named types such as PartyType.

2.2 gives the magic a schema with --xsd. Valid now means more than well-formed: the file meets the contract. The accepted invoice passes.""")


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
        ("A built-in type", [date], "2025-03-31: year, month, day. Others here: xs:decimal, xs:positiveInteger, xs:string."),
        ("A pattern", [pattern], "A company number (UEN): nine digits, then a capital letter."),
        ("A list of codes", [code30], "30, 42 or 48, and nothing else: codes from UNCL4461, the list Peppol uses."),
        ("A required attribute", attr_lines, "Every amount says its currency: SGD, MYR or USD."),
    ]
    cards = "".join(
        f'<div class="card"><h3>{esc(h)}</h3>'
        + "".join(f'<p class="mono">{_highlight(l, "xml")}</p>' for l in ls)
        + f'<p class="body">{esc(b)}</p></div>'
        for h, ls, b in rules)
    body = f'''
<div class="cards two">{cards}</div>
<p class="note">A value of the wrong kind fails even when its element is in the right place, as the first try’s date and payment code do.</p>'''
    return slide("p2-types", eyebrow=P2, title="What kind of value: types, patterns, code lists", body=body, notes="""
In Part 1 every value was text. The schema gives each one a kind. A built-in type: xs:date is always year-month-day, so 31/03/2025 fails. A pattern, a regular expression: a UEN is nine digits and a letter. A list of codes: Peppol uses code lists maintained by the UN, here UNCL4461 for how an invoice is paid. And attributes: every amount must say its currency, from a list of three.

The amount itself is an xs:decimal with an attribute: in XSD, a simple content extension. The past papers ask about use="required": an attribute that must be there.""")


@slide_fn
def p2_card(C, O):
    rows = [
        ("Name", "xs:element name=\"…\"", "InvoiceLine"),
        ("Parent", "the element whose type declares it", "InvoiceLines"),
        ("Compositor", "xs:sequence, xs:choice or xs:all around it", "xs:sequence"),
        ("Cardinality", "minOccurs, maxOccurs: both 1 if left out", "(1, unbounded)"),
        ("Type", "type=\"…\", or a type written inside", "InvoiceLineType, complex"),
        ("Children", "the elements its type declares", "ItemName, Quantity, LineAmount"),
        ("Restrictions", "a simple type’s pattern or list of values", "none: a complex type"),
        ("Attributes", "xs:attribute in its type", "none"),
    ]
    xsd = TEXT["invoice.xsd"]
    for needle in ['name="InvoiceLine" type="InvoiceLineType" maxOccurs="unbounded"', 'name="ItemName"',
                   'name="Quantity"', 'name="LineAmount"']:
        assert needle in xsd, needle
    trs = "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td><td>{esc(c)}</td></tr>" for a, b, c in rows)
    body = ('<table class="t"><tr class="thead"><th style="width:20%">Field</th>'
            '<th style="width:46%">Where to find it in the XSD</th><th style="width:34%">InvoiceLine</th></tr>'
            + trs + "</table>")
    return slide("p2-card", eyebrow=P2, title="Read one element at a time: the element contract card", body=body,
                 notes="""
A contract card is a way to read a long schema: one element at a time, eight questions, each answered from one place in the XSD. Here it is worked for InvoiceLine. Its cardinality is Topic 2's (min, max): (1, unbounded), at least one line, no upper limit.

Real schemas are long: Peppol's invoice schema runs to thousands of lines. Nobody reads them top to bottom; you read the card for the element you are writing or checking. Topic 8 reads an ontology with the same kind of card, the property card.""")


@slide_fn
def p2_card_run(C, O):
    assert O["2.3"].strip().endswith("8 of 8 fields match the contract."), O["2.3"]
    body = f'''
<div class="cols">
{panel_code(C["2.3"].split(chr(10)), lang="py")}
{panel_out(O["2.3"], cls="grow fragment", label="Output · the answers")}
</div>
<p class="note fragment">A simple type is text with rules, so it has no children and no attributes.</p>'''
    return slide("p2-card-run", eyebrow=P2, tags=[turn_one("2.3"), FILL, run("2.3")],
                 title="Your card: PaymentMethodCode", body=body, notes="""
Your turn: 2.3, about four minutes. Fill in the card for PaymentMethodCode, from the XSD. check_card says which fields match, with a hint for the ones that don't.

Reveal the answers. The parent is PaymentMeans: its type, PaymentMeansType, declares PaymentMethodCode. No minOccurs or maxOccurs: (1, 1). The type is a named simple type, and its restriction is the code list. This card predicts error 4 of the first try: bank_transfer is not in the list.""")


@slide_fn
def p2_first(C, O):
    msgs = _short(O["2.4"], "first-try.xml")
    assert len(msgs) == 5, msgs
    assert [m.split(":")[0] for m in msgs] == ["line 4", "line 12", "line 37", "line 42", "line 45"], msgs
    body = f'''
{panel_code(C["2.4"].split(chr(10)), lang="xpath")}
{panel_out(wrap(chr(10).join(msgs), 104), cls="fragment", label="Output · 5 messages, then “first-try.xml fails to validate”")}
<p class="note fragment">Part 1’s parser gave seven messages for three slips. Here five problems give five messages: the file parsed, so the validator checks each element against its declaration.</p>'''
    return slide("p2-first", eyebrow=P2, tags=[turn("2.4", "2.5"), run("2.4")],
                 title="The first try against the contract: one message per problem", body=body, notes="""
Your turn: 2.4 and 2.5, about six minutes. 2.4 runs the same check the network ran; the messages are the opening slide's. 2.5 asks them to name the check each one fails.

Point out the difference from Part 1: a parser that meets a broken tag loses its place, so one slip sets off more messages. A validator works on a tree that parsed, element by element, so it reports each problem once.""")


@slide_fn
def p2_checks(C, O):
    assert O["2.5"].strip().endswith("5 of 5 right."), O["2.5"]
    rows = [
        ("4", "IssueDate", "value", "\"issueDate\": \"31/03/2025\", a date written for people"),
        ("12", "Customer’s CompanyID", "how many", "the client record has no UEN"),
        ("37", "TaxAmount", "order", "\"totals\" lists tax first: a JSON object’s keys have no order"),
        ("42", "PaymentMethodCode", "value", "\"paymentMethod\": \"bank_transfer\", the app’s own code"),
        ("45", "Notes", "name", "the key \"notes\""),
    ]
    j = TEXT["invoice.json"]
    for needle in ['"issueDate": "31/03/2025"', '"paymentMethod": "bank_transfer"', '"notes"', '"tax": 27.00']:
        assert needle in j, needle
    assert '"customer"' in j and "200512345M" not in j
    assert j.index('"tax"') < j.index('"lines": 300.00')
    trs = "".join(f"<tr><td>{a}</td><td>{esc(b)}</td><td>{esc(c)}</td><td>{esc(d)}</td></tr>" for a, b, c, d in rows)
    body = ('<table class="t fragment"><tr class="thead"><th style="width:8%">Line</th>'
            '<th style="width:26%">Element</th><th style="width:15%">Check</th>'
            '<th style="width:51%">Where it came from in invoice.json</th></tr>' + trs + "</table>"
            '<p class="note fragment">Line 12’s message names Address, but Address is fine: a validator reports where it '
            'noticed a problem, which is not always where the problem is.</p>')
    return slide("p2-checks", eyebrow=P2, tags=[FILL, run("2.5")],
                 title="Name each failure, then find where it came from", body=body, notes="""
Reveal the table after 2.5. The check column is the four checks; the last column is the real lesson: each error is a habit of RideLink's JSON, carried into XML by an export that never read the contract. A date written for people. A field RideLink never stored. Keys in whatever order the code wrote them, because in JSON the order means nothing. The app's own payment code and its own field name.

Line 12 is the one most get wrong. The message is about Address, because the validator expected CompanyID there; the problem is the missing CompanyID, a cardinality failure.""")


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
<div class="stack">
<p class="label">second-try.xml · the six lines that changed</p>
{panel_code(shown, lang="xml")}
</div>
{panel_out(O["2.7"], cls="grow fragment")}
</div>
<p class="note">In a real export, each fix goes once into the code that writes the XML, not into each invoice.</p>'''
    return slide("p2-fix", eyebrow=P2, tags=[turn("2.6", "2.7"), run("2.7")],
                 title="Fix the five mistakes, and check again", body=body, notes="""
Your turn: 2.6 and 2.7, about seven minutes. 2.6 writes second-try.xml; as it stands it is a copy of the first try, and they edit it until 2.7 says Valid. Give them the client's UEN, 200512345M: RideLink's record never had it.

Two points on the fixes. The payment code: bank_transfer is a credit transfer, 30, but 42 also passes; mapping the app's codes onto a standard list is a decision, written down once. And in a real system none of this is fixed by hand in a file: the export code changes, and every later invoice is right.""")


@slide_fn
def p2_dtd(C, O):
    dtd = lines_of("invoice.dtd", 1, 6)
    assert dtd[-1].startswith("<!ELEMENT Customer"), dtd
    rows = [
        (", and |", "in this order; one of"),
        ("? * + (no mark)", "0 or 1; 0 or more; 1 or more; exactly 1"),
        ("#PCDATA", "text: any text at all"),
        ("<!ATTLIST … #REQUIRED>", "an attribute that must be there, here from a list"),
    ]
    trs = "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td></tr>" for a, b in rows)
    body = f'''
{panel_code(dtd, lang="xml")}
<table class="t"><tr class="thead"><th style="width:34%">In a DTD</th><th>Means</th></tr>{trs}</table>'''
    return slide("p2-dtd", eyebrow=P2, tags=[turn("2.8", "2.9"), ASK],
                 title="A DTD says less. Which of the five will it find?", body=body, notes="""
Your turn: 2.8 and 2.9, about four minutes. Ask the question before they run 2.9, and take a show of hands for each of the five.

A DTD is the older kind of schema, written in its own syntax, not in XML. The past papers use DTD snippets with these marks: a question mark for optional, a star for any number, a plus for at least one. It can say names, order and how many, and it can list an attribute's values. What it cannot say is what kind of text an element holds: #PCDATA is any text.""")


@slide_fn
def p2_dtd_out(C, O):
    msgs = [re.sub(r"^first-try\.xml:(\d+): element \w+: validity error : ", r"line \1: ", l)
            for l in O["2.9"].split("\n") if "validity error" in l]
    assert len(msgs) == 4, O["2.9"]
    body = f'''
{panel_out(wrap(chr(10).join(msgs), 104), label="Output · 4 messages for 3 problems")}
<div class="cols">
<p class="note good grow fragment">Finds: Notes (twice), the missing CompanyID, the order in MonetaryTotal.</p>
<p class="note bad grow fragment">Misses: 31/03/2025 and bank_transfer. To a DTD, an element’s text is #PCDATA, any text.</p>
</div>'''
    return slide("p2-dtd-out", eyebrow=P2, tags=[run("2.9")],
                 title="The DTD finds three of the five", body=body, notes="""
Three of five. The DTD catches the structure: Notes is reported twice, once as content Invoice does not allow and once as an element with no declaration. It misses both value errors, because a DTD has no types for element content: no dates, no numbers, no code lists. It can restrict an attribute to a list, as it does for currencyID, but not an element's text.

That gap is why XSD replaced DTDs for data like invoices. DTDs live on in documents, where content is mostly text.""")


@slide_fn
def p2_correct(C, O):
    from lxml import etree, isoschematron

    sch = isoschematron.Schematron(etree.fromstring(TEXT["br-co-10.sch"].encode()), store_report=True)
    second = etree.fromstring(SECOND.encode())
    assert not sch.validate(second)
    texts = [" ".join(t.split()) for t in sch.validation_report.xpath(
        "//svrl:failed-assert/svrl:text/text()", namespaces={"svrl": "http://purl.oclc.org/dsdl/svrl"})]
    rule_id = sch.validation_report.xpath("string(//svrl:failed-assert/@id)",
                                          namespaces={"svrl": "http://purl.oclc.org/dsdl/svrl"})
    assert rule_id == "BR-CO-10" and len(texts) == 1, (rule_id, texts)
    amounts = [l.strip() for l in SECOND.split("\n") if "<LineAmount" in l]
    total = next(l.strip() for l in SECOND.split("\n") if "<LineExtensionAmount" in l)
    values = [float(re.search(r">([\d.]+)<", a).group(1)) for a in amounts]
    assert values == [180.0, 96.0, 12.0, 18.0] and abs(sum(values) - 306) < 1e-9
    body = f'''
{panel_code(amounts + ["…", total], lang="xml")}
<p class="note fragment">180.00 + 96.00 + 12.00 + 18.00 = 306.00, and the total says 300.00.</p>
{panel_out(f"[{rule_id}] {texts[0]}", cls="fragment", label="1 April: rejected again")}
<p class="note fragment">A schema checks each value’s form, element by element; it never adds values up. Peppol runs business rules after the XSD: Part 3.</p>'''
    return slide("p2-correct", eyebrow=P2,
                 title="second-try.xml is valid. Will the network accept it?", body=body, notes="""
Ask before revealing: valid, so accepted? Most say yes. Then add the four lines on the slide: 306, but the total says 300. The Premium rides line still says 96.00, the stale price from RideLink's billing JSON that some of them spotted in Part 1. Every value has the right type, so the XSD is satisfied.

The network rejects it again, with a business rule: BR-CO-10, the sum of the lines must equal the total. Peppol writes such rules in Schematron, as XPath tests that run after the XSD. That is Part 3: XPath, and how this rule finds the 96.00.""")


@slide_fn
def p2_break(C, O):
    rows = [
        ("Names, order, how many", "yes", "yes"),
        ("Kind of value: a date, a code list", "yes", "no: text is #PCDATA"),
        ("That values add up", "no", "no"),
    ]
    trs = "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td><td>{esc(c)}</td></tr>" for a, b, c in rows)
    body = f'''
<table class="t"><tr class="thead"><th style="width:44%">Does it check…</th><th style="width:20%">XSD</th><th style="width:36%">DTD</th></tr>{trs}</table>
<p class="note">After the break: Part 3 reads the invoice with XPath, and finds the 96.00 as the network does. If Colab disconnects, run the two Setup cells again.</p>'''
    return slide("p2-break", eyebrow="Break · 30 min", title="What Part 2 showed: valid, and what valid does not promise",
                 body=body, notes="""
Leave this up over the break. Valid means the file meets its schema; it says nothing about whether the numbers in it are right. Part 3 starts from that gap.""")
