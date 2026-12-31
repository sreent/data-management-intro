"""XML for Contracts code-along — the close: today's question answered, XML or JSON, the same checks in
JSON Schema, practice for after the lecture, and Topic 8."""
from kit import (CELLS, SECTIONS, slide_fn, md, step, expect, answer, blank_code, fill_answer, slide, recap,
                 esc)

CLOSE = "Close · Checks, and XML or JSON"


def xp(file, expr, ns=""):
    """An %%xpath cell: the magic, its options and file, then the expression."""
    return f"%%xpath {ns + ' ' if ns else ''}{file}\n{expr}"


# The three checks, in order: the notebook's table and slide close-question
CHECKS = [
    ("Well-formed", "the XML standard", "any XML parser, such as `%xpath invoice.xml`",
     "Part 1's three slips gave seven messages (1.4): fix the first, then check again"),
    ("Valid", "the network, in its XSD", "`%xpath --xsd invoice.xsd invoice.xml`",
     "the first try broke the schema in five places (2.4); a DTD finds three of them (2.9)"),
    ("Correct", "Peppol's business rules, and Kopi Tech's own", "XPath tests; Peppol publishes its rules in Schematron",
     "the second try fails BR-CO-10, 2050 against 2000 (3.8); quantity × unit price finds the line (3.9)"),
]

# Two flows of the same invoice: the notebook's table and slide close-choose
FLOWS = [
    ("Who sets the format", "Kopi Tech's team, which builds both ends", "The network: IRAS and Peppol"),
    ("Format", "JSON, as in Topic 6", "XML in UBL; the network does not take JSON"),
    ("The contract", "A JSON Schema that the team writes", "The network's XSD and Peppol's business rules"),
    ("Who can change it", "The team, in steps (Topic 6)", "Not Kopi Tech: it can only follow it"),
    ("Where it is checked", "Where Topic 6 put the checks", "By Kopi Tech before sending, and by the network on arrival"),
]

# What an XSD checks, and the JSON Schema keywords for the same check (textbook, section 7.7)
SAME_CHECKS = [
    ("Names", "Only the elements it declares", "`properties`; other names are errors only with `additionalProperties: false`"),
    ("Order", "`xs:sequence`", "None: an object's members have no order"),
    ("How many", "`minOccurs`, `maxOccurs`", "`required`; `minItems` and `maxItems` for an array"),
    ("Kind of value", "Types such as `xs:date`; patterns", "`type`; `pattern`"),
    ("Code lists", "`xs:enumeration`", "`enum`"),
    ("Sums across values", "None: Peppol's business rules (Part 3)", "None: rules in code"),
]


def plain(text):
    """Slide text: no code marks, and curly apostrophes as on the other slides."""
    return text.replace("`", "").replace("'", "’")

# Practice, after the lecture: label, title, question, file, --ns options, a path that works, why
PRACTICE = [
    ("P.1", "Christopher Nolan's films", "The titles of the films that Christopher Nolan directed.",
     "films.xml", "", "//film[director/@name='Christopher Nolan']/@title",
     "The predicate tests an attribute of a child: `director/@name` is the `name` of the film's `director`. Without "
     "`/@title` at the end, you get the whole `film` elements."),
    ("P.2", "The cast of Oppenheimer", "The names of the actors in *Oppenheimer*.",
     "films.xml", "", "//film[@title='Oppenheimer']/cast/actor/@name",
     "The predicate picks the film by its `title` attribute; then the path steps down through `cast` to each "
     "`actor`, as 3.10 showed it must."),
    ("P.3", "Films before 2015", "How many films came out before 2015?",
     "films.xml", "", "count(//film[@year < 2015])",
     "`@year < 2015` compares the attribute as a number, and `count()` gives how many films the path finds: "
     "*Interstellar* (2014) and *Inception* (2010)."),
    ("P.4", "Who directed Margot Robbie's film?", "The name of the director of the film in which Margot Robbie acts.",
     "films.xml", "", "//film[cast/actor/@name='Margot Robbie']/director/@name",
     "The predicate looks down from each film, through `cast`, to its actors' names. Going up works too: "
     "`//actor[@name='Margot Robbie']/../../director/@name`, as in 3.12."),
    ("P.5", "Roles whose description names Polonius",
     "The names of the roles whose `roleDesc` names Polonius. `--ns tei={TEI}` binds the prefix; write it on every "
     "step.",
     "castlist.xml", "--ns tei={TEI}", "//tei:castItem[tei:roleDesc/tei:name='Polonius']/tei:role/text()",
     "Every step needs the prefix, inside the predicate too: `tei:roleDesc/tei:name`. If one step has no prefix, "
     "the path finds nothing, as in 4.1."),
]
EXPECTED = {
    "P.1": '` title="Interstellar"`, ` title="Inception"` and ` title="Oppenheimer"`.',
    "P.2": '` name="Cillian Murphy"`.',
    "P.3": "`2`.",
    "P.4": '` name="Greta Gerwig"`.',
    "P.5": "`Ophelia` and `Laertes`: the two roles whose description names Polonius.",
}


