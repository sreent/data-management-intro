"""JSON and MongoDB code-along, Part 1 — JSON: one order, written as text."""
from kit import (CELLS, SECTIONS, slide_fn, md, code, block, step, expect, answer, blank_code,
                 fill_answer, filled, panel_code, panel_out, lines, turn, run, ASK, FILL, slide, esc)

P1 = "Part 1 · JSON"

# Order 101, in part: the fields Part 1 needs, as in seed-documents.js
ORDER_101 = '''{
  "_id": 101,
  "status": "completed",
  "lines": [
    {"product_id": 1, "name": "Widget A", "quantity": 2, "unit_price": 9.99},
    {"product_id": 2, "name": "Widget B", "quantity": 1, "unit_price": 14.99}
  ],
  "order_total": 34.97,
  "payment": {"amount": 34.97, "method": "card"}
}'''

READ = """
order_text = '''
""" + ORDER_101 + """
'''
order = json.loads(order_text)
for field, value in order.items():
    print(f"{field:12} {type(value).__name__}")
"""

ORDER_ALIKE = """
line_1 = json.loads('{"name": "Widget A", "quantity": 2}')
line_2 = json.loads('{"quantity": 2, "name": "Widget A"}')
print("Same fields, in another order:  ", line_1 == line_2)

names_1 = json.loads('["Widget A", "Widget B"]')
names_2 = json.loads('["Widget B", "Widget A"]')
print("Same elements, in another order:", names_1 == names_2)
"""

LINES_102 = '[{"product_id": 3, "name": "Gadget X", "quantity": 1, "unit_price": 49.99}]'
WRITE = """
order_102 = json.loads('''
{
  "_id": 102,
  "status": "completed",
  "lines": ___,
  "order_total": 49.99
}
''')
line = order_102["lines"][0]
print(line["name"], "x", line["quantity"], "at", line["unit_price"])
"""
WRITE_DONE = WRITE.replace("___", LINES_102)

XML_101 = '''<order id="101">
  <status>completed</status>
  <lines>
    <line><name>Widget A</name><quantity>2</quantity></line>
    <line><name>Widget B</name><quantity>1</quantity></line>
  </lines>
</order>'''
JSON_101 = '''{
  "_id": 101,
  "status": "completed",
  "lines": [
    {"name": "Widget A", "quantity": 2},
    {"name": "Widget B", "quantity": 1}
  ]
}'''

