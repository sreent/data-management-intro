"""JSON and MongoDB code-along, Part 3 — Search an array: any line, or one line that meets every condition?"""
from kit import (CELLS, SECTIONS, slide_fn, md, code, check, block, step, expect, answer, blank_code,
                 fill_answer, panel_code, panel_answer, panel_docs, panel_out, recap, turn, run, ASK, FILL,
                 CHECKPOINT, slide, esc)
from foundation_part2 import UNCHANGED

P3 = "Part 3 · Search an array"

SQL = {
    "3.2": "SELECT DISTINCT o.order_id, o.status\nFROM orders o\n"
           "JOIN order_lines ol ON ol.order_id = o.order_id\n"
           "JOIN products p ON p.product_id = ol.product_id\nWHERE p.name = 'Cable USB-C';",
    "3.4": "SELECT o.order_id\nFROM orders o\nJOIN order_lines ol ON ol.order_id = o.order_id\n"
           "JOIN products p ON p.product_id = ol.product_id\nWHERE p.name = 'Cable USB-C' AND ol.quantity >= 3;",
}

BOTH = '''
%%mongodb
db.orders.find({"lines.name": "Cable USB-C", "lines.quantity": {"$gte": 3}},
               {"lines.name": 1, "lines.quantity": 1})
'''

ELEM = '''
%%mongodb
db.orders.find({"lines": {"$elemMatch": {"name": "Cable USB-C", "quantity": {"$gte": 3}}}},
               {"lines.name": 1, "lines.quantity": 1})
'''
assert ELEM.count('"$elemMatch"') == 1
ELEM_BLANKS = ELEM.replace('"$elemMatch"', '"___"')

ONLY = '''
%%mongodb
db.orders.find({"lines": {"$elemMatch": {"name": "Cable USB-C", "quantity": {"$gte": 3}}}},
               {"lines.$": 1})
'''

CELLS.extend([
    md(r'''
---

## Part 3 — Search an array: any line, or one line that meets every condition? (~20 min)

Each order's lines are an array of objects. Dot notation reaches into an array too: `"lines.name"` is the `name` of each line. A condition on it asks whether **any** line meets it. With two conditions, that rule has a catch.
'''),
    block("3.1", "3.3", "Any line"),
    step("3.1", "Reload the shop (Part 3 checkpoint)",
         body="`checkpoint(3)` loads the shop's documents again. Part 2 changed nothing, so run it only if you "
              "skipped a cell or your Colab restarted; if Colab restarted, run the Setup cells first."),
    code("checkpoint(3)", label="3.1"),
    expect("`Checkpoint: start of Part 3`, then `customers: 5 documents`, `orders: 7 documents` and "
           "`products: 6 documents`."),

    step("3.2", "Orders with a Cable line",
         body="Which orders have a Cable USB-C line? In MySQL, the lines were rows of `order_lines`, and the "
              "product's name was in `products`.\n\nIn SQL:\n\n```sql\n" + SQL["3.2"] + "\n```",
         ask="Order 103 has three lines, and only one of them is a Cable. Will order 103 be found?"),
    code('%%mongodb\ndb.orders.find({"lines.name": "Cable USB-C"}, {"status": 1})', label="3.2"),
    answer("**Yes: orders 103, 106 and 107.** One line that meets the condition is enough. Each order comes "
           "back once, however many of its lines match; the SQL needed `DISTINCT` for that."),

    step("3.3", "A Cable line of 3 or more",
         body="The warehouse packs every Cable line of 3 or more in a box, and wants the orders that have one. "
              "The query has two conditions on the lines, both in dot notation.",
         ask="Which orders will the query find?"),
    code(BOTH, label="3.3"),
    answer("**Orders 106 and 107, but only 107 has a Cable line of 3 or more.** Each condition asks whether "
           "*any* line meets it, and in order 106 two different lines do: the Cable line has the name, and the "
           "Widget A line, 3 of them, has the quantity. The warehouse would box order 106's 2 cables for "
           "nothing."),

    block("3.4", "3.5", "One line that meets every condition"),
    step("3.4", "The same line meets both conditions",
         body="`$elemMatch` asks for one element of the array that meets every condition inside it. In SQL, each "
              "row of `order_lines` is one line, so the two conditions in `WHERE` apply to the same line:\n\n"
              "```sql\n" + SQL["3.4"] + "\n```",
         task="the operator that makes both conditions apply to the same line."),
    blank_code(ELEM_BLANKS, label="3.4", answers=["$elemMatch"], done=ELEM),
    fill_answer("3.4", ELEM_BLANKS, "mongo",
                "Inside `$elemMatch`, the conditions are written without `lines.`: both apply to the same element "
                "of `lines`."),
    expect("Order 107 only: its Cable line has a quantity of 3."),

    step("3.5", "Only the line that matched",
         body="In a projection, `\"lines.$\": 1` keeps only the first element of `lines` that the query matched, "
              "in place of the whole array. Part 4 uses the same `$` to change that element."),
    code(ONLY, label="3.5"),
    expect("Order 107, with one line in `lines`: Cable USB-C, quantity 3, all four fields."),
    md(r'''
### What Part 3 showed

| To find the orders where | Write |
|---|---|
| any line meets a condition | `{"lines.name": "Cable USB-C"}` |
| one line meets every condition | `{"lines": {"$elemMatch": {"name": "Cable USB-C", "quantity": {"$gte": 3}}}}` |
| and show only that line | the projection `{"lines.$": 1}` |

Two conditions in dot notation can be met by two different lines of the same order. `$elemMatch` keeps them on the same line, as a SQL `WHERE` does on one row of `order_lines`.

---

## Break (10 min)

After the break, Part 4 changes the shop's documents. If Colab disconnects, run the Setup cells again, then Part 4's checkpoint cell.
'''),
    check(UNCHANGED.replace("Part 2", "Part 3"), label="check-3"),
])

