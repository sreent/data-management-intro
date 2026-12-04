"""JSON and MongoDB code-along, Part 4 — Correct one line of an order, and other changes."""
from kit import (CELLS, SECTIONS, slide_fn, md, code, block, step, expect, answer, blank_code,
                 fill_answer, panel_code, panel_answer, panel_docs, panel_out, recap, turn, run, ASK, FILL,
                 CHECKPOINT, slide, esc)

P4 = "Part 4 · Correct an element"

MORE_CABLE = '''
%%mongodb
db.orders.updateOne({"_id": 106, "lines.name": "Cable USB-C"},
                    {"$set": {"lines.$.quantity": 3}, "$inc": {"order_total": 4.99}})
db.orders.findOne({"_id": 106}, {"lines.name": 1, "lines.quantity": 1, "order_total": 1})
'''

MONEY = '''
from bson.decimal128 import Decimal128

print("In Python:", 39.95 + 4.99)

db.money.drop()
db.money.insert_one({"_id": 106, "as_double": 39.95, "as_decimal": Decimal128("39.95")})
db.money.update_one({"_id": 106}, {"$inc": {"as_double": 4.99, "as_decimal": Decimal128("4.99")}})
print(db.money.find_one({"_id": 106}))
'''

PUSH = '''
%%mongodb
db.orders.updateOne({"_id": 106},
                    {"$push": {"lines": {"product_id": 2, "name": "Widget B",
                                         "quantity": 1, "unit_price": 14.99}},
                     "$set": {"order_total": 59.93}})
db.orders.findOne({"_id": 106}, {"lines.name": 1, "order_total": 1})
'''
assert PUSH.count('"$push"') == 1
PUSH_BLANKS = PUSH.replace('"$push"', '"___"')

PULL = '''
%%mongodb
db.orders.updateOne({"_id": 106},
                    {"$pull": {"lines": {"product_id": 1}},
                     "$set": {"order_total": 29.96}})
db.orders.findOne({"_id": 106}, {"lines.name": 1, "lines.quantity": 1, "order_total": 1})
'''

RENAME = '''
result = db.orders.update_many(
    {"status": {"$in": ["pending", "paid"]}},
    {"$set": {"lines.$[line].name": "USB-C Cable"}},
    array_filters=[{"line.product_id": 5}])
print(f"Matched: {result.matched_count}, Modified: {result.modified_count}")
for order in db.orders.find({"lines.product_id": 5}, {"status": 1, "lines.name": 1}):
    print(order["_id"], order["status"], [line["name"] for line in order["lines"]])
'''

NO_OPERATOR = '''
%%mongodb
db.orders.updateOne({"_id": 106},
                    {"status": "cancelled"})
'''

REPLACE = '''
%%mongodb
db.orders.replaceOne({"_id": 106},
                     {"status": "cancelled"})
db.orders.findOne({"_id": 106})
'''

DELETE = '''
%%mongodb
db.orders.deleteMany({"status": "completed",
                      "order_date": {"$lt": "2024-07-01"}})
db.orders.distinct("_id")
'''

SQL = {
    "4.2": "UPDATE order_lines SET quantity = 3\nWHERE order_id = 106 AND product_id = 5;\n"
           "-- the trigger trg_orderline_after_update sets orders.order_total: 44.94",
    "4.5": "DELETE FROM order_lines WHERE order_id = 106 AND product_id = 1;",
    "4.9": "DELETE FROM orders\nWHERE status = 'completed' AND order_date < '2024-07-01';",
}