def table(header, rows):
    """A markdown table."""
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(row) + " |" for row in rows]
    return "\n".join(lines)


def practice_cells():
    cells = []
    for label, title, question, file, ns, path, why in PRACTICE:
        blanks, done = xp(file, "___", ns), xp(file, path, ns)
        cells += [step(label, title, body=question, task="the whole expression."),
                  blank_code(blanks, label=label, answers=[path], done=done),
                  fill_answer(label, blanks, "xpath", why),
                  expect(EXPECTED[label])]
        if label == "P.4":
            cells.append(md(r'''
### Practice: a path in TEI

`castlist.xml` from Part 4, with its default namespace. `!cat castlist.xml` shows it.
'''))
    return cells


CELLS.extend([
    md(r'''
---

## Close — Where each check belongs, and when to use XML or JSON (~15 min)

### Today's question

*Kopi Tech must send its invoices in a format that someone else sets. How does it find out what the format requires, and check each invoice before it sends it?*

It finds out from what the network publishes: the schema, an XSD, which the element contract card reads one element at a time (Part 2), and Peppol's business rules, which are XPath tests (Part 3). It checks each invoice with the checks that the network runs, in this order:

''' + table(("Check", "Who sets the rules", "How to run it", "What it found today"),
            [(f"**{a}**", b, c, d) for a, b, c, d in CHECKS]) + r'''

Each check needs the one before it. A schema can check only a well-formed file (4.6), and a rule such as BR-CO-10 reads paths that only a valid file is sure to have: the schema requires a `LineExtensionAmount` in `MonetaryTotal`, so the path finds one. The textbook (Chapter 7) calls this *validate before submission*: Kopi Tech runs the checks itself, with the network's own schema and rules, before an invoice leaves its systems. The network runs them again when the invoice arrives, and a mistake found there means a rejected invoice, sent again later.

### XML or JSON?

Suppose Kopi Tech also shows each invoice in a customer portal of its own. The same invoice then goes two ways:

''' + table(("", "To Kopi Tech's own portal", "To Marina Bay Trading, through InvoiceNow"), FLOWS) + r'''

What decides it is who sets the format. Between a company's own services and apps, the company sets it, and JSON is the usual choice today. Where a regulator, a network or a standards body publishes the format, every sender follows it, and many of those formats are XML: Peppol's invoices, ISO 20022 payments, HL7 CDA health records. Documents that mix text and markup, such as TEI's plays and the files inside a `.docx`, are XML too. The textbook calls this the *trust boundary* distinction (Chapter 7).

### The same checks in JSON Schema

Topic 6's JSON Schema checks most of what an XSD checks, with its own keywords (the textbook, section 7.7):

''' + table(("Check", "XSD", "JSON Schema"), SAME_CHECKS) + r'''

Order is the one check with no JSON form: the members of a JSON object have no order. So the first try's `TaxAmount` error (2.5) could not happen in JSON. Neither language adds up values: a rule such as BR-CO-10 needs XPath tests, or code.

### What today showed

- **Parse:** an XML file is a tree of elements, attributes and text, and it must be well-formed (Part 1).
- **Validate:** a schema is a contract. An XSD says which elements, in what order, how many, and what kind of value; a DTD says less (Part 2), and RelaxNG says the same in other words (Part 4).
- **Extract:** XPath reads values out of the tree, and business rules are XPath tests (Part 3).
- **Namespaces:** real formats put their names in namespaces, and a path needs a bound prefix on every step (Part 4).
- **The order of the checks:** well-formed, then valid, then correct, before the invoice is sent.

### Next: Topic 8

Topic 8 turns the films into a graph of facts, in RDF: it starts from the Dune entry of `films.xml`. Its contract is an ontology. An invoice that broke today's XSD was rejected; a fact that breaks the ontology is accepted, because the ontology describes the data but does not check it.

---

## Practice, after the lecture (~30 min)

Questions in the style of the past papers, on today's files. Write each path from the question. The **Expected** line says what a right path prints, and the collapsed **Answer** has one path that works, and why. Another path that prints the same is right too.

### Practice: paths on `films.xml`

`films.xml` has five films; 3.10 shows the first. Each `film` has `id`, `title` and `year` attributes, a `director`, and a `cast` of `actor` elements, whose `name` and `role` are attributes. `!cat films.xml` shows the whole file.
'''),
    *practice_cells(),
    md("### Practice: two flows, two contracts"),
    step("P.6", "The portal and InvoiceNow",
         body="Kopi Tech plans a customer portal of its own, where Marina Bay Trading can see each invoice as soon as "
              "it is made. Kopi Tech's team builds both the billing service and the portal, and adds fields every few "
              "weeks. Each month, the same invoice also goes to Marina Bay Trading through InvoiceNow.\n\n"
              "For each of the two flows, answer in a sentence or two:\n\n"
              "- (a) Which format, and which kind of schema?\n"
              "- (b) Who can change the schema?\n"
              "- (c) Where is each invoice checked, and what does a missing check cost?"),
    md("*Your answer:* double-click this cell to write it."),
    answer(r'''
**(a)** The portal: JSON, with a JSON Schema (Topic 6). InvoiceNow: XML in UBL, with the network's XSD and Peppol's business rules.

**(b)** The portal's schema is Kopi Tech's: its team can change it, in steps, as in Topic 6's Part 4. The network's schema and rules belong to the network; Kopi Tech can only follow them.

**(c)** The portal: where Topic 6's Part 5 put the checks, in the API, the database and the readers' tests. A missing check lets bad data into Kopi Tech's own systems, where its own team must find it. InvoiceNow: Kopi Tech checks each invoice before sending, with the network's own XSD and rules, and the network checks it again on arrival. Without Kopi Tech's own check, a mistake is found only when the network rejects the invoice: Kopi Tech must fix it and send it again, and Marina Bay Trading gets it late.

Past papers ask for this kind of judgement, for many marks: March 2023, Q2(i), asked for 13 marks how well XML suits word-processing documents, and what a relational model would bring. Say what each choice gains and what it costs.
'''),
])

