"""XML for Contracts code-along — the close: today's question answered, XML or JSON, the same checks in
JSON Schema, practice for after the lecture, and Topic 8."""
from kit import (CELLS, SECTIONS, slide_fn, md, step, code, expect, answer, blank_code, fill_answer, slide,
                 recap, esc)
import json

from lxml import etree

from xml_data import TEXT

CLOSE = "Close · Checks, and XML or JSON"


def xp(file, expr, ns=""):
    """An %%xpath cell: the magic, its options and file, then the expression."""
    return f"%%xpath {ns + ' ' if ns else ''}{file}\n{expr}"


# The three checks, in order: the notebook's table and slide close-question
CHECKS = [
    ("Well-formed", "the XML standard", "any XML parser, such as `%xpath invoice.xml`",
     "Part 1's three mistakes gave seven messages (1.4): fix the first, then check again"),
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
    ("Where it is checked", "In the API, the database, and tests that the reading teams write (Topic 6)",
     "By Kopi Tech before sending, and by the network on arrival"),
]

# What an XSD checks, and the JSON Schema keywords for the same check (textbook, section 7.7)
SAME_CHECKS = [
    ("Names", "Only the elements it declares", "`properties`; other names are errors only with `additionalProperties: false`"),
    ("Order", "`xs:sequence`", "None: an object's fields have no order"),
    ("How many", "`minOccurs`, `maxOccurs`", "`required`; `minItems` and `maxItems` for an array"),
    ("Kind of value", "Types such as `xs:date`; patterns", "`type`; `pattern`"),
    ("Code lists", "`xs:enumeration`", "`enum`"),
    ("Sums across values", "None: Peppol's business rules (Part 3)", "None: rules in code"),
]


def plain(text):
    """Slide text: no code marks, and curly apostrophes as on the other slides."""
    return text.replace("`", "").replace("'", "’")