CELLS.extend([
    md(r'''
---

## Part 4 — Correct one line of an order, and other changes (~25 min)

Carol's order 106 is still pending, so she can change it. In MySQL, each change to an order's lines was an `UPDATE`, `INSERT` or `DELETE` on `order_lines`, and a trigger kept `orders.order_total` in step with the lines (Topic 5). Here the lines are inside the order and no trigger runs: each update changes a line and the total together.
'''),
    block("4.1", "4.3", "One more cable"),
    step("4.1", "Reload the shop (Part 4 checkpoint)",
         body="`checkpoint(4)` loads the shop's documents as Part 2 found them: Parts 2 and 3 changed nothing. Run "
              "it now, and again whenever you want to start Part 4 over."),
    code("checkpoint(4)", label="4.1"),
    expect("`Checkpoint: start of Part 4`, then `customers: 5 documents`, `orders: 7 documents` and "
           "`products: 6 documents`."),

    step("4.2", "Carol adds one more cable",
         body="Carol wants 3 cables in place of 2. The query finds order 106 *and* its Cable line, with "
              "`\"lines.name\": \"Cable USB-C\"`. In the update, `$` stands for the first element of `lines` that "
              "the query matched, as in 3.5's projection: `\"lines.$.quantity\"` is the Cable line's quantity. "
              "`$inc` adds the cable's price, 4.99, to `order_total` in the same update.\n\nIn MySQL (Topic 5):\n\n"
              "```sql\n" + SQL["4.2"] + "\n```",
         ask="The total was 39.95. What will it be after the update?"),
    code(MORE_CABLE, label="4.2"),
    answer("**44.940000000000005, not 44.94.** The Cable line now has a quantity of 3, and the Widget A line is "
           "untouched. A number with a decimal point is saved as a double, which holds most amounts of money only "
           "approximately: 39.95 and 4.99 are each a tiny fraction off, and their sum shows it. MySQL's "
           "`order_total` is a `DECIMAL(10,2)`, which stores cents exactly: its trigger gave 44.94. 4.3 shows "
           "MongoDB's exact type."),

    step("4.3", "Money, exactly",
         body="BSON's `Decimal128` stores a decimal amount exactly, as MySQL's `DECIMAL` does. `%%mongodb` cannot "
              "write one, so this cell is Python, with PyMongo's `db` from the Helpers cell. It makes the same "
              "addition in Python, then in a document of its own, in a collection called `money`: once as "
              "doubles, and once as `Decimal128`."),
    code(MONEY, label="4.3"),
    expect("`In Python: 44.940000000000005`: the double is not MongoDB's doing. Then the document, with "
           "`'as_double': 44.940000000000005` and `'as_decimal': Decimal128('44.94')`."),
    md(r'''
This shop keeps its money as plain numbers, as written in `seed-data.sql`, so from here on each update sets the new total itself, worked out to the cent, as the shop's app would. A shop that saves its money as `Decimal128` can let `$inc` add it exactly. (`%%mongodb` prints a `Decimal128` in quotes, such as `"44.94"`, though it is a number.)
'''),

    block("4.4", "4.6", "A line in, a line out, and every matching line"),
    step("4.4", "A Widget B in",
         body="Carol adds one Widget B, product 2, at 14.99. `$push` adds an element to the end of an array. The "
              "same update sets the new total: 44.94 + 14.99 = 59.93.",
         task="the operator that adds the new line to the end of `lines`."),
    blank_code(PUSH_BLANKS, label="4.4", answers=["$push"], done=PUSH),
    fill_answer("4.4", PUSH_BLANKS, "mongo",
                "`$push` adds its value, the new line, at the end of `lines`. In MySQL this was an "
                "`INSERT INTO order_lines`, after which the trigger updated the total. Run the cell twice and "
                "Carol has two Widget B lines: 4.1 starts Part 4 again."),
    expect("`Matched: 1, Modified: 1`, then three lines, Widget A, Cable USB-C and, last, Widget B, and "
           "`order_total` `59.93`."),

    step("4.5", "The Widget As out",
         body="Carol removes her 3 Widget As, product 1. `$pull` removes every element of an array that meets a "
              "condition, written like a query on the elements. The total: 59.93 − 3 × 9.99 = 29.96.\n\n"
              "In SQL:\n\n```sql\n" + SQL["4.5"] + "\n```"),
    code(PULL, label="4.5"),
    expect("`Matched: 1, Modified: 1`, then two lines, Cable USB-C ×3 and Widget B ×1, and `order_total` "
           "`29.96`."),

    step("4.6", "The cable gets a new name",
         body="The supplier renames Cable USB-C to USB-C Cable. Each line keeps a copy of its product's name. The "
              "orders not yet shipped, `pending` or `paid`, should show the new name; the orders already shipped "
              "keep the name they went out with. `$[line]` stands for every element of `lines` that the filter "
              "named `line` matches, and `array_filters` gives the filter: the lines whose `product_id` is 5. "
              "`%%mongodb` cannot pass `array_filters`, so this cell is Python again. It then prints every order "
              "that has a Cable line.",
         ask="How many orders will the update match, and how many will it change?"),
    code(RENAME, label="4.6"),
    answer("**Matched 2, modified 1.** The query matched the orders not yet shipped: 104, `paid`, and 106, "
           "`pending`. Order 104 has no Cable line, so nothing in it changed. In order 106 the Cable line now "
           "reads USB-C Cable; orders 103 and 107, already shipped, keep Cable USB-C. `$` changes only the first "
           "element the query matched; `$[line]` changes every element its filter matches; and `$[]` changes "
           "every element of the array. The product itself, in `products`, takes one more update."),

    block("4.7", "4.9", "Two ways to get an update wrong, and deleting"),
    step("4.7", "Carol cancels: an update with no operator",
         body="Carol cancels order 106. This update has the new status, but no operator.",
         ask="What will happen?"),
    code(NO_OPERATOR, label="4.7"),
    answer("**It is refused:** `update only works with $ operators`. `updateOne` and `updateMany` take "
           "operators, which say what to change: `{\"$set\": {\"status\": \"cancelled\"}}` sets `status` and "
           "keeps the rest. Replacing a whole document is a command of its own, `replaceOne`, which 4.8 runs. (The older `update` "
           "command, still in many tutorials, took a document with no operator as a whole new document.)"),

    step("4.8", "Carol cancels: replaceOne",
         body="`replaceOne` replaces the whole document with the one it is given, and keeps only the `_id`.",
         ask="What will order 106 hold afterwards?"),
    code(REPLACE, label="4.8"),
    answer("**Only its `_id` and `status`.** Its customer, lines and total are gone, and no error came up: "
           "`Matched: 1, Modified: 1`. The update Carol needed was "
           "`db.orders.updateOne({\"_id\": 106}, {\"$set\": {\"status\": \"cancelled\"}})`. Part 5's checkpoint "
           "loads order 106 again."),

    step("4.9", "Delete the old completed orders",
         body="The shop moves its completed orders from before 1 July 2024 to an archive, then deletes them here. "
              "`deleteMany` deletes every document that matches its filter. Dates here are text in year-month-day "
              "order, so comparing them as text compares the dates. `distinct` then lists the `_id` of each order "
              "left.\n\nIn SQL:\n\n```sql\n" + SQL["4.9"] + "\n```",
         ask="How many orders will it delete? What happens to their lines and payments?"),
    code(DELETE, label="4.9"),
    answer("**2: orders 101 and 102,** Alice's. Order 103 is from April but `shipped`; 105 and 107 are "
           "completed, but from July and August. Their lines and payments were inside them, so they went too, "
           "and nothing checked. In MySQL, the foreign key from `payments` refused the `DELETE`, so nothing was "
           "deleted: *Cannot delete or update a parent row: a foreign key constraint fails*. `ON DELETE CASCADE` "
           "covers the lines, not the payments. And `deleteMany({})`, with an empty filter, deletes every order."),
    md(r'''
### What Part 4 showed

| To | Write |
|---|---|
| change the element that the query found | `"lines.$.quantity"`, with a condition on `lines` in the query |
| change every element that a filter matches | `"lines.$[line].name"`, with `array_filters` |
| add an element to an array; remove the elements that meet a condition | `$push`; `$pull` |
| add to a number | `$inc`: as doubles, 39.95 + 4.99 gave 44.940000000000005; as `Decimal128`, 44.94 |
| change a field and keep the rest | `$set`: not an update with no operator, nor `replaceOne` by mistake |
| delete documents | `deleteMany(filter)`: what is inside them goes too |

In MySQL, a trigger kept the total in step and a foreign key protected the payments. Here, each update keeps the total in step itself, and nothing protects the payments.
'''),
])