SECTIONS["close"] = {"description": "Close: today's question answered (well-formed, valid, correct, before sending), "
                                    "XML or JSON, the same checks in JSON Schema, practice after the lecture, "
                                    "and Topic 8",
                     "start": "close-title"}


@slide_fn
def close_title(C, O):
    body = '''
<p class="eyebrow">Close · 15 min</p>
<h1>Where each check belongs, and when to use XML or JSON</h1>
<p class="lede">Today’s question, answered. Then the choice between XML and JSON, and what to practise after the lecture.</p>
''' + recap("Part 4", "Real formats put their names in namespaces: bind a prefix to each namespace’s URI, and "
                      "write it on every step. RelaxNG says what a DTD and an XSD say, in its own words.")
    return slide("close-title", body=body, cls="opener", notes="""
Fifteen minutes. The close answers the question from the start of the lecture, asks when to use XML at all, and shows the practice for after the lecture.""")


@slide_fn
def close_question(C, O):
    assert O["1.4"].count("parser error") == 7, O["1.4"]
    assert O["2.4"].count("Schemas validity error") == 5, O["2.4"]
    assert O["3.8"].strip() == "false", O["3.8"]
    body = '''
<p class="lede">Kopi Tech must send its invoices in a format that someone else sets. How does it find out what the format requires, and check each invoice before it sends it?</p>
<div class="cards">
<div class="card"><h3>1. Well-formed</h3><p class="body">Any XML parser checks it. Part 1’s three slips gave seven messages: fix the first, then check again.</p></div>
<div class="card"><h3>2. Valid</h3><p class="body">Against the network’s XSD, which the contract card reads (Part 2). The first try broke it in five places.</p></div>
<div class="card"><h3>3. Correct</h3><p class="body">Peppol’s business rules, which are XPath tests, and Kopi Tech’s own. The second try failed BR-CO-10 (Part 3).</p></div>
</div>
<p class="note">Kopi Tech runs all three before it sends an invoice, with the network’s own schema and rules. The network runs them again when the invoice arrives.</p>'''
    return slide("close-question", eyebrow=CLOSE, title="Today’s question", body=body, notes="""
Back to the question from the start. Ask the class first: what does Kopi Tech need to do, so that the network stops rejecting its invoices? Then the answer, in two halves. It finds out what is required from what the network publishes: the XSD, which the contract card reads one element at a time, and the business rules. It checks each invoice with the same three checks the network runs, in order.

The order matters. A schema can check only a well-formed file, and a rule such as BR-CO-10 reads paths that only a valid file is sure to have. The textbook, Chapter 7, calls this validate before submission. Topic 11’s capstone applies it to RideLink’s monthly e-invoices: each is checked against the XSD after the XML is made and before it is sent.""")


