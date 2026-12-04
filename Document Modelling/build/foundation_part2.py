"""JSON and MongoDB code-along, Part 2 — Find: documents, beside SQL."""
from kit import (CELLS, SECTIONS, slide_fn, md, code, check, block, step, expect, answer, blank_code,
                 fill_answer, panel_code, panel_answer, panel_out, panel_docs, recap, turn, run, ASK, FILL,
                 CHECKPOINT, slide, esc)

P2 = "Part 2 · Find"

SQL = {
    "2.2": "SELECT * FROM orders      WHERE order_id = 106;\n"
           "SELECT * FROM order_lines WHERE order_id = 106;\n"
           "SELECT * FROM payments    WHERE order_id = 106;  -- no rows",
    "2.3": "SELECT order_id, customer_id, order_total\nFROM orders WHERE status = 'completed';",
    "2.4": "SELECT order_id, order_total\nFROM orders WHERE order_total > 50;",
    "2.5": "SELECT order_id, order_total FROM orders\nORDER BY order_total DESC LIMIT 3;\n"
           "SELECT COUNT(*) FROM orders WHERE status = 'completed';",
    "2.6": "SELECT o.order_id, o.order_total, p.method\nFROM orders o JOIN payments p ON p.order_id = o.order_id\n"
           "WHERE p.method = 'card';",
    "2.7": "SELECT o.order_id, o.status, o.order_total\nFROM orders o LEFT JOIN payments p ON p.order_id = o.order_id\n"
           "WHERE p.payment_id IS NULL;",
}


def sql_md(label):
    return f"In SQL:\n\n```sql\n{SQL[label]}\n```"


CARD = '''
%%mongodb
db.orders.find({"payment.method": "card"}, {"order_total": 1, "payment.method": 1})
'''
assert CARD.count('"payment.method"') == 2
CARD_BLANKS = CARD.replace('"payment.method"', '"___"')

UNCHANGED = r'''
_seed = {"customers": CUSTOMERS, "products": PRODUCTS, "orders": ORDERS}
assert {name: list(db[name].find()) for name in _seed} == _seed, "Part 2 changed the shop's documents"
print("Check: the shop's documents are as the checkpoint loaded them")
'''

