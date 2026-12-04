"""JSON and MongoDB code-along — the notebook's title, setup and helper cells, and the opening slides."""
from kit import (CELLS, SECTIONS, slide_fn, md, code, expect, panel_code, turn, ASK,
                 CHECKPOINT, FILL, slide, esc)
from shop_seed import helpers_data

COLAB_URL = ("https://colab.research.google.com/github/sreent/data-management-intro/"
             "blob/main/Document%20Modelling/06a-code-along-json-and-mongodb.ipynb")

CELLS.extend([
    md(f'<a href="{COLAB_URL}" target="_parent"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open In Colab"/></a>'),
    md(r'''
# Topic 6 Code-Along — JSON and MongoDB: the Shop's Orders as Documents

This notebook goes with the JSON and MongoDB lecture. Each step on a slide has a number, such as **▶ 2.3**; the cell with the same heading here is the one to run. Run the cells in order, from the top.

**The shop** from Topics 2 to 5 runs through the whole lecture: the same customers, products, orders and payments as the `orders_payments` database in MySQL, now as JSON documents in MongoDB. Each order is one document that holds its lines and its payment.

- **Part 1** reads and writes JSON: objects, arrays and values, on one order.
- **Part 2** finds documents, each query beside the SQL you know.
- **Part 3** searches the array of lines inside each order.
- **Part 4** corrects one element of that array, then the other ways to change and delete documents.
- **Part 5** adds it all up with an aggregation pipeline, as Topic 4's `GROUP BY` did.

**How the code-along works**

- The slides tell the story. A few times in each part, a slide marked **Your turn** starts a short block of cells to run. Each block has a heading here, such as *Your turn: 2.1–2.3*, and each cell's heading matches the step number on the slide.
- Some cells ask a question under **Before you run**. Write your answer down, then run the cell.
- Five cells, one in each part, have blanks, `___`, under **Fill in the blanks**. Fill them in, then run the cell; while a blank is left, the cell only prints a reminder. Stuck? The collapsed **Answer** under the cell has the completed code.
- Under each cell, an **Expected** line or a collapsed **Answer** tells you what you should see. The slides show the results we discuss.

**If you fall behind, or Colab restarts:** run the Setup cells again. From Part 2 on, each part starts with a checkpoint cell that loads the shop's documents; after it, run that part's cells in order up to where the class is.

**Time budget:** Opening and setup ~10 min | Part 1 ~15 min | Part 2 ~20 min | Part 3 ~15 min | Break 10 min | Part 4 ~30 min | Part 5 ~15 min | Close ~5 min | **Total 2 h, including the break**

**Tools required:** Google Colab with MongoDB (`%%mongodb` magic via `cellspell`, and PyMongo)

---

## Setup

Run these cells now, while the opening slides are on. Installing MongoDB takes about two minutes.

**Cell 1 — Install MongoDB and connect `%%mongodb`:**
'''),
    code(r'''
# Topic 6 — JSON and MongoDB: Code-Along
!wget -q http://archive.ubuntu.com/ubuntu/pool/main/o/openssl/libssl1.1_1.1.1f-1ubuntu2_amd64.deb
!dpkg -i libssl1.1_1.1.1f-1ubuntu2_amd64.deb > /dev/null 2>&1
!wget -qO - https://www.mongodb.org/static/pgp/server-4.4.asc | apt-key add - > /dev/null 2>&1
!echo "deb [ arch=amd64,arm64 ] http://repo.mongodb.org/apt/ubuntu bionic/mongodb-org/4.4 multiverse" | tee /etc/apt/sources.list.d/mongodb-org-4.4.list > /dev/null
!apt-get update -qq > /dev/null
!apt-get install -y -qq mongodb-org > /dev/null
!mkdir -p /data/db
!mongod --fork --logpath /var/log/mongodb.log --dbpath /data/db
!mongo --quiet --eval 'print("MongoDB ready!")'

!pip install "cellspell[mongodb] @ git+https://github.com/sreent/jupyter-query-magics.git" -q
%load_ext cellspell.mongodb
%mongodb mongodb://localhost:27017/orders_payments
''', label="setup-1", test=r'''
print("MongoDB ready! (local test server)")
%load_ext cellspell.mongodb
%mongodb mongodb://localhost:27017/orders_payments
'''),
    md("**Cell 2 — Helpers** (run it once; you don't need to read it):"),
    code(r'''
#@title Cell 2 — Helpers (run once; no need to read)
import copy
import json
from pymongo import MongoClient

# Python's own connection to the MongoDB database that %%mongodb uses
client = MongoClient("mongodb://localhost:27017")
db = client["orders_payments"]

def checkpoint(part):
    """Load the shop's documents, as they stand at the start of Part `part`.
    Only Part 4 changes them, and Part 5 starts again from the same documents."""
    client.drop_database("orders_payments")
    db.customers.insert_many(copy.deepcopy(CUSTOMERS))
    db.products.insert_many(copy.deepcopy(PRODUCTS))
    db.orders.insert_many(copy.deepcopy(ORDERS))
    print(f"Checkpoint: start of Part {part}")
    for name in sorted(db.list_collection_names()):
        print(f"  {name}: {db[name].count_documents({})} documents")

# The shop's documents, from resources/orders-payments/seed-documents.js in the course
# repository: the rows of seed-data.sql, the same data as Topics 2 to 5.
''' + helpers_data() + '''

# A cell that still has blanks (three underscores) prints a reminder instead of running
BLANK = "_" * 3

def _blanks_first(lines):
    if any(BLANK in line for line in lines):
        return [f"print('This cell still has blanks ({BLANK}). Fill them in, then run it again.')\\n"]
    return lines

_shell = get_ipython()
_shell.input_transformers_cleanup[:] = [t for t in _shell.input_transformers_cleanup
                                        if getattr(t, "__name__", "") != "_blanks_first"]
_shell.input_transformers_cleanup.append(_blanks_first)

print("Helpers ready.")
''', label="setup-2", form=True),
    expect("`Helpers ready.`"),
])

