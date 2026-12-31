"""XML for Contracts code-along, Part 3 — Extract: read the invoice with XPath."""
from kit import (CELLS, SECTIONS, slide_fn, md, code, block, step, expect, answer, blank_code,
                 fill_answer, filled, panel_code, panel_answer, panel_out, recap, turn, run, ASK, FILL,
                 slide, esc)
from xml_data import TEXT, lines_of, find_line, xmllint

P3 = "Part 3 · Extract"


def xp(file, expr):
    """An %%xpath cell: the magic on its file, then the expression."""
    return f"%%xpath {file}\n{expr}"


# The cells with blanks, and what fills them
DUE_DONE = xp("invoice.xml", "/Invoice/MonetaryTotal/PayableAmount/text()")
DUE_BLANKS = xp("invoice.xml", "/Invoice/___/___/text()")
DUE_ANSWERS = ["MonetaryTotal", "PayableAmount"]

OVER_DONE = xp("invoice.xml", "//InvoiceLine[LineAmount > 100]/ItemName/text()")
OVER_BLANKS = xp("invoice.xml", "//InvoiceLine[___ > 100]/ItemName/text()")
OVER_ANSWERS = ["LineAmount"]

RULE_DONE = xp("second-try.xml", "sum(//InvoiceLine/LineAmount) = /Invoice/MonetaryTotal/LineExtensionAmount")
RULE_BLANKS = xp("second-try.xml", "sum(//InvoiceLine/LineAmount) = ___")
RULE_ANSWERS = ["/Invoice/MonetaryTotal/LineExtensionAmount"]

LINE_DONE = xp("second-try.xml", "//InvoiceLine[LineAmount != Quantity * UnitPrice]/ItemName/text()")
LINE_BLANKS = xp("second-try.xml", "//InvoiceLine[LineAmount != ___]/ItemName/text()")
LINE_ANSWERS = ["Quantity * UnitPrice"]

YEAR_DONE = xp("films.xml", "//film[@year=2023]/@title")
YEAR_BLANKS = xp("films.xml", "//film[___=2023]/@title")
YEAR_ANSWERS = ["@year"]

FILM = [l[2:] for l in lines_of("films.xml", find_line("films.xml", "<film "), find_line("films.xml", "</film>"))]
assert FILM[0].startswith('<film id="tt1160419" title="Dune"') and FILM[-1] == "</film>", FILM