SECTIONS["s3"] = {"description": "Part 3: search the array of lines inside each order", "start": "p3-title"}


def sql_panel(label):
    return panel_code(SQL[label], lang="sql")


@slide_fn
def p3_title(C, O):
    body = '''
<p class="eyebrow">Part 3 · 20 min</p>
<h1>Search an array: any line, or one line that meets every condition?</h1>
<p class="lede">The lines of an order are an array of objects. A condition on them has a catch.</p>
''' + recap("Part 2 showed", "A filter is a document of conditions; a projection picks the fields; sort, limit "
                             "and countDocuments do what ORDER BY, LIMIT and COUNT did. Dot notation reaches a "
                             "field inside an object, where SQL needed a join.")
    return slide("p3-title", body=body, cls="opener", notes="""
In MySQL, each line was a row of order_lines, and a WHERE clause looked at one row at a time. Here, the lines are an array inside the order, and a condition looks at the whole array.""")


@slide_fn
def p3_any(C, O):
    body = f'''
<div class="cols">
<div class="stack">
{panel_code(C["3.2"], lang="mongo")}
{sql_panel("3.2")}
</div>
<div class="grow stack">
{panel_docs(O["3.2"], width=60, cls="fragment")}
<p class="note fragment">One line that matches is enough: order 103 is found by its third line.</p>
</div>
</div>'''
    return slide("p3-any", eyebrow=P3, tags=[CHECKPOINT, turn("3.1", "3.3"), run("3.2"), ASK],
                 title="Order 103 has one Cable among three lines. Found?", body=body, notes="""
Your turn: 3.1 to 3.3, about six minutes. 3.1 is the Part 3 checkpoint, only for anyone who skipped a cell or restarted. Answer 3.2’s question, then run it; stop at 3.3’s question.

"lines.name" is the name of each line. A condition on a field in an array asks: does any element have it? Order 103 comes back once, though only its third line matches; in SQL, the join made one row per matching line, so it needed DISTINCT.""")


@slide_fn
def p3_trap(C, O):
    body = f'''
{panel_code(C["3.3"], lang="mongo")}
{panel_docs(O["3.3"], width=110, cls="fragment")}
<p class="note bad fragment">Order 106: its Cable line has the name, and its Widget A line the quantity. Each condition asks whether any line meets it, so two different lines can.</p>'''
    return slide("p3-trap", eyebrow=P3, tags=[run("3.3"), ASK],
                 title="A Cable line of 3 or more: which orders?", body=body, notes="""
Ask the title’s question before anyone runs 3.3. Most say 107 only. Then reveal: 106 comes back too. Its Cable line has 2 cables, but its Widget A line has 3 widgets, and each condition is checked against any line, separately. The warehouse would box two cables for nothing.""")


@slide_fn
def p3_elem(C, O):
    body = f'''
{panel_code(C["3.4"], lang="mongo")}
{panel_answer([("$elemMatch", "both conditions on the same line")])}
{panel_docs(O["3.4"], width=110, cls="fragment")}
<p class="note">In SQL, WHERE looks at one row of order_lines at a time, so both conditions are on one line.</p>'''
    return slide("p3-elem", eyebrow=P3, tags=[FILL, turn("3.4", "3.5"), run("3.4")],
                 title="$elemMatch: one line meets every condition", body=body, notes="""
Your turn: 3.4 and 3.5, about four minutes. Fill in 3.4’s blank, then run 3.5.

Inside $elemMatch, the conditions name the fields of one element: name and quantity, without lines. In SQL, WHERE did the same on one row of order_lines, as the note at the bottom says.""")


@slide_fn
def p3_only(C, O):
    body = f'''
{panel_code(C["3.5"], lang="mongo")}
{panel_docs(O["3.5"], width=110)}
<p class="note">$ in a projection: the element that the query matched. In Part 4, $ in an update changes that element.</p>'''
    return slide("p3-only", eyebrow=P3, tags=[run("3.5")], title="Only the line that matched: \"lines.$\"",
                 body=body, notes="""
The positional $ stands for the first element that the query matched. In a projection, it keeps that element only. After the break, the same $ in an update changes that element, and leaves the others alone.""")


@slide_fn
def p3_break(C, O):
    rows = [
        ("any line meets a condition", '{"lines.name": "Cable USB-C"}'),
        ("one line meets every condition", '{"lines": {"$elemMatch": {...}}}'),
        ("show only the line that matched", '{"lines.$": 1}, as the projection'),
    ]
    trs = "".join(f'<tr><td>{esc(a)}</td><td><p class="mono">{esc(b)}</p></td></tr>' for a, b in rows)
    body = f'''
<table class="t"><tr class="thead"><th style="width:42%">To find the orders where</th><th style="width:58%">Write</th></tr>{trs}</table>
<p class="note">After the break: correct one line of an order. If Colab disconnects, run the Setup cells again, then Part 4’s checkpoint cell.</p>'''
    return slide("p3-break", eyebrow="Break · 10 min", title="What Part 3 showed: searching an array",
                 body=body, notes="""
Leave this up over the break. Part 4 starts with a checkpoint cell, so anyone whose Colab reset can catch up in one step.""")