SECTIONS["s0"] = {"description": "Opening: how the code-along works, the shop as documents, and the plan",
                  "start": "cover"}


@slide_fn
def cover(C, O):
    order = [
        '{',
        '  "_id": 106,',
        '  "status": "pending",',
        '  "lines": [',
        '    {"name": "Widget A", "quantity": 3},',
        '    {"name": "Cable USB-C", "quantity": 2}',
        '  ],',
        '  "order_total": 39.95',
        '}',
    ]
    body = f'''
<div class="cover-grid">
<div class="cover-text">
<div class="bar"></div>
<p class="eyebrow">Data Models · Topic 6 · Code-along lecture</p>
<h1>JSON and MongoDB</h1>
<p class="sub">The shop’s orders as documents: find them, search the lines inside them, correct one line, and add them up</p>
<p class="byline">Tarapong Sreenuch</p>
</div>
{panel_code(order, lang="json", cls="cover-code")}
</div>'''
    return slide("cover", body=body, cls="opener", footer=False, notes="""
The shop from Topics 2 to 5, the same customers, products, orders and payments, now kept as JSON documents in MongoDB. The order on the right is Carol’s pending order 106, in part: in MySQL it was a row of orders and two rows of order_lines. Today: what JSON is, then how to find documents, search the list of lines inside each order, correct one line, and add it all up.""")