CELLS.extend([
    md(r'''
---

## Part 3 — Extract: read the invoice with XPath (~35 min)

Marina Bay Trading's finance team receives Kopi Tech's invoice as XML. Their system needs a few values from it: who sent it, how much to pay, and by when. **XPath** picks values out of an XML tree. The network uses XPath too: its business rules are XPath tests.

| XPath | Means | Example |
|---|---|---|
| `/` at the start | start at the root | `/Invoice` |
| `/` between steps | a child | `/Invoice/Supplier/Name` |
| `//` | at any depth below | `//Name`: every `Name` element |
| `@` | an attribute | `//LineAmount/@currencyID` |
| `text()` | the text inside an element | `/Invoice/IssueDate/text()` |
| `[ ]` | a filter, called a **predicate**: keep only the nodes that match | `//InvoiceLine[Quantity > 2]` |
| `..` | the parent | `//LineAmount[. > 1000]/..`: the line that holds it |
| `*` | any element | `//*[@currencyID]` |
| `count()`, `sum()` | how many; the total | `count(//InvoiceLine)` |

XPath works on **nodes**: a node is any part of the tree, an element, an attribute or a piece of text. A path that finds nothing prints `(no results)`. That is not an error: the path matched no node.
'''),
    block("3.1", "3.3", "Paths"),
    step("3.1", "A path from the root",
         body="Each `/` steps down to a child: from `Invoice` to `Supplier` to `Name`. `text()` gives the text inside "
              "the last element; without it, you get the whole element, tags and all."),
    code(xp("invoice.xml", "/Invoice/Supplier/Name/text()"), label="3.1"),
    expect("`Kopi Tech Pte Ltd`: who sent the invoice."),
    step("3.2", "At any depth: `//`",
         body="`//` looks for an element at any depth below.",
         ask="How many names will `//Name/text()` print?"),
    code(xp("invoice.xml", "//Name/text()"), label="3.2"),
    answer("**Two:** `Kopi Tech Pte Ltd` and `Marina Bay Trading Co.` `//Name` finds every element called `Name`, "
           "wherever it is: the supplier's and the customer's. `ItemName` is a different name, so it does not "
           "match. To get only one of them, give the full path, as in 3.1."),
    step("3.3", "How much to pay",
         body="Write the path from the root to the amount that Marina Bay Trading must pay. Part 1's tree (or "
              "`!cat invoice.xml`) shows the steps.",
         task="the two steps between `/Invoice` and `/text()`."),
    blank_code(DUE_BLANKS, label="3.3", answers=DUE_ANSWERS, done=DUE_DONE),
    fill_answer("3.3", DUE_BLANKS, "xpath",
                "`PayableAmount` is a child of `MonetaryTotal`, which is a child of `Invoice`. For the due date, "
                "the path is `/Invoice/PaymentMeans/PaymentDueDate/text()`: try it in a new cell."),
    expect("`2180.00`."),

    block("3.4", "3.6", "Filters, attributes and counts"),
    step("3.4", "Keep only some lines: a predicate",
         body="A predicate in `[ ]` keeps only the nodes for which it is true. Inside it, `Quantity` means the "
              "`Quantity` child of each `InvoiceLine`, and XPath compares it as a number."),
    code(xp("invoice.xml", "//InvoiceLine[Quantity > 2]/ItemName/text()"), label="3.4"),
    expect("`Technical support (hours)` and `SSL certificates`: the lines with a quantity of 5 and 3."),
    step("3.5", "Lines over 100.00",
         body="Change the predicate so that it keeps the lines whose amount is more than 100.",
         task="the child to compare."),
    blank_code(OVER_BLANKS, label="3.5", answers=OVER_ANSWERS, done=OVER_DONE),
    fill_answer("3.5", OVER_BLANKS, "xpath",
                "`LineAmount` is the child that holds each line's amount: 1200.00, 600.00, 150.00 and 50.00, so "
                "three lines are over 100."),
    expect("`Cloud hosting, November`, `Technical support (hours)` and `SSL certificates`."),
    step("3.6", "Elements with a currency",
         body="`*` matches any element, and the predicate `[@currencyID]` keeps the ones that have that "
              "attribute. `count()` gives how many nodes a path finds.",
         ask="How many elements in the invoice have a `currencyID` attribute?"),
    code(xp("invoice.xml", "count(//*[@currencyID])"), label="3.6"),
    answer("**11:** a `UnitPrice` and a `LineAmount` on each of the four lines (8), and the three totals in "
           "`MonetaryTotal`. The schema made `currencyID` required on every amount (Part 2)."),

    block("3.7", "3.9", "The business rules"),
    step("3.7", "Add up the lines of the second try",
         body="`second-try.xml` is the second try, which the network rejected with BR-CO-10: valid, but with the "
              "technical support line still at 650.00. Setup wrote it, so it is there even if you did not finish "
              "2.6. `sum()` adds up the values of the nodes that a path finds."),
    code(xp("second-try.xml", "sum(//InvoiceLine/LineAmount)"), label="3.7"),
    expect("`2050`, while the invoice's total, `LineExtensionAmount`, says 2000.00."),
    step("3.8", "Peppol's rule BR-CO-10, in XPath",
         body="BR-CO-10 says that the line amounts must add up to `LineExtensionAmount`. Peppol writes its "
              "business rules in Schematron: `br-co-10.sch` holds this one, as an XPath test (`!cat br-co-10.sch`). "
              "Write the same test from the root. A comparison gives `true` or `false`.",
         task="the path to `LineExtensionAmount`."),
    blank_code(RULE_BLANKS, label="3.8", answers=RULE_ANSWERS, done=RULE_DONE),
    fill_answer("3.8", RULE_BLANKS, "xpath",
                "`/Invoice/MonetaryTotal/LineExtensionAmount` is the total (`//LineExtensionAmount` also works, as "
                "there is only one). On `second-try.xml` the test is `false`: 2050 is not 2000. On `invoice.xml` it "
                "is `true`. In `br-co-10.sch` the test runs inside `MonetaryTotal`, so there `LineExtensionAmount` "
                "needs no path from the root; from the root, `LineExtensionAmount` alone finds nothing, and the test "
                "is `false` on every file."),
    expect("`false`. Then change `second-try.xml` to `invoice.xml` in the cell's first line and run it again: it "
           "must print `true`, because the accepted invoice adds up. If it still prints `false`, your path does not "
           "reach the total."),
    step("3.9", "Which line is wrong?",
         body="BR-CO-10 says that something does not add up, but not which value is wrong. A second rule can: a "
              "line's amount should be its quantity times its unit price. In XPath, `*` between two numbers "
              "multiplies. Keep the lines whose amount is different.",
         task="what a line's amount should be."),
    blank_code(LINE_BLANKS, label="3.9", answers=LINE_ANSWERS, done=LINE_DONE),
    fill_answer("3.9", LINE_BLANKS, "xpath",
                "`Quantity * UnitPrice` is what each line should cost. Only technical support differs: 5 × 120.00 "
                "is 600.00, but its amount says 650.00, the amount worked out at last month's rate. On "
                "`invoice.xml` the same path finds nothing: every line is right."),
    expect("`Technical support (hours)`."),

    md("### After the lecture: 3.10–3.12 · Exam practice on films.xml\n\n"
       "In class, the slides ask these three questions and show the answers. Run the cells after the lecture."),
    md(r'''
The past papers ask XPath questions about small XML files of films, music, books or plays, and they often set traps. `films.xml` has five films. The first one:

```xml
''' + "\n".join(FILM) + r'''
```

Every value here is an attribute, and each actor is inside a `cast` element.
'''),
    step("3.10", "Actors in a film",
         ask="How many actors will `//film/actor` find?"),
    code(xp("films.xml", "//film/actor"), label="3.10"),
    answer("**None:** `(no results)`. `film/actor` asks for an `actor` that is a *child* of `film`, but each actor "
           "is a child of `cast`, a grandchild of `film`. `//film/cast/actor` or `//film//actor` finds all five. "
           "Try one of them in a new cell."),
    step("3.11", "Films from 2023",
         body="`//film[year=2023]/@title` finds nothing: it looks for a child *element* called `year`, and in "
              "`films.xml` the year is an attribute.",
         task="the attribute to compare with 2023."),
    blank_code(YEAR_BLANKS, label="3.11", answers=YEAR_ANSWERS, done=YEAR_DONE),
    fill_answer("3.11", YEAR_BLANKS, "xpath",
                "`@year` is the attribute. In a predicate, `year` alone means a child element; `@year` means an "
                "attribute. Exam questions test exactly this difference."),
    expect('` title="Oppenheimer"` and ` title="Barbie"`.'),
    step("3.12", "Up the tree with `..`",
         body="`..` goes up to the parent. From an `actor`, one `..` reaches `cast`, and a second reaches `film`."),
    code(xp("films.xml", "//actor[@name='Cillian Murphy']/../../@title"), label="3.12"),
    expect('` title="Inception"` and ` title="Oppenheimer"`: the films with Cillian Murphy.'),
    md(r'''
### What Part 3 showed

- **A path walks down the tree:** `/` to a child, `//` to any depth, `@` to an attribute, `text()` to the text, `..` up to the parent, and `*` for any element.
- **A predicate, a filter in `[ ]`, keeps the nodes that match**; a node is any part of the tree. Inside it, a name means a child element (`[year=2023]`), and `@` means an attribute (`[@year=2023]`).
- **`count()` and `sum()`** work on the nodes that a path finds; a comparison gives `true` or `false`.
- **Business rules are XPath tests.** BR-CO-10 is `sum(...) = ...`; a second rule, quantity × unit price, found the wrong line. Peppol publishes its rules in Schematron, a file of such tests.
- **An empty result is not an error:** the path matched nothing. Look for a missing step, an attribute written as an element, a name in the wrong case, or a namespace (Part 4).
'''),
])