SECTIONS["s4"] = {"description": "Part 4: correct one line of an order, and other changes", "start": "p4-title"}


@slide_fn
def p4_title(C, O):
    body = '''
<p class="eyebrow">Part 4 · 25 min</p>
<h1>Correct one line of an order, and other changes</h1>
<p class="lede">Carol’s pending order 106: one more cable, a line in, a line out. Then a rename, a cancellation gone wrong, and a delete.</p>
''' + recap("Part 3 showed", "A condition on an array asks whether any element meets it; two conditions can be met "
                             "by two different elements. $elemMatch keeps them on one element, and \"lines.$\" "
                             "shows only the element that matched.")
    return slide("p4-title", body=body, cls="opener", notes="""
Part 4 starts with a checkpoint cell, for anyone whose Colab reset over the break. In MySQL, a change to a line was a statement on order_lines, and a trigger kept the order’s total in step. Here the lines are inside the order, and nothing runs after an update: the update itself has to change the line and the total.""")


@slide_fn
def p4_positional(C, O):
    body = f'''
{panel_code(C["4.2"], lang="mongo")}
{panel_docs(O["4.2"], width=100, cls="fragment")}
<p class="note bad fragment">44.940000000000005: a double holds 39.95 and 4.99 only approximately. In MySQL, DECIMAL(10,2) and the trigger gave 44.94.</p>'''
    return slide("p4-positional", eyebrow=P4, tags=[CHECKPOINT, turn("4.1", "4.3"), run("4.2"), ASK],
                 title="One more cable: what will the total be?", body=body, notes="""
Your turn: 4.1 to 4.3, about seven minutes. 4.1 is the Part 4 checkpoint; then answer 4.2’s question before running it; 4.3 runs as it is.

The query finds the order and its Cable line; $ in the update is that line, as in 3.5’s projection. $set changes its quantity; $inc adds 4.99 to the total, in the same update. Most answer 44.94. Doubles are binary fractions: 39.95 and 4.99 cannot be held exactly, and the sum shows it. Not MongoDB’s fault: Python prints the same, in 4.3.""")