CELLS.extend([
    md(r'''
---

## Part 1 — JSON: one order, written as text (~15 min)

JSON is text that programs send each other: a web shop's app sends an order to its server as JSON, and MongoDB stores each document as JSON, or nearly. It has two structures, and a few kinds of value:

| In JSON | Looks like | In order 101 |
|---|---|---|
| **Object:** fields, each a name, a colon and a value, between braces | `{"status": "completed", ...}` | the order; each line; the payment |
| **Array:** values in order, between square brackets | `[ ..., ... ]` | `lines` |
| **String:** text in double quotes | `"Widget A"` | `status`, `name`, `method` |
| **Number:** no quotes | `2`, `9.99` | `quantity`, `unit_price`, `order_total` |
| `true`, `false` and `null` | | none in the shop's data |

A value can itself be an object or an array, so they nest: the order is an object, `lines` an array of objects, and `payment` an object inside the order. In MySQL, the same order took a row of `orders`, two rows of `order_lines` and a row of `payments`.
'''),
    block("1.1", "1.3", "One order as JSON"),
    step("1.1", "Read order 101 from JSON text",
         body="Order 101, in part, as JSON text: some fields are left out to keep it short. Python's `json.loads` "
              "turns the text into Python values; the cell then prints each field's name and the Python type of "
              "its value.",
         ask="Which Python type will each of the five values become?"),
    code(READ, label="1.1"),
    answer("**An object becomes a `dict`, an array a `list`, a string a `str`, and a number an `int` or a "
           "`float`:** `_id` is an `int`, `status` a `str`, `lines` a `list` (of two `dict`s), `order_total` a "
           "`float` and `payment` a `dict`. JSON has one kind of number; Python tells whole numbers from "
           "decimals. `true`, `false` and `null` would become `True`, `False` and `None`."),

    step("1.2", "Does order matter?",
         body="Two objects with the same fields in a different order, and two arrays with the same elements in a "
              "different order. The cell compares each pair after `json.loads`.",
         ask="Will each pair compare equal?"),
    code(ORDER_ALIKE, label="1.2"),
    answer("**The objects are equal; the arrays are not:** `True`, then `False`. An object's fields are found by "
           "name, so their order carries no meaning. An array is a list in order: the first line of an order is "
           "its first line. MongoDB keeps both orders as written, so a document comes back as it went in."),

    step("1.3", "Write order 102's line",
         body="Order 102 is Alice's second order: one Gadget X, product 3, at 49.99. The cell has the order, in "
              "part, but for its `lines`. Its value is an array of one object, with the same four fields as each "
              "line of order 101 in 1.1.",
         task="the value of `lines`: an array that holds one line."),
    blank_code(WRITE, label="1.3", answers=[LINES_102], done=WRITE_DONE),
    fill_answer("1.3", WRITE, "py",
                "Square brackets for the array; braces for the line inside it; each field a name in double quotes, "
                "a colon and a value. Text values take double quotes and numbers none. A missing comma, or single "
                "quotes, and `json.loads` stops with a `JSONDecodeError` that gives the line and column. Without "
                "the square brackets, `lines` is an object and `order_102[\"lines\"][0]` fails with a `KeyError`."),
    expect("`Gadget X x 1 at 49.99`"),

    md(r'''
### JSON beside XML

Topic 7 uses XML, for documents that companies exchange, such as e-invoices. Here is order 101, in part, both ways:

```json
''' + JSON_101 + r'''
```

```xml
''' + XML_101 + r'''
```

- **XML marks each value with a start tag and an end tag,** such as `<status>` and `</status>`, or puts it in an attribute, such as `id="101"`. JSON writes the name once, before a colon.
- **XML has no arrays:** a list is the same element repeated, such as `<line>`.
- **In XML every value is text,** unless a schema, an XSD, says it is a number; Topic 7 writes one. JSON writes `2` for a number and `"2"` for text.

### What MongoDB stores: BSON

MongoDB stores each document as BSON, a binary form of JSON with more types:

| In JSON | In BSON | In this shop |
|---|---|---|
| a number | a 32-bit integer, a 64-bit integer, a double or a `Decimal128` | whole numbers are integers; prices and totals are doubles, as written in `seed-data.sql` |
| a string | a string, or a `Date` | dates are text in year-month-day order, which sorts as dates do |
| no such type | an `ObjectId` | each `_id` is the row's id from `seed-data.sql`; a document saved without an `_id` gets an `ObjectId` |

- **The program that saves a document picks each number's type.** PyMongo, which loads the shop's documents in this notebook, saves `101` as an integer and `9.99` as a double. The old `mongo` shell saves every number as a double: loaded with it, `seed-documents.js` gives `101.0`.
- **A document can be at most 16 MB.**
- **Part 4 shows what doubles do to money,** and the type that stores it exactly, as MySQL's `DECIMAL` does.

### What Part 1 showed

- **Objects and arrays nest:** the order is an object, `lines` an array of objects, and `payment` an object inside the order.
- **An object's fields have no order that matters; an array's elements do.**
- **JSON tells numbers from text, and has one kind of number;** BSON, which MongoDB stores, has four.
'''),
])

SECTIONS["s1"] = {"description": "Part 1: JSON, on one order", "start": "p1-title"}


@slide_fn
def p1_title(C, O):
    body = '''
<p class="eyebrow">Part 1 · 15 min</p>
<h1>JSON: one order, written as text</h1>
<p class="lede">Objects, arrays and values, on order 101. Then JSON beside XML, and what MongoDB adds to JSON.</p>'''
    return slide("p1-title", body=body, cls="opener", notes="""
JSON is how apps send data to each other and to their servers, and what MongoDB stores, nearly. Part 1 is Python only: json.loads, no database yet, so anyone whose MongoDB is still installing can follow it.""")


@slide_fn
def p1_parts(C, O):
    body = f'''
<div class="cols">
{panel_code(ORDER_101, lang="json")}
<div class="grow stack">
<p class="note"><b>{{ }}</b> An object: fields, each a name, a colon and a value.</p>
<p class="note"><b>[ ]</b> An array: values in order.</p>
<p class="note">Text in double quotes; numbers without.</p>
<p class="note">Objects and arrays nest: lines holds two objects.</p>
</div>
</div>'''
    return slide("p1-parts", eyebrow=P1, title="Order 101: an object, with an array and an object inside",
                 body=body, notes="""
Walk the order from the outside in. The braces make the order an object; each field is a name in double quotes, a colon, and a value. lines is an array, in square brackets, of two objects, one per line; payment is an object inside the order. In MySQL this was a row of orders, two rows of order_lines and a row of payments.

The kinds of value: text in double quotes, numbers without, and true, false and null, which the shop’s data does not use. That is all of JSON.""")