# Practice, after the lecture. A "fill" item: label, title, question, file, --ns options, a path that works,
# why. An "ask" item: label, title, question, the question to answer before running, the cell, the answer.
PRACTICE = [
    ("fill", "P.1", "Christopher Nolan's films", "The titles of the films that Christopher Nolan directed.",
     "films.xml", "", "//film[director/@name='Christopher Nolan']/@title",
     "The predicate tests an attribute of a child: `director/@name` is the `name` of the film's `director`. Without "
     "`/@title` at the end, you get the whole `film` elements."),
    ("fill", "P.2", "The cast of Oppenheimer", "The names of the actors in *Oppenheimer*.",
     "films.xml", "", "//film[@title='Oppenheimer']/cast/actor/@name",
     "The predicate picks the film by its `title` attribute; then the path steps down through `cast` to each "
     "`actor`, as 3.10 showed it must."),
    ("fill", "P.3", "Films before 2015", "How many films came out before 2015?",
     "films.xml", "", "count(//film[@year < 2015])",
     "`@year < 2015` compares the attribute as a number, and `count()` gives how many films the path finds: "
     "*Interstellar* (2014) and *Inception* (2010)."),
    ("fill", "P.4", "Who directed Margot Robbie's film?", "The name of the director of the film in which Margot Robbie acts.",
     "films.xml", "", "//film[cast/actor/@name='Margot Robbie']/director/@name",
     "The predicate looks down from each film, through `cast`, to its actors' names. Going up works too: "
     "`//actor[@name='Margot Robbie']/../../director/@name`, as in 3.12."),
    ("ask", "P.5", "The first actor", "`[1]` is a position: it keeps the first of the nodes that its step finds. "
     "Read the cell before you run it.",
     "How many names will `//actor[1]/@name` print?",
     "%%xpath films.xml\n//actor[1]/@name",
     "**Five:** Timothée Chalamet and Cillian Murphy twice each, and Margot Robbie. `[1]` belongs to the step it "
     "follows, so `//actor[1]` keeps the first `actor` in each `cast`, and every film has one. For the first actor in "
     "the whole file, put the path in brackets first: `(//actor)[1]/@name` gives Timothée Chalamet. The September "
     "2024 paper asked for the first line of each entry in this way."),
    ("fill", "P.6", "The last film", "The title of the last film in the file. `last()` gives the position of the "
     "last node.",
     "films.xml", "", "//film[last()]/@title",
     "`last()` is the position of the last node, so `[last()]` keeps the last `film`: *Barbie*. `//film[1]/@title` "
     "gives the first: *Dune*."),
    ("fill", "P.7", "Two conditions", "The titles of the films from 2023 that Christopher Nolan directed. `and` "
     "joins two tests in one predicate; `or` is its partner.",
     "films.xml", "", "//film[@year=2023 and director/@name='Christopher Nolan']/@title",
     "`and` joins two tests in one predicate, and both must be true: only *Oppenheimer* is from 2023 and directed by "
     "Christopher Nolan. With `or`, either test is enough, and the same path gives four films."),
    ("fill", "P.8", "Roles whose description names Polonius",
     "The names of the roles whose `roleDesc` names Polonius. `--ns tei={TEI}` binds the prefix; write it on every "
     "element name.",
     "castlist.xml", "--ns tei={TEI}", "//tei:castItem[tei:roleDesc/tei:name='Polonius']/tei:role/text()",
     "Every element name needs the prefix, inside the predicate too: `tei:roleDesc/tei:name`. If one element name "
     "has no prefix, the path finds nothing, as in 4.1."),
    ("fill", "P.9", "An attribute in the real invoice",
     "The currency of each line's amount in `invoice-ubl.xml`. `--ns cac={CAC} --ns cbc={CBC}` binds the two "
     "prefixes. In the file, `currencyID` has no prefix.",
     "invoice-ubl.xml", "--ns cac={CAC} --ns cbc={CBC}", "//cac:InvoiceLine/cbc:LineExtensionAmount/@currencyID",
     "Each element name takes its prefix, but `@currencyID` takes none: an attribute with no prefix is in no "
     "namespace, whatever the default namespace is. `@cbc:currencyID` finds nothing."),
    ("ask", "P.10", "Text in mixed content",
     "`text()` gives the text children of an element: the pieces of text directly inside it.",
     "What will `//tei:roleDesc/text()` print for Ophelia's `roleDesc`, `daughter to <name>Polonius</name>`?",
     "%%xpath --ns tei={TEI} castlist.xml\n//tei:roleDesc/text()",
     "**`daughter to `, without Polonius.** `Polonius` is inside a `name` element, so it is a text child of `name`, "
     "not of `roleDesc`. The output has three lines: Hamlet's description, which has no element inside, then "
     "Ophelia's and Laertes's text before their `name`. For all the text of an element, its children's included, "
     "XPath has `string()`: `string(//tei:castItem[2]/tei:roleDesc)` gives `daughter to Polonius`. Past papers ask "
     "what a path returns on files like this one."),
    ("ask", "P.11", "Well-formed?",
     "The cell writes three small files, then checks each one with `%xpath`.",
     "Which of the three files are well-formed? For each one that is not, which rule does it break?",
     "Path(\"one.xml\").write_text(\"<film><title>Dune</film></title>\")\n"
     "Path(\"two.xml\").write_text('<film title=\"Dune\" title=\"Dune, Part One\"/>')\n"
     "Path(\"three.xml\").write_text('<film title=\"Dune\"/>\\n<film title=\"Barbie\"/>')\n"
     "%xpath one.xml\n%xpath two.xml\n%xpath three.xml",
     "**None of them.** `one.xml` closes `film` before `title`: elements must nest, so the last one opened is the "
     "first one closed. `two.xml` gives one element the same attribute twice. `three.xml` has two root elements, and "
     "a file has one root. Past papers ask exactly this: why is this fragment not well-formed?"),
    ("ask", "P.12", "A cast list against a DTD",
     "The cell writes a DTD for a cast list with no namespace, and a cast list to check against it. In the DTD, "
     "`ID` means that no two elements may have the same value, and `#IMPLIED` that the attribute may be left out.",
     "Is `cast.xml` valid against `cast.dtd`? If not, which rule does it break?",
     "Path(\"cast.dtd\").write_text(\"\"\"<!ELEMENT castList (castItem+)>\n"
     "<!ELEMENT castItem (role, roleDesc?)>\n"
     "<!ELEMENT role (#PCDATA)>\n"
     "<!ATTLIST role id ID #IMPLIED>\n"
     "<!ELEMENT roleDesc (#PCDATA | name)*>\n"
     "<!ELEMENT name (#PCDATA)>\n"
     "\"\"\")\n"
     "Path(\"cast.xml\").write_text(\"\"\"<castList>\n"
     "  <castItem>\n"
     "    <role id=\"Ophelia\">Ophelia</role>\n"
     "    <roleDesc>daughter to <name>Polonius</name></roleDesc>\n"
     "  </castItem>\n"
     "  <castItem>\n"
     "    <roleDesc>Lord Chamberlain</roleDesc>\n"
     "    <role id=\"Polonius\">Polonius</role>\n"
     "  </castItem>\n"
     "</castList>\n"
     "\"\"\")\n"
     "%xpath --dtd cast.dtd cast.xml",
     "**No:** the second `castItem` has its `roleDesc` before its `role`, and `(role, roleDesc?)` fixes the order: "
     "`role` first, then at most one `roleDesc`. The first `castItem` is fine: `(#PCDATA | name)*` lets `roleDesc` "
     "mix text and `name` elements. `castItem+` needs at least one `castItem`, and the two `id` values differ, as "
     "`ID` requires."),
    ("ask", "P.13", "A film against an XSD",
     "The cell writes a small XSD for one film, and a film to check against it.",
     "Is `film.xml` valid against `film.xsd`? If not, which rules does it break?",
     "Path(\"film.xsd\").write_text(\"\"\"<xs:schema xmlns:xs=\"http://www.w3.org/2001/XMLSchema\">\n"
     "  <xs:element name=\"film\">\n"
     "    <xs:complexType>\n"
     "      <xs:sequence>\n"
     "        <xs:element name=\"director\" maxOccurs=\"unbounded\">\n"
     "          <xs:complexType>\n"
     "            <xs:attribute name=\"name\" type=\"xs:string\" use=\"required\"/>\n"
     "          </xs:complexType>\n"
     "        </xs:element>\n"
     "      </xs:sequence>\n"
     "      <xs:attribute name=\"title\" type=\"xs:string\" use=\"required\"/>\n"
     "      <xs:attribute name=\"year\" type=\"xs:positiveInteger\" use=\"required\"/>\n"
     "    </xs:complexType>\n"
     "  </xs:element>\n"
     "</xs:schema>\n"
     "\"\"\")\n"
     "Path(\"film.xml\").write_text('<film title=\"Dune\" year=\"MMXXI\">\\n  <director/>\\n</film>\\n')\n"
     "%xpath --xsd film.xsd film.xml",
     "**No, in two places.** `year` must be an `xs:positiveInteger`, and `MMXXI` is not one. And `director` has no "
     "`name`, which `use=\"required\"` demands. A DTD would catch the missing attribute (`#REQUIRED`) but not the "
     "year: to a DTD, an attribute's value is any text (`CDATA`) unless it is a list."),
]
EXPECTED = {
    "P.1": '` title="Interstellar"`, ` title="Inception"` and ` title="Oppenheimer"`.',
    "P.2": '` name="Cillian Murphy"`.',
    "P.3": "`2`.",
    "P.4": '` name="Greta Gerwig"`.',
    "P.6": '` title="Barbie"`.',
    "P.7": '` title="Oppenheimer"`.',
    "P.8": "`Ophelia` and `Laertes`: the two roles whose description names Polonius.",
    "P.9": '` currencyID="SGD"`, four times: one for each line\'s amount.',
}
HEADINGS = {
    "P.5": "### Practice: positions, and two conditions",
    "P.8": "### Practice: namespaces\n\n`castlist.xml` and `invoice-ubl.xml` from Part 4, each with a default namespace. "
           "`!cat castlist.xml` shows the cast list.",
    "P.11": "### Practice: well-formed and valid, on files you have not seen",
}