@slide_fn
def p4_money(C, O):
    body = f'''
{panel_code(C["4.3"], lang="py")}
{panel_out(O["4.3"])}
<p class="note good">Decimal128 stores cents exactly, as MySQL’s DECIMAL does. This shop keeps plain numbers, so from here each update sets the total, worked out to the cent.</p>'''
    return slide("p4-money", eyebrow=P4, tags=[run("4.3")], title="Money, exactly: Decimal128", body=body, notes="""
%%mongodb cannot write a Decimal128, so this cell is Python, with PyMongo, the driver an app would use. Python gives the same 44.940000000000005: doubles, not MongoDB. A shop should keep money as Decimal128, or as whole cents. This one keeps the seed’s plain numbers, so the next updates set each total, worked out to the cent, as the app would.""")


@slide_fn
def p4_push(C, O):
    body = f'''
<div class="cols">
{panel_code(C["4.4"], lang="mongo")}
{panel_answer([("$push", "adds the line to the end of lines")], cls="grow fragment")}
</div>
{panel_docs(O["4.4"], width=90, cls="fragment")}'''
    return slide("p4-push", eyebrow=P4, tags=[FILL, turn("4.4", "4.6"), run("4.4")],
                 title="A Widget B in: which operator?", body=body, notes="""
Your turn: 4.4 to 4.6, about eight minutes. Fill in 4.4’s blank, run 4.5, then stop at 4.6’s question.

$push adds to the end of an array; in MySQL, an INSERT INTO order_lines. The total is set in the same update: 44.94 + 14.99. Running 4.4 twice adds a second Widget B; 4.1 starts Part 4 again.""")


@slide_fn
def p4_pull(C, O):
    body = f'''
{panel_code(C["4.5"], lang="mongo")}
{panel_docs(O["4.5"], width=100)}
<p class="note">$pull takes a condition on the elements, and removes every element that meets it. In MySQL: DELETE FROM order_lines.</p>'''
    return slide("p4-pull", eyebrow=P4, tags=[run("4.5")], title="The Widget As out: $pull", body=body, notes="""
The condition {"product_id": 1} is written like a query on one element. Every line that meets it goes: here one. The total: 59.93 minus three Widget As at 9.99.""")


