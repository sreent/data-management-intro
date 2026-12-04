"""JSON and MongoDB code-along, Part 5 — Add it up: the aggregation pipeline."""
from kit import (CELLS, SECTIONS, slide_fn, md, code, check, block, step, expect, answer, blank_code,
                 fill_answer, panel_code, panel_answer, panel_docs, recap, turn, run, ASK, FILL,
                 CHECKPOINT, slide, esc)
from foundation_part2 import UNCHANGED

P5 = "Part 5 · Add it up"

SQL = {
    "5.2": "SELECT o.order_id, p.name AS product, ol.quantity\nFROM orders o\n"
           "JOIN order_lines ol ON ol.order_id = o.order_id\n"
           "JOIN products p ON p.product_id = ol.product_id\nWHERE o.customer_id = 3;",
    "5.3": "SELECT p.name, SUM(ol.quantity) AS total_quantity_sold,\n"
           "       SUM(ol.quantity * ol.unit_price) AS total_revenue\n"
           "FROM products p JOIN order_lines ol ON p.product_id = ol.product_id\n"
           "GROUP BY p.product_id, p.name ORDER BY total_revenue DESC;",
    "5.4": "SELECT c.name, COUNT(o.order_id) AS orders\n"
           "FROM customers c LEFT JOIN orders o ON o.customer_id = c.customer_id\n"
           "GROUP BY c.customer_id, c.name;",
}


def sql_md(label, lead="In SQL:"):
    return f"{lead}\n\n```sql\n{SQL[label]}\n```"


UNWIND = '''
%%mongodb
db.orders.aggregate([
  {"$match": {"customer_id": 3}},
  {"$unwind": "$lines"},
  {"$project": {"product": "$lines.name",
                "quantity": "$lines.quantity"}}
])
'''

GROUP = '''
%%mongodb
db.orders.aggregate([
  {"$unwind": "$lines"},
  {"$group": {"_id": "$lines.name",
              "total_quantity_sold": {"$sum": "$lines.quantity"},
              "total_revenue": {"$sum": {"$multiply": ["$lines.quantity", "$lines.unit_price"]}}}},
  {"$sort": {"total_revenue": -1}}
])
'''
assert GROUP.count('"$lines.name"') == 1
GROUP_BLANKS = GROUP.replace('"$lines.name"', '"___"').replace('"$sum"', '"___"', 1)

LOOKUP = '''
%%mongodb
db.customers.aggregate([
  {"$lookup": {"from": "orders", "localField": "_id",
               "foreignField": "customer_id", "as": "orders"}},
  {"$project": {"_id": 0, "name": 1, "orders": {"$size": "$orders"}}}
])
'''