SECTIONS["s3"] = {"description": "Part 3: extract — XPath on the invoice, the business rules, and exam traps",
                  "start": "p3-title"}


@slide_fn
def p3_title(C, O):
    body = '''
<p class="eyebrow">Part 3 · 35 min</p>
<h1>Extract: read the invoice with XPath</h1>
<p class="lede">XPath picks values out of an XML tree. The customer’s system uses it to read the invoice, and the network uses it for its business rules.</p>
''' + recap("Part 2", "An XSD checks names, order, how many and the kind of each value. The second try met the "
                      "schema, but its lines add up to 2050.00, not 2000.00.")
    return slide("p3-title", body=body, cls="opener", notes="""
Welcome back. Part 3 is about reading XML: first from the customer’s side, taking values out of the invoice; then the network’s business rules, which are XPath tests, on the second try; then three traps that the past papers set, as questions on the slides. If someone’s Colab disconnected over the break, they run the two Setup cells again.""")


@slide_fn
def p3_path(C, O):
    element = xmllint("--xpath", "/Invoice/Supplier/Name", "invoice.xml")
    assert element == "<Name>Kopi Tech Pte Ltd</Name>", element
    body = f'''
<div class="cols">
<div class="stack grow">
{panel_code(C["3.1"].split(chr(10)), lang="xpath")}
{panel_out(O["3.1"], cls="fragment")}
{panel_out(element, cls="fragment", label="Without text(): /Invoice/Supplier/Name")}
</div>
<div class="stack" style="width:640px">
<p class="note">The first / starts at the root. Each next / steps down to a child: Invoice, then Supplier, then Name.</p>
<p class="note">text() gives the text inside the element. Without it, you get the element itself, with its tags.</p>
</div>
</div>'''
    return slide("p3-path", eyebrow=P3, tags=[turn("3.1", "3.3"), run("3.1")], title="A path from the root",
                 body=body, notes="""
Your turn: 3.1 to 3.3, about six minutes. 3.1 runs as it is. In 3.2, answer the question first. 3.3 has blanks.

The receiver’s view: Marina Bay Trading’s system takes a few values out of each invoice it receives. A path from the root names each step, so it finds exactly one thing. Then reveal the second result: without text(), the whole Name element comes back, tags and all.""")