@slide_fn
def p1_types(C, O):
    body = f'''
<div class="cols">
{panel_code(lines(C["1.1"], 13), lang="py")}
<p class="lede grow">1.1 holds order 101 as JSON text, order_text, then reads it.</p>
</div>
<div class="cols">
{panel_out(O["1.1"], cls="w-wide fragment", label="Output")}
<table class="t grow fragment">
<tr class="thead"><th>JSON</th><th>Python</th></tr>
<tr><td>object</td><td>dict</td></tr>
<tr><td>array</td><td>list</td></tr>
<tr><td>string</td><td>str</td></tr>
<tr><td>number</td><td>int or float</td></tr>
<tr><td>true, false, null</td><td>True, False, None</td></tr>
</table>
</div>'''
    return slide("p1-types", eyebrow=P1, tags=[turn("1.1", "1.3"), run("1.1"), ASK],
                 title="From text to values: which type will each become?", body=body, notes="""
Your turn: 1.1 to 1.3, about six minutes. Run 1.1 after answering its question; 1.2 asks one too; 1.3 has a blank to fill in.

Reveal the output, then the table. JSON has one kind of number; Python, like BSON in a few minutes, tells whole numbers from decimals. json.loads is how an app reads the JSON it receives.""")


@slide_fn
def p1_order(C, O):
    body = f'''
{panel_code(C["1.2"], lang="py")}
{panel_out(O["1.2"], cls="fragment")}
<p class="note fragment">An object’s fields are found by name, so their order means nothing. An array is a list: its first element is its first line.</p>'''
    return slide("p1-order", eyebrow=P1, tags=[run("1.2"), ASK],
                 title="Same fields in another order; same elements in another order", body=body, notes="""
Ask for a show of hands on each line before revealing. Most expect True twice. The order of a list carries meaning: the first line of an order is its first line, and a list of payments in date order is in date order. MongoDB keeps both orders as written.""")


@slide_fn
def p1_write(C, O):
    assert LINES_102 in filled(C, "1.3")
    body = f'''
{panel_code(C["1.3"], lang="py")}
<div class="cols">
<div class="out fragment"><p class="label">Answer</p><div class="ans"><p class="mono filled">{esc(LINES_102)}</p></div></div>
{panel_out(O["1.3"], cls="grow fragment")}
</div>'''
    return slide("p1-write", eyebrow=P1, tags=[FILL, run("1.3")],
                 title="Write order 102’s line", body=body, notes="""
Fill in the blank: about two minutes. An array of one object: square brackets, then braces, then the four fields. Reveal the answer, then the output.

The usual mistakes: single quotes, which JSON does not allow; a missing comma, which json.loads reports with a line and column; and no square brackets, which makes lines an object, so lines[0] fails with a KeyError.""")


@slide_fn
def p1_xml(C, O):
    body = f'''
<div class="cols">
{panel_code(JSON_101, lang="json")}
{panel_code(XML_101, lang="xml", cls="grow")}
</div>
<p class="note fragment">XML marks each value with a start and an end tag, or puts it in an attribute. A list is a repeated element: XML has no arrays.</p>
<p class="note fragment">In XML every value is text, unless a schema, an XSD, says otherwise. JSON writes 2 for a number, "2" for text.</p>'''
    return slide("p1-xml", eyebrow=P1, title="Order 101 in JSON and in XML", body=body, notes="""
Topic 7 comes back to XML, for documents that companies exchange, such as e-invoices, where an XSD, published in advance, says what each must hold. Same order both ways. JSON writes each name once; XML writes it twice, as a start and an end tag. XML has attributes too, such as id. A list in XML is a repeated element; in JSON it is an array.""")


@slide_fn
def p1_bson(C, O):
    rows = [
        ("a number", "a 32-bit or 64-bit integer, a double, or Decimal128",
         "whole numbers are integers; prices and totals are doubles, as written in seed-data.sql"),
        ("a string", "a string, or a Date", "dates are text in year-month-day order, which sorts as dates do"),
        ("no such type", "ObjectId", "each _id is the row’s id from seed-data.sql"),
    ]
    trs = "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td><td>{esc(c)}</td></tr>" for a, b, c in rows)
    body = ('<table class="t">'
            '<tr class="thead"><th style="width:16%">In JSON</th><th style="width:38%">In BSON</th>'
            '<th style="width:46%">In this shop</th></tr>' + trs + "</table>"
            '<p class="note">The program that saves a document picks each number’s type. PyMongo saves 101 as an integer; '
            'the old mongo shell saves every number as a double, 101.0.</p>'
            '<p class="note">A document can be at most 16 MB. Part 4 shows what doubles do to money.</p>')
    return slide("p1-bson", eyebrow=P1, title="What MongoDB stores: BSON, JSON with more types", body=body, notes="""
BSON is a binary form of JSON that MongoDB stores and sends. It adds types JSON lacks: kinds of number, a Date and an ObjectId. A document saved without an _id gets an ObjectId, made up from the time and a counter; in this shop, every _id is the row’s id from the SQL seed, so customer 3 is still Carol.

Dates: text in year-month-day order compares and sorts correctly, as long as every date is written the same way. A BSON Date holds a time too, and supports date arithmetic.""")