CELLS.extend([
    md(r'''
---

## Part 2 — Find: documents, beside SQL (~20 min)

A MongoDB database holds collections, and a collection holds documents. The shop's database, `orders_payments`, has three collections: `customers`, `products` and `orders`. Every document has an `_id`, unique in its collection, as a primary key is in its table; here it is the row's id from Topics 2 to 5. The documents in a collection need not have the same fields: Eve's has no `postcode`, and order 106's no `payment`.

| In MySQL | In MongoDB |
|---|---|
| a table | a collection |
| a row | a document |
| a column, the same in every row | a field, in the documents that have it |
| the primary key | `_id` |
'''),
    block("2.1", "2.3", "Load the shop, then read orders"),
    step("2.1", "Load the shop (Part 2 checkpoint)",
         body="`checkpoint(2)` loads the shop's documents into MongoDB: 5 customers, 6 products and 7 orders. Run it "
              "now, and again whenever you want to start Part 2 over."),
    code("checkpoint(2)", label="2.1"),
    expect("`Checkpoint: start of Part 2`, then `customers: 5 documents`, `orders: 7 documents` and "
           "`products: 6 documents`."),

    step("2.2", "One whole order",
         body="`findOne` returns the first document that matches a filter, a document of conditions. "
              "`{\"_id\": 106}` asks for order 106, Carol's pending order. In MySQL, the same order took three "
              "tables.\n\n" + sql_md("2.2")),
    code('%%mongodb\ndb.orders.findOne({"_id": 106})', label="2.2"),
    expect("Order 106 as one document: its fields, then `lines`, an array of its 2 lines, then `order_total`, "
           "`39.95`. It has no `payment` field: Carol has not paid."),

    step("2.3", "Completed orders, two fields each",
         body="`find` returns every document that matches. Its second argument, the projection, picks the fields "
              "to show: `1` keeps a field. `_id` comes back too, unless the projection says `\"_id\": 0`.\n\n"
              + sql_md("2.3")),
    code('%%mongodb\ndb.orders.find({"status": "completed"}, {"customer_id": 1, "order_total": 1})', label="2.3"),
    expect("4 documents, orders 101, 102, 105 and 107, each with `_id`, `customer_id` and `order_total`: 4 of "
           "the 7 orders, as `WHERE status = 'completed'` matched in Topic 5."),

    block("2.4", "2.7", "Operators, sorting, and fields inside fields"),
    step("2.4", "Orders over $50",
         body="A condition can use an operator: `{\"order_total\": {\"$gt\": 50}}` is SQL's `order_total > 50`. "
              "The others: `$gte`, `$lt`, `$lte`, `$ne` (not equal), `$in` and `$nin` (in a list, or not).\n\n"
              + sql_md("2.4"),
         ask="Which orders are over $50?"),
    code('%%mongodb\ndb.orders.find({"order_total": {"$gt": 50}}, {"order_total": 1})', label="2.4"),
    answer("**Orders 104 (129.98) and 105 (79.99).** Order 102, at 49.99, is not over 50. `$gt` compares a "
           "number with numbers: an `order_total` saved as text, `\"129.98\"`, would not match at all."),

    step("2.5", "The three largest orders, and a count",
         body="`sort` orders the results by a field: `-1` is largest first, `1` smallest first. `limit` keeps the "
              "first few. `countDocuments` counts the documents that match a filter. The empty filter, `{}`, "
              "matches every document.\n\n" + sql_md("2.5")),
    code('%%mongodb\ndb.orders.find({}, {"order_total": 1}).sort({"order_total": -1}).limit(3)\n'
         'db.orders.countDocuments({"status": "completed"})', label="2.5"),
    expect("Orders 104, 105 and 102, largest first, then `4`."),

    step("2.6", "Paid by card",
         body="An order's payment is an object inside it. A path in dot notation reaches a field inside an object: "
              "the outer field, a dot, then the field inside it. In MySQL, the method was in the `payments` "
              "table, so the same question took a join.\n\n" + sql_md("2.6"),
         task="the path to the payment's `method`, in the filter and in the projection."),
    blank_code(CARD_BLANKS, label="2.6", answers=["payment.method", "payment.method"], done=CARD),
    fill_answer("2.6", CARD_BLANKS, "mongo",
                "`payment.method` is the `method` field inside the `payment` object. Order 106 has no `payment`, "
                "so it does not match, and no error comes up."),
    expect("3 documents, orders 101, 103 and 105, each with its `payment` showing only `method`."),

    step("2.7", "Orders with no payment",
         body="`$exists` asks whether a document has a field at all. In Topic 4 this question took a `LEFT JOIN`, "
              "which keeps the orders with no payment row, then `IS NULL`.\n\n" + sql_md("2.7"),
         ask="Which orders have no payment?"),
    code('%%mongodb\ndb.orders.find({"payment": {"$exists": false}}, {"status": 1, "order_total": 1})', label="2.7"),
    answer("**Only order 106,** Carol's pending order. In MySQL, an order with no payment has no row in "
           "`payments`; here, its document has no `payment` field. Order 104 is `paid` and not yet shipped: its "
           "payment is there."),

    md(r'''
### What Part 2 showed

| In SQL | In MongoDB |
|---|---|
| `WHERE status = 'completed'` | `{"status": "completed"}` |
| `WHERE order_total > 50` | `{"order_total": {"$gt": 50}}` |
| `SELECT order_id, order_total` | the projection `{"order_total": 1}`: `_id` comes too |
| `ORDER BY order_total DESC LIMIT 3` | `.sort({"order_total": -1}).limit(3)` |
| `SELECT COUNT(*) ... WHERE ...` | `countDocuments({...})` |
| a join to `payments`, then `WHERE p.method = 'card'` | `{"payment.method": "card"}` |
| `LEFT JOIN payments ... WHERE p.payment_id IS NULL` | `{"payment": {"$exists": false}}` |

Part 3 searches the array of lines inside each order, where a filter has a catch.
'''),
    check(UNCHANGED, label="check-2"),
])