@slide_fn
def p3_anywhere(C, O):
    names = [l for l in O["3.2"].split("\n") if l.strip()]
    assert names == ["Kopi Tech Pte Ltd", "Marina Bay Trading Co."], names
    body = f'''
{panel_code(C["3.2"].split(chr(10)), lang="xpath")}
{panel_out(O["3.2"], cls="fragment")}
<p class="note fragment">// looks at any depth, so it finds the supplier’s Name and the customer’s Name. ItemName is a different name, so it does not match.</p>'''
    return slide("p3-anywhere", eyebrow=P3, tags=[run("3.2"), ASK], title="How many names will //Name find?",
                 body=body, notes="""
Ask for a number first. Some say one, the supplier, because 3.1 found one; some say six, counting ItemName. The answer is two. // matches an element name exactly, at any depth.

In the past papers, // against / is a frequent question: a path with / must name every step; a path with // skips the steps in between, and may find more than you meant.""")


@slide_fn
def p3_due(C, O):
    body = f'''
{panel_code(C["3.3"].split(chr(10)), lang="xpath")}
<div class="cols">
{panel_answer([("MonetaryTotal", "the totals, a child of Invoice"),
               ("PayableAmount", "the amount to pay, a child of MonetaryTotal")], cls="grow fragment")}
{panel_out(O["3.3"], cls="fragment")}
</div>'''
    return slide("p3-due", eyebrow=P3, tags=[FILL, run("3.3")], title="Write the path to the amount to pay",
                 body=body, notes="""
Fill in the blanks: about two minutes. Students who remember Part 1’s tree get it quickly; others can print the file. If time allows, ask for the due date too: /Invoice/PaymentMeans/PaymentDueDate/text().""")


@slide_fn
def p3_filter(C, O):
    body = f'''
<div class="cols">
<div class="stack grow">
{panel_code(C["3.4"].split(chr(10)), lang="xpath")}
{panel_out(O["3.4"], cls="fragment")}
</div>
<div class="stack grow">
{panel_code(C["3.5"].split(chr(10)), lang="xpath")}
{panel_answer([("LineAmount", "each line’s amount, compared as a number")], cls="fragment")}
{panel_out(O["3.5"], cls="fragment")}
</div>
</div>
<p class="note">A filter in [ ] is called a predicate. Inside it, a name means a child of the node being tested: here, of each InvoiceLine.</p>
<p class="note">A node is any part of the tree: an element, an attribute or a piece of text.</p>'''
    return slide("p3-filter", eyebrow=P3, tags=[turn("3.4", "3.6"), run("3.4"), run("3.5"), FILL],
                 title="A filter in [ ] keeps only the nodes that match", body=body, notes="""
Your turn: 3.4 to 3.6, about six minutes. 3.4 runs as it is, 3.5 has a blank, and 3.6 has a question.

A predicate is a test in square brackets. XPath runs it once for each node the path has found so far, and keeps the nodes where it is true. Inside the brackets, Quantity means the Quantity child of the InvoiceLine being tested. The comparison is numeric because one side is a number.""")