# P.14's model answer: the first film of films.xml as JSON, keeping its names, as an exam answer should
_dune = etree.fromstring(TEXT["films.xml"].encode()).find("film")
assert _dune.get("title") == "Dune"
DUNE_JSON = json.dumps({"film": {**{k: int(v) if k == "year" else v for k, v in _dune.attrib.items()},
                                 "director": dict(_dune.find("director").attrib),
                                 "cast": {"actor": [dict(a.attrib) for a in _dune.find("cast")]}}},
                       indent=2, ensure_ascii=False)

# The facts that the essay question (P.10) states, counted in films.xml
FILMS = TEXT["films.xml"]
assert (FILMS.count('director id="nm0634240" name="Christopher Nolan"'), FILMS.count('name="Timothée Chalamet"'),
        FILMS.count('name="Cillian Murphy"'), FILMS.count("<film ")) == (3, 2, 2, 5)


def table(header, rows):
    """A markdown table."""
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(row) + " |" for row in rows]
    return "\n".join(lines)


def practice_cells():
    cells = []
    for item in PRACTICE:
        kind, label = item[0], item[1]
        if label in HEADINGS:
            cells.append(md(HEADINGS[label]))
        if kind == "fill":
            _, label, title, question, file, ns, path, why = item
            blanks, done = xp(file, "___", ns), xp(file, path, ns)
            cells += [step(label, title, body=question, task="the whole expression."),
                      blank_code(blanks, label=label, answers=[path], done=done),
                      fill_answer(label, blanks, "xpath", why),
                      expect(EXPECTED[label])]
        else:
            _, label, title, question, ask, src, why = item
            cells += [step(label, title, body=question, ask=ask), code(src, label=label), answer(why)]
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