SECTIONS["s2"] = {"description": "Part 2: find documents, beside SQL", "start": "p2-title"}


def sql_panel(label):
    return panel_code(SQL[label], lang="sql")


@slide_fn
def p2_title(C, O):
    body = '''
<p class="eyebrow">Part 2 · 20 min</p>
<h1>Find: documents, beside SQL</h1>
<p class="lede">Filters, operators, projection, sorting and counting, and dot notation for fields inside fields.</p>
''' + recap("Part 1 showed", "JSON has objects, arrays and values, and they nest. An object’s fields have no order "
                             "that matters; an array’s elements do. MongoDB stores JSON as BSON, which has more types.")
    return slide("p2-title", body=body, cls="opener", notes="""
Part 2 puts the shop into MongoDB and reads it. Every query has its SQL beside it: they know the SQL from Topics 4 and 5, and the MongoDB is the same question written as a document.""")


@slide_fn
def p2_collections(C, O):
    rows = [("a table", "a collection"), ("a row", "a document"),
            ("a column, the same in every row", "a field, in the documents that have it"),
            ("the primary key", "_id")]
    trs = "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td></tr>" for a, b in rows)
    body = f'''
<div class="cols">
<table class="t grow"><tr class="thead"><th>In MySQL</th><th>In MongoDB</th></tr>{trs}</table>
{panel_out(O["2.1"], cls="w-wide", label="2.1 · Output")}
</div>
<p class="note">Eve’s document has no postcode, and order 106’s no payment: a document has the fields it needs, not every column.</p>'''
    return slide("p2-collections", eyebrow=P2, tags=[CHECKPOINT, turn("2.1", "2.3"), run("2.1")],
                 title="A database of collections, a collection of documents", body=body, notes="""
Your turn: 2.1 to 2.3, about five minutes. 2.1 is the checkpoint: it loads the shop, and running it again starts Part 2 over.

The words map one to one, with one difference: in a table every row has every column, NULL or not; a document has the fields it needs. Eve’s customer document has no postcode field at all, where her row had a NULL.""")


@slide_fn
def p2_one(C, O):
    body = f'''
<div class="cols">
{panel_code(C["2.2"], lang="mongo")}
<p class="note grow">In MySQL: a row of orders, two rows of order_lines, and no row of payments.</p>
</div>
{panel_docs(O["2.2"], width=84, cls="fragment")}'''
    return slide("p2-one", eyebrow=P2, tags=[run("2.2")], title="Order 106, in one read", body=body, notes="""
The filter is itself a document: {"_id": 106} means _id equals 106. The order comes back with its lines inside, the two order_lines rows of MySQL, and with no payment field, because Carol has not paid. In MySQL this took three queries, or a join over three tables. Each line keeps a copy of its product’s name, so the order reads without the products table.""")


@slide_fn
def p2_filter(C, O):
    body = f'''
{panel_code(C["2.3"], lang="mongo")}
<div class="cols">
{sql_panel("2.3")}
{panel_docs(O["2.3"], width=60, cls="grow fragment")}
</div>'''
    return slide("p2-filter", eyebrow=P2, tags=[run("2.3")], title="A filter, and a projection that picks fields",
                 body=body, notes="""
Two arguments: the filter, like WHERE, and the projection, like the SELECT list. 1 keeps a field; _id comes along unless the projection says "_id": 0. Completed is 4 of the 7 orders, as in Topic 5.""")