CELLS.extend([
    md(r'''
---

## Part 5 — Add it up: the aggregation pipeline (~15 min)

In MySQL, `GROUP BY` added rows up (Topic 4), and Topic 5's view `revenue_by_product` added up the order lines of each product. In MongoDB, `aggregate` runs a **pipeline**: a list of stages, each of which takes the documents that the stage before it passed on, and passes on its own.
'''),
    block("5.1", "5.2", "One document per line"),
    step("5.1", "Reload the shop (Part 5 checkpoint)",
         body="Part 4 changed the shop's documents, and deleted two orders. `checkpoint(5)` loads them as they were, "
              "so the totals here match Topic 5's."),
    code("checkpoint(5)", label="5.1"),
    expect("`Checkpoint: start of Part 5`, then `customers: 5 documents`, `orders: 7 documents` and "
           "`products: 6 documents`."),

    step("5.2", "Carol's lines, one document each",
         body="Three stages. `$match` keeps the documents that meet a filter, as `find` does: Carol's orders, 105 "
              "and 106. `$unwind` passes on one document for each element of an array: a copy of the order with "
              "one line in place of `lines`. `$project` keeps or computes the fields to pass on: `\"$lines.name\"` "
              "with a `$` in front is the value of that field, not the text.\n\n" + sql_md("5.2"),
         ask="Carol has 2 orders. How many documents will come out?"),
    code(UNWIND, label="5.2"),
    answer("**3: one for each of her lines.** Order 105 has one line and order 106 two, so `_id` 106 comes out "
           "twice: after `$unwind`, a document is a line, with its order's `_id`. In SQL, the join to "
           "`order_lines` made one row per line in the same way."),

    block("5.3", "5.4", "Group, and look up"),
    step("5.3", "Units and revenue for each product",
         body="`$group` makes one document for each value of its `_id`, as `GROUP BY` makes one row for each "
              "group, and works out each other field with an accumulator such as `$sum`. `$multiply` multiplies "
              "a line's quantity by its price. `$sort` sorts what comes out, as `ORDER BY` does.\n\n"
              + sql_md("5.3", "The query behind Topic 5's view `revenue_by_product`, sorted:"),
         task="the value to group by, a line's product name; and the accumulator that adds up the quantities."),
    blank_code(GROUP_BLANKS, label="5.3", answers=["$lines.name", "$sum"], done=GROUP),
    fill_answer("5.3", GROUP_BLANKS, "mongo",
                "`\"_id\": \"$lines.name\"` makes one group for each product name: the `GROUP BY`. `$sum` adds up "
                "a value over each group's lines, as `SUM` does. Without `$unwind`, `$lines.quantity` would be a "
                "list of quantities, one for each line of an order."),
    expect("5 documents, from Gadget Y, 2 sold for `159.98`, down to Cable USB-C, 6 sold for `29.94`. Widget A: "
           "6 sold for `59.94`, as in Topic 5's view. Screen 24\" is not there: no order has a line for it, as "
           "the `JOIN` in SQL leaves it out."),

    step("5.4", "Every customer, and how many orders",
         body="`$lookup` joins: for each customer, it finds the orders whose `customer_id` is the customer's "
              "`_id`, and puts them in a new array field, `orders`. `$size` counts an array's elements.\n\n"
              + sql_md("5.4"),
         ask="Eve has no orders. Will she be in the result?"),
    code(LOOKUP, label="5.4"),
    answer("**Yes, with 0.** `$lookup` keeps every customer, as a `LEFT JOIN` does; Eve's `orders` array is "
           "empty, so its size is 0. Alice, Bob and Carol have 2 orders each, and Dave 1. A join here is a stage "
           "of a pipeline, and it reads a second collection for each document."),
    md(r'''
### What Part 5 showed

| Stage | Does what | In SQL |
|---|---|---|
| `$match` | keeps the documents that meet a filter | `WHERE` |
| `$unwind` | one document for each element of an array | the join to `order_lines`: one row per line |
| `$group` | one document for each value of `_id`, with accumulators such as `$sum` | `GROUP BY`, `SUM` |
| `$sort` | sorts | `ORDER BY` |
| `$project` | keeps or computes fields | the `SELECT` list |
| `$lookup` | adds the matching documents of another collection, as an array | `LEFT JOIN` |

Each stage passes its documents to the next, so the order of the stages matters: `$group` before `$unwind` would add up whole orders, not lines.
'''),
    check(UNCHANGED.replace("Part 2", "Part 5"), label="check-5"),
])

SECTIONS["s5"] = {"description": "Part 5: add it up with the aggregation pipeline", "start": "p5-title"}


def sql_panel(label):
    return panel_code(SQL[label], lang="sql")


@slide_fn
def p5_title(C, O):
    body = '''
<p class="eyebrow">Part 5 · 15 min</p>
<h1>Add it up: the aggregation pipeline</h1>
<p class="lede">Topic 4’s GROUP BY and Topic 5’s view revenue_by_product, on documents.</p>
''' + recap("Part 4 showed", "\"lines.$\" changes the element the query found, and $[line] every element a filter "
                             "matches; $push and $pull add and remove elements. Each update keeps the total in "
                             "step itself, and deleting an order deletes what is inside it.")
    return slide("p5-title", body=body, cls="opener", notes="""
Part 5 starts with a checkpoint: Part 4 changed and deleted orders, and the totals here should match Topic 5’s view. A pipeline is a list of stages; each stage takes the documents the one before it passed on.""")


@slide_fn
def p5_unwind(C, O):
    body = f'''
<div class="cols">
<div class="stack">
{panel_code(C["5.2"], lang="mongo")}
{sql_panel("5.2")}
</div>
<div class="grow stack">
{panel_docs(O["5.2"], width=53, cls="fragment")}
<p class="note fragment">One document per line: order 106 comes out twice, as the join to order_lines made one row per line.</p>
</div>
</div>'''
    return slide("p5-unwind", eyebrow=P5, tags=[CHECKPOINT, turn("5.1", "5.2"), run("5.2"), ASK],
                 title="Carol has 2 orders. How many documents come out?", body=body, notes="""
Your turn: 5.1 and 5.2, about four minutes. 5.1 is the Part 5 checkpoint: run it, Part 4 changed the documents. Answer 5.2’s question, then run it.

$match is find’s filter, as a stage. $unwind turns one order with two lines into two documents, each with one line in place of the array. The _id repeats: these are lines now, not orders. "$lines.name", with the dollar sign, is the field’s value.""")