@slide_fn
def p3_count(C, O):
    assert O["3.6"].strip() == "11", O["3.6"]
    body = f'''
{panel_code(C["3.6"].split(chr(10)), lang="xpath")}
{panel_out(O["3.6"], cls="fragment")}
<p class="note fragment">A UnitPrice and a LineAmount on each of the four lines, and the three totals: 8 + 3 = 11.</p>
<p class="note">* matches any element. [@currencyID] keeps the elements that have that attribute.</p>'''
    return slide("p3-count", eyebrow=P3, tags=[run("3.6"), ASK], title="How many elements have a currencyID?",
                 body=body, notes="""
Ask for a number first, and let them count on Part 1’s tree. Common answers: 4 (the line amounts only) or 7 (forgetting the unit prices). The answer is 11.

Past papers ask exactly this kind of question: how many nodes does this path return? Counting by hand from the tree, then checking with count(), is the habit to build.""")


@slide_fn
def p3_rule(C, O):
    sch = [l for l in TEXT["br-co-10.sch"].split("\n") if "<rule" in l or "<assert" in l]
    sch = [l.strip() for l in sch]
    assert any('test="LineExtensionAmount = sum(' in l for l in sch), sch
    assert O["3.7"].strip() == "2050" and O["3.8"].strip() == "false", (O["3.7"], O["3.8"])
    right = RULE_DONE.split(chr(10))[1]
    on_accepted = xmllint("--xpath", right, "invoice.xml")
    wrong = [xmllint("--xpath", right.replace("/Invoice/MonetaryTotal/LineExtensionAmount", w), f)
             for w in ("LineExtensionAmount", "/Invoice/LineExtensionAmount") for f in ("invoice.xml", "second-try.xml")]
    assert on_accepted == "true" and set(wrong) == {"false"}, (on_accepted, wrong)
    body = f'''
<p class="label">br-co-10.sch · BR-CO-10 as Peppol writes it, here with our short names</p>
{panel_code(sch, lang="xml")}
<div class="cols">
<div class="stack grow">
{panel_code(C["3.7"].split(chr(10)), lang="xpath")}
{panel_out(O["3.7"], cls="fragment")}
</div>
<div class="stack grow">
{panel_code(C["3.8"].split(chr(10)), lang="xpath")}
{panel_answer([("/Invoice/MonetaryTotal/LineExtensionAmount", "the total")], cls="fragment")}
{panel_out(O["3.8"], cls="fragment", label="Output on second-try.xml · on invoice.xml: true")}
</div>
</div>'''
    return slide("p3-rule", eyebrow=P3, tags=[turn("3.7", "3.9"), run("3.7"), run("3.8"), FILL],
                 title="Peppol’s rule BR-CO-10 is an XPath test", body=body, notes="""
Your turn: 3.7 to 3.9, about eight minutes. 3.7 runs as it is; 3.8 and 3.9 have blanks.

This is how the network rejected the second try. After the XSD, it runs Peppol’s business rules, written in Schematron. Each rule has a context, here MonetaryTotal, and a test, which is an XPath expression that must be true. The rule on the slide uses our short names; Part 4 runs it on the real format. Students write the same test from the root: on the second try it is false, 2050 against 2000; on invoice.xml it is true. Make them run both files. Copying LineExtensionAmount from the Schematron line also prints false on the second try, but it never prints true on invoice.xml: from the root, that path finds nothing. Peppol publishes a few hundred rules like this one.""")