@slide_fn
def p2_operators(C, O):
    body = f'''
<div class="cols">
<div class="stack">
{panel_code(C["2.4"], lang="mongo")}
{sql_panel("2.4")}
</div>
<div class="grow stack">
{panel_docs(O["2.4"], width=60, cls="fragment")}
<p class="note fragment">Not order 102, at 49.99. A total saved as text, "129.98", would not match: $gt compares a number with numbers.</p>
</div>
</div>
<p class="note">The others: $gte, $lt, $lte, $ne, $in and $nin.</p>'''
    return slide("p2-operators", eyebrow=P2, tags=[turn("2.4", "2.7"), run("2.4"), ASK],
                 title="Orders over $50: which?", body=body, notes="""
Your turn: 2.4 to 2.7, about eight minutes. Answer 2.4’s question first; 2.6 has blanks to fill in; 2.7 asks a question too.

An operator goes in a document of its own, as the value of the field: {"$gt": 50}. MongoDB compares values of the same kind: a number with numbers, text with text. An order_total saved as text would silently drop out of this query; remember it for next week’s lecture on changing a document’s shape.""")


@slide_fn
def p2_sort(C, O):
    body = f'''
{panel_code(C["2.5"], lang="mongo")}
<div class="cols">
{sql_panel("2.5")}
{panel_docs(O["2.5"], width=60, cls="grow")}
</div>'''
    return slide("p2-sort", eyebrow=P2, tags=[run("2.5")], title="Largest first, the first three, and a count",
                 body=body, notes="""
sort takes a document: the field, then 1 or -1. limit keeps the first few, as SQL’s LIMIT. countDocuments counts, with a filter. The empty filter {} matches every order.""")


@slide_fn
def p2_dot(C, O):
    body = f'''
{panel_code(C["2.6"], lang="mongo")}
<div class="cols">
{panel_answer([("payment.method", "the method field inside the payment object")])}
{panel_docs(O["2.6"], width=72, cls="grow fragment")}
</div>
<p class="note">In SQL, the method was in another table, so the same question took a join.</p>'''
    return slide("p2-dot", eyebrow=P2, tags=[FILL, run("2.6")], title="Paid by card: a field inside a field",
                 body=body, notes="""
Fill in the blanks: about two minutes. The path is the outer field, a dot, then the field inside: payment.method, in double quotes because of the dot. The same path goes in the projection, which then shows only the method inside payment.

Order 106 has no payment and simply does not match: no error. The SQL needed a join to payments; here the payment is inside its order.""")


@slide_fn
def p2_missing(C, O):
    body = f'''
{panel_code(C["2.7"], lang="mongo")}
{sql_panel("2.7")}
<div class="cols">
{panel_docs(O["2.7"], width=60, cls="fragment")}
<p class="note grow fragment">In MySQL, no row in payments. Here, no payment field.</p>
</div>'''
    return slide("p2-missing", eyebrow=P2, tags=[run("2.7"), ASK], title="Which orders have no payment?",
                 body=body, notes="""
Topic 4’s anti-join, as one condition: {"$exists": false} finds the documents without the field. Order 104 is paid but not shipped, so it has its payment. Only Carol’s pending order 106 has none.""")


@slide_fn
def p2_summary(C, O):
    rows = [
        ("WHERE status = 'completed'", '{"status": "completed"}'),
        ("WHERE order_total > 50", '{"order_total": {"$gt": 50}}'),
        ("SELECT order_id, order_total", '{"order_total": 1}, as the projection'),
        ("ORDER BY order_total DESC LIMIT 3", '.sort({"order_total": -1}).limit(3)'),
        ("COUNT(*)", "countDocuments({...})"),
        ("JOIN payments ... WHERE p.method = 'card'", '{"payment.method": "card"}'),
        ("LEFT JOIN payments ... IS NULL", '{"payment": {"$exists": false}}'),
    ]
    trs = "".join(f'<tr><td><p class="mono">{esc(a)}</p></td><td><p class="mono">{esc(b)}</p></td></tr>'
                  for a, b in rows)
    body = f'''
<table class="t"><tr class="thead"><th style="width:48%">In SQL</th><th style="width:52%">In MongoDB</th></tr>{trs}</table>
<p class="note">Part 3: the array of lines inside each order, where a filter has a catch.</p>'''
    return slide("p2-summary", eyebrow=P2, title="What Part 2 showed: find, beside SQL", body=body, notes="""
A reference to keep: every query in Part 2, both ways. The last two rows are where documents differ most from tables: the payment is inside its order, so the join and the anti-join become a condition on a field.""")