The choice depends on who sets the format. Between a company's own services and apps, the company sets it, and JSON is the usual choice today. Where a regulator, a network or a standards body publishes the format, every sender follows it, and many of those formats are XML: Peppol's invoices, ISO 20022 payments, HL7 CDA health records. Documents that mix text and markup, such as TEI's plays and the files inside a `.docx`, are XML too. The textbook (Chapter 7) calls this line, between what a company controls and what it does not, the *trust boundary*.

### The same checks in JSON Schema

Topic 6's JSON Schema checks most of what an XSD checks, with its own keywords (the textbook, section 7.7):

''' + table(("Check", "XSD", "JSON Schema"), SAME_CHECKS) + r'''

The order of an object's fields is the one check with no JSON form: an array keeps its order, but the fields of a JSON object have none. So the first try's `TaxAmount` error (2.5) could not happen in JSON. Neither language adds up values: a rule such as BR-CO-10 needs XPath tests, or code.

### A tree, tables or a graph?

A tree suits a document that travels whole, such as one invoice or one play. It suits shared data less well. In `films.xml`, each film holds its director and its cast, so people are repeated: Christopher Nolan appears three times, and Timothée Chalamet and Cillian Murphy twice each. A corrected name must be changed in every copy, and only the `id` attributes, by convention, say that two copies are the same person. A relational model keeps each person once, in a table, and joins answer questions across films (Topics 3–5). A graph makes films and people nodes, and directing and acting edges (Topic 8). The course's analysis of the past papers finds this comparison in 9 of the 10 sittings; P.16 practises it.

### What today showed

- **Parse:** an XML file is a tree of elements, attributes and text, and it must be well-formed (Part 1).
- **Validate:** a schema is a contract. An XSD says which elements, in what order, how many, and what kind of value; a DTD says less (Part 2), and RelaxNG says the same in other words (Part 4).
- **Extract:** XPath reads values out of the tree, and business rules are XPath tests (Part 3).
- **Namespaces:** real formats put their names in namespaces, and a path needs a bound prefix on every element name; an attribute with no prefix takes none (Part 4).
- **The order of the checks:** well-formed, then valid, then correct, before the invoice is sent.

### Next: Topic 8

Topic 8 turns the films into a graph of facts, in RDF: it starts from the Dune entry of `films.xml`. Its contract is an ontology. An invoice that broke today's XSD was rejected; a fact that breaks the ontology is accepted, because the ontology describes the data but does not check it. For example, if the ontology says that a film's director is a person, a film whose director is described nowhere is still accepted: a program concludes that the director is a person.

---

## Practice, after the lecture (~60 min)

Questions in the style of the past papers, on today's files and on a few small new ones. Do steps 2.5, 2.8–2.9, 3.10–3.12 and 4.5–4.6 first, if you have not. Write each path from the question. The **Expected** line says what a right path prints, and the collapsed **Answer** has one path that works, and why. Another path that prints the same is right too.

### Practice: paths on `films.xml`