@slide_fn
def p5_group(C, O):
    body = f'''
{panel_code(C["5.3"], lang="mongo")}
<div class="cols">
{panel_answer([("$lines.name", "the value to group by: one document per product"),
               ("$sum", "adds up the quantities of each group’s lines")], cls="grow fragment")}
{sql_panel("5.3")}
</div>'''
    return slide("p5-group", eyebrow=P5, tags=[FILL, turn("5.3", "5.4"), run("5.3")],
                 title="Units and revenue for each product", body=body, notes="""
Your turn: 5.3 and 5.4, about six minutes. Fill in 5.3’s blanks, then answer 5.4’s question before running it.

$group’s _id is the GROUP BY: one document per value. The other fields are accumulators, as SUM is. The SQL beside the answer is the query behind Topic 5’s view; $unwind does what its join to order_lines did.""")


@slide_fn
def p5_revenue(C, O):
    body = f'''
<div class="cols">
{panel_docs(O["5.3"], width=72)}
<div class="grow stack">
<p class="note good">The same five totals as Topic 5’s view revenue_by_product: Widget A, 6 sold for 59.94.</p>
<p class="note">Screen 24″ is not there: no order has a line for it, and $unwind only sees the lines there are, as the JOIN in SQL does.</p>
</div>
</div>'''
    return slide("p5-revenue", eyebrow=P5, tags=[run("5.3")], title="The same totals as Topic 5’s view",
                 body=body, notes="""
Check one by hand: Widget A, 2 in order 101, 1 in order 103, 3 in order 106, at 9.99: 6 sold, 59.94. The totals match MySQL’s. To list Screen 24″ with 0, start from products and look up the lines, as a LEFT JOIN would.""")


@slide_fn
def p5_lookup(C, O):
    body = f'''
<div class="cols">
<div class="stack">
{panel_code(C["5.4"], lang="mongo")}
{sql_panel("5.4")}
</div>
<div class="grow stack">
{panel_docs(O["5.4"], width=40, cls="fragment")}
<p class="note fragment">Eve, with 0: $lookup keeps every customer, as LEFT JOIN does.</p>
</div>
</div>'''
    return slide("p5-lookup", eyebrow=P5, tags=[run("5.4"), ASK], title="Eve has no orders. Is she in the result?",
                 body=body, notes="""
$lookup is the join: for each customer, the orders whose customer_id is the customer’s _id, as an array. $size counts it. Eve’s array is empty, so she is kept, with 0, as a LEFT JOIN keeps her. The join is a stage, and it reads the orders collection for each customer.""")


@slide_fn
def p5_summary(C, O):
    rows = [
        ("$match", "keeps the documents that meet a filter", "WHERE"),
        ("$unwind", "one document for each element of an array", "the join to order_lines"),
        ("$group", "one document per value of _id; $sum", "GROUP BY, SUM"),
        ("$sort", "sorts", "ORDER BY"),
        ("$project", "keeps or computes fields", "the SELECT list"),
        ("$lookup", "adds the matching documents of another collection", "LEFT JOIN"),
    ]
    trs = "".join(f'<tr><td><p class="mono">{esc(a)}</p></td><td>{esc(b)}</td><td>{esc(c)}</td></tr>'
                  for a, b, c in rows)
    body = f'''
<table class="t"><tr class="thead"><th style="width:20%">Stage</th><th style="width:50%">Does what</th><th style="width:30%">In SQL</th></tr>{trs}</table>
<p class="note">Each stage passes its documents to the next, so the order matters: $group before $unwind would add up whole orders, not lines.</p>'''
    return slide("p5-summary", eyebrow=P5, title="What Part 5 showed: the pipeline, beside SQL", body=body, notes="""
A reference to keep: each stage beside the SQL it does the job of. The pipeline reads top to bottom, as the data flows, where SQL’s clauses are written in a fixed order.""")