@slide_fn
def p3_line(C, O):
    assert O["3.9"].strip() == "Technical support (hours)", O["3.9"]
    body = f'''
{panel_code(C["3.9"].split(chr(10)), lang="xpath")}
<div class="cols">
{panel_answer([("Quantity * UnitPrice", "what the line should cost")], cls="grow fragment")}
{panel_out(O["3.9"], cls="fragment")}
</div>
<p class="note fragment">5 × 120.00 = 600.00, but the line says 650.00. Here * is between two numbers, so it multiplies; in 3.6, * stood for any element.</p>
<p class="note fragment">With 600.00 on that line, the third try is invoice.xml: valid and correct. The network accepted it.</p>'''
    return slide("p3-line", eyebrow=P3, tags=[FILL, run("3.9")], title="Which line is wrong?", body=body, notes="""
BR-CO-10 says that the lines and the total disagree, but not which value is wrong: it could be a line or the total. A second rule decides: each line’s amount should be its quantity times its unit price. Only technical support fails. Its amount, 650.00, was worked out at last month’s rate of 130.00 an hour.

The point for practice: a schema checks the form of each value; rules like these check how values fit together. Kopi Tech should run both before it sends an invoice. Close the story here: Kopi Tech fixed the amount to 600.00, and that third try, invoice.xml, is the file the network accepted, the one students opened in 1.2.""")


@slide_fn
def p3_films(C, O):
    assert O["3.10"].strip() == "(no results)", O["3.10"]
    body = f'''
<p class="label">films.xml · the first of five films</p>
{panel_code(FILM, lang="xml")}
<div class="cols">
<div class="stack grow">
{panel_code(C["3.10"].split(chr(10)), lang="xpath")}
{panel_out(O["3.10"], cls="fragment")}
</div>
<p class="note fragment" style="width:760px">An actor is a child of cast, not of film. //film/cast/actor or //film//actor finds all five.</p>
</div>'''
    return slide("p3-films", eyebrow=P3,
                 title="Exam practice: how many actors will //film/actor find?", body=body, notes="""
Exam practice, with no cells in class: about four minutes for this slide and the next. The past papers use small files of films, music or books, and the same traps. Ask, take answers, then reveal. Students run 3.10 to 3.12 after the lecture.

Ask for a number first. Most say five. The answer is none: a / step goes to a child only, and an actor is a grandchild of film. In Topic 8, the same films become a graph, and the actor becomes a node of its own.""")


@slide_fn
def p3_traps(C, O):
    titles = [l.strip() for l in O["3.11"].split("\n") if l.strip()]
    assert titles == ['title="Oppenheimer"', 'title="Barbie"'], titles
    body = f'''
<div class="cols">
<div class="stack grow">
{panel_code(C["3.11"].split(chr(10)), lang="xpath")}
{panel_answer([("@year", "year is an attribute")], cls="fragment")}
{panel_out(O["3.11"], cls="fragment")}
</div>
<div class="stack grow">
{panel_code(C["3.12"].split(chr(10)), lang="xpath")}
{panel_out(O["3.12"], cls="fragment")}
<p class="note fragment">From actor, .. goes up to cast, and a second .. goes up to film.</p>
</div>
</div>'''
    return slide("p3-traps", eyebrow=P3,
                 title="An attribute in a predicate, and going up with ..", body=body, notes="""
Two more traps. [year=2023] tests a child element called year; there is none, so the path finds nothing. [@year=2023] tests the attribute. Ask students to say aloud which one they would use for the invoice’s currency: @currencyID.

The second path goes down to the actor, then up twice to the film. A past paper asked why a path with .. returned nothing: the answer was one .. too few or too many.""")


@slide_fn
def p3_empty(C, O):
    rows = [
        ("A step is missing", "//film/actor", "//film/cast/actor"),
        ("An attribute is written as an element", "//film[year=2023]", "//film[@year=2023]"),
        ("A name is in the wrong case", "//name", "//Name"),
        ("The file uses a namespace", "//castItem in a TEI cast list", "Part 4"),
    ]
    trs = "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td><td>{esc(c)}</td></tr>" for a, b, c in rows)
    body = ('<table class="t"><tr class="thead"><th style="width:38%">Cause</th><th style="width:34%">Example</th>'
            '<th style="width:28%">Fix</th></tr>' + trs + "</table>"
            '<p class="note">An empty result is not an error. Read the path against the tree, step by step.</p>')
    return slide("p3-empty", eyebrow=P3, title="When a path finds nothing", body=body, notes="""
A summary for the exam and for real work: when a path returns nothing, the file is usually fine and the path is wrong. Check each step against the tree. The last row leads into Part 4: real formats such as Peppol’s invoices and TEI’s texts put their names in a namespace, and a path without the right prefixes finds nothing at all.""")