@slide_fn
def p4_every(C, O):
    body = f'''
{panel_code(C["4.6"], lang="py")}
<div class="cols">
{panel_out(O["4.6"], cls="fragment")}
<p class="note grow fragment">Matched 2: orders 104 and 106. Modified 1: order 104 has no Cable line.</p>
</div>'''
    return slide("p4-every", eyebrow=P4, tags=[run("4.6"), ASK], title="A new name in the orders not yet shipped: matched? modified?",
                 body=body, notes="""
Each line keeps a copy of the product’s name, so a rename touches every copy that should change. $ changes the first element the query matched; $[line] every element its filter matches; $[] every element. The query picks the orders, not yet shipped; array_filters picks the lines, product 5. Matched counts documents the query found; Modified, documents that changed.

Should a shipped order show the new name? It went out with the old one, on its invoice. Whether a copy should follow its original is a design question: next week’s lecture takes it up.""")


@slide_fn
def p4_cancel(C, O):
    body = f'''
<div class="cols">
<div class="grow stack">
{panel_code(C["4.7"], lang="mongo")}
{panel_out(O["4.7"], cls="fragment", label="4.7 · Output")}
</div>
<div class="grow stack">
{panel_code(C["4.8"], lang="mongo")}
{panel_docs(O["4.8"], width=60, cls="fragment", label="4.8 · Output")}
</div>
</div>
<p class="note fragment">The update Carol needed: {{"$set": {{"status": "cancelled"}}}}. replaceOne kept the _id and dropped everything else, with no error.</p>'''
    return slide("p4-cancel", eyebrow=P4, tags=[turn("4.7", "4.9"), run("4.7"), run("4.8"), ASK],
                 title="Carol cancels: two ways to get it wrong", body=body, notes="""
Your turn: 4.7 to 4.9, about six minutes. Each has a question; answer it before running the cell.

4.7: an update with no operator is refused. The older update() command, still in many tutorials, took such a document as a whole new document. 4.8 does that deliberately: replaceOne is for replacing a whole document, and order 106 loses its customer, lines and total without a word. Part 5’s checkpoint loads it again.""")


@slide_fn
def p4_delete(C, O):
    body = f'''
<div class="cols">
{panel_code(C["4.9"], lang="mongo")}
{panel_out(O["4.9"], cls="grow fragment")}
</div>
<p class="note bad fragment">Orders 101 and 102 went, with their lines and payments, and nothing checked. In MySQL, the foreign key from payments refused this DELETE.</p>
<p class="note fragment">deleteMany({{}}), with an empty filter, deletes every order.</p>'''
    return slide("p4-delete", eyebrow=P4, tags=[run("4.9"), ASK], title="Delete the old completed orders: how many?",
                 body=body, notes="""
Completed and before 1 July 2024: Alice’s 101 and 102. 103 is from April but shipped, not completed. The dates are text in year-month-day order, so $lt compares them as dates.

What was inside the documents went with them. In MySQL, the payments’ foreign key refused the DELETE, and nothing went: ON DELETE CASCADE covers the lines, but a payment must keep its order. MongoDB has no foreign keys; deleteMany({}) would delete every order.""")


@slide_fn
def p4_summary(C, O):
    rows = [
        ("Change the element the query found", '"lines.$.quantity"'),
        ("Change every element a filter matches", '"lines.$[line].name", array_filters'),
        ("Add an element; remove elements", "$push; $pull, with a condition"),
        ("Add to a number", "$inc: exact only as Decimal128"),
        ("Change a field, keep the rest", "$set: not replaceOne"),
        ("Delete documents", "deleteMany(filter): what is inside goes too"),
    ]
    trs = "".join(f'<tr><td>{esc(a)}</td><td><p class="mono">{esc(b)}</p></td></tr>' for a, b in rows)
    body = f'''
<table class="t"><tr class="thead"><th style="width:44%">To</th><th style="width:56%">Write</th></tr>{trs}</table>
<p class="note">In MySQL, a trigger kept the total in step and a foreign key protected the payments. Here, each update keeps the total in step itself, and nothing protects the payments.</p>'''
    return slide("p4-summary", eyebrow=P4, title="What Part 4 showed: changing documents", body=body, notes="""
The rows in the order of the part. The note is the trade: what was a table’s job in MySQL, a trigger or a foreign key, is now the job of whoever writes the update.""")