@slide_fn
def close_choose(C, O):
    rows = "".join(f"<tr><td>{esc(plain(a))}</td><td>{esc(plain(b))}</td><td>{esc(plain(c))}</td></tr>"
                   for a, b, c in FLOWS)
    body = f'''
<p class="lede">Suppose Kopi Tech also shows each invoice in a customer portal of its own.</p>
<table class="t"><tr class="thead"><th style="width:22%"></th><th style="width:36%">To Kopi Tech’s own portal</th>
<th style="width:42%">To Marina Bay Trading, through InvoiceNow</th></tr>{rows}</table>
<p class="note">Who sets the format decides. Between a company’s own services, JSON is the usual choice. Where a regulator or a network publishes the format, the sender follows it, and many such formats are XML.</p>'''
    return slide("close-choose", eyebrow=CLOSE, title="XML or JSON?", body=body, notes="""
Ask first: Kopi Tech must make XML for the network anyway, so should the portal get XML too? Let a few students answer. The portal is inside Kopi Tech: one team builds both ends and changes the fields every few weeks, so JSON with a JSON Schema that the team owns fits, as in Topic 6. The invoice to Marina Bay Trading crosses to another company through a network whose format is set by others, so Kopi Tech follows it.

The textbook, Chapter 7, calls this the trust boundary distinction. The opening slide’s list of where XML is used today is the same list: payments, e-invoices, filings and health records, where a regulator or a standards body publishes the schema. The one other place XML stays is documents that mix text and markup, such as TEI’s plays and the files inside a .docx.

Past papers ask for this kind of judgement for many marks, so ask students to give the reason, not only the choice.""")


@slide_fn
def close_json(C, O):
    rows = "".join(f"<tr><td>{esc(plain(a))}</td><td>{esc(plain(b))}</td><td>{esc(plain(c))}</td></tr>"
                   for a, b, c in SAME_CHECKS)
    body = f'''
<table class="t"><tr class="thead"><th style="width:20%">Check</th><th style="width:33%">XSD</th>
<th style="width:47%">JSON Schema (Topic 6)</th></tr>{rows}</table>
<p class="note">Order is the one check with no JSON form, so the first try’s TaxAmount error could not happen in JSON.</p>'''
    return slide("close-json", eyebrow=CLOSE, title="The same checks in JSON Schema", body=body, notes="""
For the portal, Kopi Tech would write a JSON Schema, as the teams did in Topic 6. Most of today’s checks have a JSON Schema keyword. Two differences are worth saying aloud. An XSD rejects any element it does not declare; JSON Schema accepts other names unless additionalProperties is false. And JSON has no order to check: the members of an object have no order, so the first try’s TaxAmount error, an order error, could not happen in JSON. Topic 11’s capstone makes the same point.

Neither language adds up values. BR-CO-10 needs XPath tests in XML, or code in either case. The textbook, section 7.7, has this comparison in more detail.""")


@slide_fn
def close_next(C, O):
    def lines(label):
        return [l.strip() for l in O[label].split("\n") if l.strip()]
    assert lines("P.1") == ['title="Interstellar"', 'title="Inception"', 'title="Oppenheimer"'], lines("P.1")
    assert lines("P.2") == ['name="Cillian Murphy"'], lines("P.2")
    assert lines("P.3") == ["2"], lines("P.3")
    assert lines("P.4") == ['name="Greta Gerwig"'], lines("P.4")
    assert lines("P.5") == ["Ophelia", "Laertes"], lines("P.5")
    rows = [
        ("P.1–P.4 · Paths on films.xml, written from the question", "Part 3: predicates, attributes and count()"),
        ("P.5 · A path on the TEI cast list", "Part 4: a prefix on every step"),
        ("P.6 · Two flows, two contracts, in a few sentences", "Today’s question, with Topic 6"),
    ]
    trs = "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td></tr>" for a, b in rows)
    body = f'''
<p class="lede">The notebook ends with about 30 minutes of practice, in the style of the past papers.</p>
<table class="t"><tr class="thead"><th style="width:58%">In the notebook, after the lecture</th>
<th style="width:42%">What it practises</th></tr>{trs}</table>
<p class="note">Next, Topic 8: the films become a graph, in RDF. Its contract is an ontology, which describes the data but does not reject what breaks it.</p>'''
    return slide("close-next", eyebrow=CLOSE, title="After the lecture, and next week", body=body, notes="""
The practice is for after the lecture, about thirty minutes. Each path is written from the question alone, as in the exam; the Expected line tells students whether their path is right, and the collapsed Answer has one that works. P.6 is a written answer about the two flows, with a model answer to compare.

Topic 8 starts from the Dune entry of films.xml and turns it into RDF triples. Its contract is an ontology. An invoice that broke today’s XSD was rejected; a fact that breaks the ontology is accepted, because the ontology describes the data but does not check it.""")