`films.xml` has five films; 3.10 shows the first. Each `film` has `id`, `title` and `year` attributes, a `director`, and a `cast` of `actor` elements, whose `name` and `role` are attributes. `!cat films.xml` shows the whole file.
'''),
    *practice_cells(),
    md("### Practice: XML as JSON"),
    step("P.14", "The first film, as JSON",
         body="Write the first film of `films.xml` (3.10 shows it) as JSON, as an exam answer would: keep the XML's "
              "names. The September 2021 paper, Q3(c)(i), asked for an element of a music file in this way, for 5 marks."),
    md("*Your answer:* double-click this cell to write it."),
    answer("One answer:\n\n```json\n" + DUNE_JSON + "\n```\n\n"
           "Each attribute becomes a field with the same name, and `year` becomes a number, without quotes. "
           "`director` becomes an object. `actor` becomes an array, because a cast can hold more than one actor, "
           "even if this one holds one. Two cases this film does not have: an element with an attribute and text, "
           "such as `<LineAmount currencyID=\"SGD\">1200.00</LineAmount>`, becomes an object with a field for the "
           "text, `{\"currencyID\": \"SGD\", \"value\": 1200.00}`; and mixed content, such as `roleDesc`, becomes an "
           "array of its pieces, `[\"daughter to \", {\"name\": \"Polonius\"}]`, but the markup is easy to lose. Say "
           "which convention you use."),
    md("### Practice: two flows, two contracts"),
    step("P.15", "The portal and InvoiceNow",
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

**(c)** The portal: where Topic 6's Part 5 put the checks, in the API, the database, and the tests that the reading teams write. A missing check lets bad data into Kopi Tech's own systems, where its own team must find it. InvoiceNow: Kopi Tech checks each invoice before sending, with the network's own XSD and rules, and the network checks it again on arrival. Without Kopi Tech's own check, a mistake is found only when the network rejects the invoice: Kopi Tech must fix it and send it again, and Marina Bay Trading gets it late.

Past papers ask for this kind of judgement, for many marks: March 2023, Q2(i), asked for 13 marks how well XML suits word-processing documents, and what a relational model would bring. Say what each choice gains and what it costs.
'''),
    md("### Practice: a tree, compared"),
    step("P.16", "How well does a tree suit the films?",
         body="`films.xml` stores five films as a tree: each film holds its director and its cast. Christopher Nolan "
              "directed three of the films, and Timothée Chalamet and Cillian Murphy each act in two of them. In about "
              "200 words, assess how well a tree suits this data, and say what a relational model, or a graph "
              "(Topic 8), would bring. The course's analysis of the past papers "
              "(`past-exam-papers/study-resources/exam-topics-analysis.md`) finds a comparison of data models in 9 of "
              "the 10 exam papers."),
    md("*Your answer:* double-click this cell to write it."),
    answer(r'''
**What the tree does well.** Each film is one self-contained piece: easy to send, to check against a schema, and to read with XPath. Its parts stay together, in order.

**What it does badly.** People are repeated. Christopher Nolan appears three times, and Timothée Chalamet and Cillian Murphy twice each. A change to one of them, such as a corrected spelling, must be made in every copy, and nothing checks that the copies agree: the `id` attributes link them only by convention. A question across films, such as all the films of one actor, has to search the whole tree.

**A relational model** would keep each person once, in a table of people, with tables for who directed and who acted in which film. Foreign keys check the links, and joins answer questions across films (Topics 3–5). Sending one film, though, means joining its rows back into a document.

**A graph** (Topic 8) would make films and people nodes, and directing and acting edges. People shared across films fit naturally, and questions that follow links, such as the actors who worked with the same director, are short.

**Verdict.** A tree suits sending one film, or a document such as a play. For a database of films whose people are shared, a relational model or a graph suits better.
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
                      "write it on every element name. RelaxNG says what a DTD and an XSD say, in its own words.")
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
<div class="card"><h3>1. Well-formed</h3><p class="body">Any XML parser checks it. Part 1’s three mistakes gave seven messages: fix the first, then check again.</p></div>
<div class="card"><h3>2. Valid</h3><p class="body">Against the network’s XSD, which you read with the contract card (Part 2). The first try broke it in five places.</p></div>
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
<p class="note">The choice depends on who sets the format. Between a company’s own services, JSON is the usual choice. Where a regulator or a network publishes the format, the sender follows it, and many such formats are XML.</p>'''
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
<p class="note">The order of an object’s fields is the one check with no JSON form, so the first try’s TaxAmount error could not happen in JSON.</p>'''
    return slide("close-json", eyebrow=CLOSE, title="The same checks in JSON Schema", body=body, notes="""
For the portal, Kopi Tech would write a JSON Schema, as the teams did in Topic 6. Most of today’s checks have a JSON Schema keyword. Two differences are worth saying aloud. An XSD rejects any element it does not declare; JSON Schema accepts other names unless additionalProperties is false. And a JSON object has no order to check: its fields have no order, so the first try’s TaxAmount error, an order error, could not happen in JSON. Topic 11’s capstone makes the same point.

Neither language adds up values. BR-CO-10 needs XPath tests in XML, or code in either case. The textbook, section 7.7, has this comparison in more detail.""")


@slide_fn
def close_next(C, O):
    def lines(label):
        return [l.strip() for l in O[label].split("\n") if l.strip()]
    assert lines("P.1") == ['title="Interstellar"', 'title="Inception"', 'title="Oppenheimer"'], lines("P.1")
    assert lines("P.2") == ['name="Cillian Murphy"'], lines("P.2")
    assert lines("P.3") == ["2"], lines("P.3")
    assert lines("P.4") == ['name="Greta Gerwig"'], lines("P.4")
    assert lines("P.5") == ['name="Timothée Chalamet"', 'name="Timothée Chalamet"', 'name="Cillian Murphy"',
                            'name="Cillian Murphy"', 'name="Margot Robbie"'], lines("P.5")
    assert lines("P.6") == ['title="Barbie"'], lines("P.6")
    assert lines("P.7") == ['title="Oppenheimer"'], lines("P.7")
    assert lines("P.8") == ["Ophelia", "Laertes"], lines("P.8")
    assert lines("P.9") == ['currencyID="SGD"'] * 4, lines("P.9")
    assert "daughter to" in O["P.10"] and "Polonius" not in O["P.10"], O["P.10"]
    assert O["P.11"].count("Not well-formed") == 3, O["P.11"]
    assert "Validation failed" in O["P.12"] and "castItem" in O["P.12"], O["P.12"]
    assert "Validation failed" in O["P.13"] and "MMXXI" in O["P.13"] and "'name' is required" in O["P.13"], O["P.13"]
    rows = [
        ("2.5, 2.8–2.9, 3.10–3.12, 4.5–4.6 · steps asked in class", "The checks, the DTD, three films traps, RelaxNG"),
        ("P.1–P.8 · paths, written from the question", "Part 3: positions, two tests in one filter; TEI"),
        ("P.9–P.10 · an attribute in UBL; text in mixed content", "Part 4: what takes a prefix, and what text() gives"),
        ("P.11–P.14 · well-formed? valid? XML as JSON", "Parts 1, 2 and 4, on files you have not seen"),
        ("P.15–P.16 · two written answers", "XML or JSON; a tree compared with tables and a graph"),
    ]
    trs = "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td></tr>" for a, b in rows)
    body = f'''
<p class="lede">After the lecture: about an hour and a half in the notebook, in the style of the past papers. The lecture notes, a PDF that tells the lecture as a story, come out after the class.</p>
<table class="t"><tr class="thead"><th style="width:56%">In the notebook, after the lecture</th>
<th style="width:44%">What it practises</th></tr>{trs}</table>
<p class="note">Next, Topic 8: the films become a graph, in RDF, where each person is one node, whatever the number of films. Its contract is an ontology, which describes the data but does not reject what breaks it.</p>'''
    return slide("close-next", eyebrow=CLOSE, title="After the lecture, and next week", body=body, notes="""
The work after the lecture is about an hour and a half. First the steps that the lecture asked about without running them: 2.5, the DTD pair 2.8 and 2.9, the films traps 3.10 to 3.12, and the RelaxNG pair 4.5 and 4.6. Then the practice: each path is written from the question alone, as in the exam; the Expected line tells students whether their path is right, and the collapsed Answer has one that works. P.10 to P.13 are questions to answer before running: text() on mixed content, three files to judge as well-formed or not, and a DTD and an XSD to judge documents against. P.14 writes a film as JSON, keeping its names, as the September 2021 paper asked. P.15 and P.16 are written answers with model answers: the two flows from today, and a tree compared with tables and a graph, which the past papers ask for in 9 of their 10 sittings.

Release the lecture notes after the class, not before: they give the answer to every question that the lecture asks, a few lines after it.

Topic 8 starts from the Dune entry of films.xml and turns it into RDF triples. Its contract is an ontology. An invoice that broke today’s XSD was rejected; a fact that breaks the ontology is accepted, because the ontology describes the data but does not check it.""")