@slide_fn
def how(C, O):
    body = f'''
<p class="note">Open <b>06a-code-along-json-and-mongodb.ipynb</b> in Colab now and run the two Setup cells. Installing MongoDB takes about two minutes.</p>
<div class="cards four">
<div class="card">{turn("1.1", "1.3")}<h3>Run in short blocks</h3><p class="body">A “Your turn” slide starts a block: a few cells to run. ▶ 1.2 is the cell headed ▶ 1.2. Between blocks, just listen.</p></div>
<div class="card">{ASK}<h3>Answer, then run</h3><p class="body">Some cells ask a question first. Write your answer down, then run the cell and compare.</p></div>
<div class="card">{FILL}<h3>Fill in, then run</h3><p class="body">Five cells have blanks, ___, to fill in. Stuck? Open the Answer under the cell.</p></div>
<div class="card">{CHECKPOINT}<h3>Fell behind?</h3><p class="body">From Part 2 on, each part starts with a checkpoint cell that loads the shop’s documents. The slides show each block’s results too.</p></div>
</div>'''
    return slide("how", eyebrow="Before we start", title="Today you code along in Colab", body=body, notes="""
Give them two minutes to start the install. Setup cell 1 prints “MongoDB ready!”, and cell 2 “Helpers ready.”. Part 1 needs only Python, so anyone still installing can follow it.

The rhythm for the day: story on the slides, then a short block of cells to run, then we talk about what came out. Most cells are already written; five, one in each part, have blanks to fill in, and the slides reveal the answers. If someone’s Colab fails, they can follow from the slides, which show each result we talk about.""")


@slide_fn
def shop(C, O):
    rows = [
        ("customers", "customers", "5 documents. Eve has no postcode, and no orders"),
        ("products", "products", "6 documents. Screen 24\" has never been ordered"),
        ("orders, order_lines, payments", "orders", "7 documents. Each holds its lines, and its payment once it has one"),
        ("shipments, reviews, employees, ...", "", "Not used today"),
    ]
    trs = "".join(f"<tr><td>{esc(a)}</td><td>{esc(b) or '—'}</td><td>{esc(c)}</td></tr>" for a, b, c in rows)
    body = ('<table class="t">'
            '<tr class="thead"><th style="width:34%">Tables in MySQL (Topics 2 to 5)</th>'
            '<th style="width:20%">Collection</th><th style="width:46%">What is in it</th></tr>'
            + trs + "</table>"
            '<p class="note">The same rows: every _id is the row’s id, so customer 3 is Carol and order 106 is her pending order. '
            'Each line keeps a copy of its product’s name.</p>'
            '<p class="note">The data: <b>resources/orders-payments/seed-documents.js</b>, beside seed-data.sql.</p>')
    return slide("shop", eyebrow="The shop", title="The same shop, as three collections", body=body, notes="""
Same customers, products and orders as the SQL seed. Three tables become one collection: an order keeps its order_lines rows as a list inside it, and its payment row as an object inside it. Ask: which SQL table has no collection of its own here? order_lines and payments. Part 2 reads order 106 as one document; in MySQL it took three tables.""")


@slide_fn
def plan(C, O):
    rows = [
        ("1", "JSON: objects, arrays and values, on one order", "15"),
        ("2", "Find: filters, operators, projection, sort and dot notation, beside SQL", "20"),
        ("3", "Search an array: any line, or one line that meets every condition?", "15"),
        ("", "Break", "10"),
        ("4", "Correct one line of an order, and other changes", "30"),
        ("5", "Add it up: the aggregation pipeline", "15"),
        ("", "Close: what you can do now, and a claim for next week", "5"),
    ]
    trs = []
    for part, q, mins in rows:
        cls = ' class="band"' if q == "Break" else ""
        trs.append(f"<tr{cls}><td>{part}</td><td>{esc(q)}</td><td>{mins}</td></tr>")
    body = ('<table class="t">'
            '<tr class="thead"><th style="width:10%">Part</th><th style="width:76%">What</th>'
            '<th style="width:14%;text-align:right">Minutes</th></tr>'
            + "".join(trs) + "</table>")
    return slide("plan", eyebrow="Plan", title="Five parts and a close, with a break after Part 3", body=body, notes="""
Parts 1 to 3 read: JSON itself, then finding documents, then searching the list of lines inside each order. Part 4 changes documents, and Part 5 adds them up. Each part from 2 on starts with a checkpoint cell, in case Colab has reset. The minutes are estimates; Part 4 is the one to protect.""")
