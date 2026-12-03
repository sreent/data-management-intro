"""Topic 6 code-along: notebook cells and slides, defined together.

Each numbered step (e.g. "1.2") is one notebook code cell. Slides take that
cell's code from C[label] and its verified output from O[label].
"""
from kit import (md, code, step, expect, answer, lines, panel_code, panel_out,
                 run, ASK, CHECKPOINT, slide, esc, _plain)

COLAB_URL = ("https://colab.research.google.com/github/sreent/data-management-intro/"
             "blob/main/Document%20Modelling/06-code-along-document-modelling.ipynb")

CELLS = []
SLIDES = []
SECTIONS = {}


def slide_fn(fn):
    SLIDES.append((fn.__name__.replace("_", "-"), fn))
    return fn


# =====================================================================
# Opening and setup
# =====================================================================

CELLS += [
    md(f'<a href="{COLAB_URL}" target="_parent"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open In Colab"/></a>'),
    md(r'''
# Topic 6 Code-Along — Document Modelling: Profiles, Documents and Contracts

This notebook goes with the Topic 6 lecture. Each step on a slide has a number, such as **▶ 2.3**; the cell with the same heading here is the one to run. Run the cells in order, from the top.

**RideLink**, a super-app for rides, food delivery and payments, runs through the whole lecture. Part 1 introduces it. Parts 2–7 keep its user profiles in MongoDB, design the profile document, and work out how the teams that read profiles agree on their shape and change it safely.

**How each step works**

- Some steps ask a question under **Before you run**. Write your answer down, then run the cell.
- Under each cell, an **Expected** line or a collapsed **Answer** tells you what you should see.

**If you fall behind, or Colab restarts:** run the Setup cells again. From Part 2 on, each part starts with a checkpoint cell that rebuilds the database as it stands at that point.

**Time budget:** Opening and setup ~10 min | Part 1 ~15 min | Part 2 ~20 min | Part 3 ~30 min | Break 30 min | Part 4 ~20 min | Part 5 ~20 min | Part 6 ~20 min | Part 7 ~15 min | **Total 3 h, including the break**

**Tools required:** Google Colab with MongoDB (`%%mongodb` magic via `cellspell`), Python's built-in `sqlite3`, and `jsonschema` (already in Colab)

---

## Setup

Run these cells now, while the opening slides are on. Installing MongoDB takes a minute or two.

**Cell 1 — Install MongoDB:**
'''),
    code(r'''
# Topic 6 — Document Modelling: Code-Along
!wget -q http://archive.ubuntu.com/ubuntu/pool/main/o/openssl/libssl1.1_1.1.1f-1ubuntu2_amd64.deb
!dpkg -i libssl1.1_1.1.1f-1ubuntu2_amd64.deb > /dev/null 2>&1
!wget -qO - https://www.mongodb.org/static/pgp/server-4.4.asc | apt-key add - > /dev/null 2>&1
!echo "deb [ arch=amd64,arm64 ] http://repo.mongodb.org/apt/ubuntu bionic/mongodb-org/4.4 multiverse" | tee /etc/apt/sources.list.d/mongodb-org-4.4.list > /dev/null
!apt-get update -qq > /dev/null
!apt-get install -y -qq mongodb-org > /dev/null
!mkdir -p /data/db
!mongod --fork --logpath /var/log/mongodb.log --dbpath /data/db
!mongo --quiet --eval 'print("MongoDB ready!")'
''', label="setup-1", test='print("MongoDB ready! (local test server)")'),
    md("**Cell 2 — Install cellspell:**"),
    code(r'''
!pip install "cellspell[mongodb] @ git+https://github.com/sreent/jupyter-query-magics.git" -q
%load_ext cellspell.mongodb
''', label="setup-2", test="%load_ext cellspell.mongodb"),
    md("**Cell 3 — Connect:**"),
    code("%mongodb mongodb://localhost:27017/ridelink", label="setup-3"),
    md("**Cell 4 — Reset the database (safe to re-run):**"),
    code("%%mongodb\ndb.dropDatabase()", label="setup-4"),
    md("**Cell 5 — Helpers** (run it once; you don't need to read it):"),
    code(r'''
#@title Cell 5 — Helpers (run once; no need to read)
import json

def show(doc):
    """Print a JSON document with each list item on one line."""
    fields = []
    for key, value in doc.items():
        if isinstance(value, list) and value:
            items = ",\n".join("    " + json.dumps(item) for item in value)
            fields.append(f'  "{key}": [\n{items}\n  ]')
        else:
            fields.append(f'  "{key}": {json.dumps(value)}')
    print("{\n" + ",\n".join(fields) + "\n}")

print("Helpers ready.")
''', label="setup-5", form=True),
    expect("`Helpers ready.`"),
]

SECTIONS["s0"] = {"description": "Opening: how the code-along works, last week’s claim, and today’s question",
                  "start": "cover"}


@slide_fn
def cover(C, O):
    profile = [
        '{',
        '  "userId": "passenger-1001",',
        '  "displayName": "Sarah Tan",',
        '  "savedPlaces": [',
        '    {"label": "Home", "address": "123 Clementi Ave 3"}',
        '  ],',
        '  "rewardPoints": 2840',
        '}',
    ]
    body = f'''
<div class="cover-grid">
<div class="cover-text">
<p class="eyebrow">Data Models · Topic 6 · Code-along lecture</p>
<h1>Document Modelling</h1>
<p class="sub">Why a document store, how services agree on JSON, and how to change a shared document without breaking other teams</p>
<p class="byline">Tarapong Sreenuch · 5 December 2026</p>
</div>
{panel_code(profile, lang="json", cls="cover-code")}
</div>'''
    return slide("cover", body=body, cls="dark", footer=False, notes="""
Open with last week’s claim: MongoDB is weak at joins and transactions. If so, why do so many app teams keep their data in it? Today answers that, then adds what last week left out: the agreement between the teams that share a document.""")


@slide_fn
def how(C, O):
    body = f'''
<p class="note">Open <b>06-code-along-document-modelling.ipynb</b> in Colab now and run the five Setup cells. Installing MongoDB takes a minute or two.</p>
<div class="cards">
<div class="card">{run("1.2")}<h3>Follow the numbers</h3><p class="body">A step marked 1.2 on a slide is the cell headed ▶ 1.2 in the notebook. The notebook runs top to bottom, in slide order.</p></div>
<div class="card">{ASK}<h3>Answer, then run</h3><p class="body">Some steps ask a question first. Write your answer down, then run the cell and compare.</p></div>
<div class="card">{CHECKPOINT}<h3>Fell behind?</h3><p class="body">From Part 2 on, each part starts with a checkpoint cell that rebuilds the database as it stands at that point.</p></div>
</div>'''
    return slide("how", eyebrow="Before we start", title="Today you code along in Colab", body=body, notes="""
Give them two minutes to start the installs. Setup cell 1 prints “MongoDB ready!” when it is done. Part 1 needs only Python, so nobody has to wait for MongoDB before Part 2.""")


@slide_fn
def last_week(C, O):
    body = '''
<div class="cols">
<div class="grow stack">
<p class="lede">In the films lab you:</p>
<ul class="list">
<li>stored films as JSON documents in a collection</li>
<li>filtered on fields, arrays and nested documents, with $gt, $all, $nin, $exists and $elemMatch</li>
<li>changed one film in place with $set</li>
</ul>
</div>
<div class="card quote">
<p class="label">Last week’s slide</p>
<p class="quote-text">“Not-so-great support for joins (or complex queries) or transactions (next topic!)”</p>
<p class="body">Today: why app teams choose a document store anyway, and what that line leaves out.</p>
</div>
</div>'''
    return slide("last-week", eyebrow="Last week", title="You can already store and query JSON documents", body=body, notes="""
Ask: if that line were the whole story, why would so many apps keep their data in MongoDB? Leave it open. Part 2 comes back to joins and transactions, with a correction.""")


@slide_fn
def question(C, O):
    body = '''
<p class="eyebrow">Today’s question</p>
<h2 class="statement">Many teams read the same user profile. How should it be stored, and how do the teams agree on its shape?</h2>'''
    return slide("question", body=body, cls="dark", footer=False, notes="""
Leave this up for a moment. Parts 1 to 3 answer how to store the profile; Parts 4 to 6 how the teams agree on its shape and change it; Part 7 when not to use a document store at all.""")


@slide_fn
def plan(C, O):
    rows = [
        ("1", "RideLink: one app, many teams", "15"),
        ("2", "Why keep the profile in a document store?", "20"),
        ("3", "How should the profile document be shaped?", "30"),
        ("", "Break", "30"),
        ("4", "What do the profile’s readers rely on? The contract", "20"),
        ("5", "How do we change the profile without breaking them?", "20"),
        ("6", "Where should the contract be checked?", "20"),
        ("7", "When is a document store the wrong choice? Indexes, and what comes next", "15"),
    ]
    trs = []
    for part, q, mins in rows:
        cls = ' class="band"' if q == "Break" else ""
        trs.append(f"<tr{cls}><td>{part}</td><td>{esc(q)}</td><td>{mins}</td></tr>")
    body = ('<table class="t">'
            '<tr class="thead"><th style="width:10%">Part</th><th style="width:76%">Question</th>'
            '<th style="width:14%;text-align:right">Minutes</th></tr>'
            + "".join(trs) + "</table>")
    return slide("plan", eyebrow="Plan", title="Seven parts, with a break after Part 3", body=body, notes="""
Parts 1 to 3 are about storing the profile; Parts 4 to 6 about the agreement between the teams that read it. Part 4 starts with a checkpoint cell, in case Colab has reset over the break.""")


# =====================================================================
# Part 1 — RideLink: one app, many teams (SQLite)
# =====================================================================

SECTIONS["s1"] = {"description": "Part 1: RideLink’s profile in tables, and what it costs every team that reads it",
                  "start": "p1-title"}

CELLS += [
    md(r'''
---

## Part 1 — RideLink: one app, many teams (~15 min)

RideLink is one app for rides, food delivery and payments. Its users are passengers, drivers and merchants, and every user has a **profile**. Four teams read it:

| Team | Reads from the profile |
|---|---|
| Home screen | display name, saved places, payment methods, reward points |
| Ride matching | role, driver type, vehicle, preferred zones, maximum distance |
| Payments | payment methods, the commission rate a driver or merchant signed up at |
| Promotions | tier, loyalty tier, reward points |

In this part the profile is stored the way you have stored data so far: in relational tables. We use SQLite, which is built into Python.
'''),
    step("1.1", "Store two passengers' profiles in tables",
         body="Sarah has two saved places and two payment methods. Rani has no saved places and one payment method. "
              "A card has its last four digits and a wallet has a balance, so every payment row leaves one of those two columns empty."),
    code(r'''
import sqlite3

conn = sqlite3.connect(":memory:")
conn.executescript("""
CREATE TABLE Users (
    user_id       TEXT PRIMARY KEY,
    display_name  TEXT NOT NULL,
    phone         TEXT,
    reward_points INTEGER
);
CREATE TABLE SavedPlaces (
    place_id INTEGER PRIMARY KEY,
    user_id  TEXT NOT NULL REFERENCES Users(user_id),
    label    TEXT,
    address  TEXT
);
CREATE TABLE PaymentMethods (
    pm_id   INTEGER PRIMARY KEY,
    user_id TEXT NOT NULL REFERENCES Users(user_id),
    type    TEXT,
    last4   TEXT,
    balance REAL
);
INSERT INTO Users VALUES
    ('passenger-1001', 'Sarah Tan', '+6591234567', 2840),
    ('passenger-1003', 'Rani Devi', '+6587001234', 450);
INSERT INTO SavedPlaces VALUES
    (1, 'passenger-1001', 'Home',   '123 Clementi Ave 3'),
    (2, 'passenger-1001', 'Office', '1 Raffles Place');
INSERT INTO PaymentMethods VALUES
    (1, 'passenger-1001', 'card',    '4242', NULL),
    (2, 'passenger-1001', 'grabpay', NULL,   45.00),
    (3, 'passenger-1003', 'grabpay', NULL,   120.00);
""")

for table in ["Users", "SavedPlaces", "PaymentMethods"]:
    count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    print(f"{table}: {count} rows")
''', label="1.1"),
    expect("`Users: 2 rows`, `SavedPlaces: 2 rows`, `PaymentMethods: 3 rows`"),

    step("1.2", "Load Sarah's home screen with one query",
         body="The home screen needs Sarah's name, her saved places and her payment methods. One query joins the three tables.",
         ask="Sarah has 2 saved places and 2 payment methods. How many rows will the query return?"),
    code(r'''
HOME_SCREEN_SQL = """
SELECT u.display_name, s.label, p.type
FROM Users u
JOIN SavedPlaces    s ON s.user_id = u.user_id
JOIN PaymentMethods p ON p.user_id = u.user_id
WHERE u.user_id = ?
ORDER BY s.place_id, p.pm_id
"""

rows = conn.execute(HOME_SCREEN_SQL, ("passenger-1001",)).fetchall()
for row in rows:
    print(row)
print(len(rows), "rows")
''', label="1.2"),
    answer("**4 rows.** The join pairs every saved place with every payment method (2 × 2), so each place appears twice, "
           "each payment method appears twice, and Sarah's name appears four times. The app has to remove the duplicates."),

    step("1.3", "Run the same query for Rani",
         ask="Rani has no saved places and one payment method. What will the query return for her?"),
    code(r'''
rows = conn.execute(HOME_SCREEN_SQL, ("passenger-1003",)).fetchall()
print(rows)
print(len(rows), "rows")
''', label="1.3"),
    answer("**An empty list: 0 rows.** An inner join keeps a user only when every joined table has a matching row. "
           "Rani has no saved places, so she disappears, payment method and all, and nothing raises an error. "
           "Her home screen would be blank."),

    step("1.4", "Keep Rani with a LEFT JOIN",
         body="`LEFT JOIN` keeps every user, and fills the missing side with `NULL` (`None` in Python)."),
    code(r'''
HOME_SCREEN_SQL_LEFT = """
SELECT u.display_name, s.label, p.type
FROM Users u
LEFT JOIN SavedPlaces    s ON s.user_id = u.user_id
LEFT JOIN PaymentMethods p ON p.user_id = u.user_id
WHERE u.user_id = ?
ORDER BY s.place_id, p.pm_id
"""

for user_id in ["passenger-1001", "passenger-1003"]:
    rows = conn.execute(HOME_SCREEN_SQL_LEFT, (user_id,)).fetchall()
    print(f"{user_id}: {len(rows)} row(s)")
    for row in rows:
        print("   ", row)
''', label="1.4"),
    expect("Sarah still gets 4 rows. Rani now gets 1 row: `('Rani Devi', None, 'grabpay')`."),

    step("1.5", "Rebuild the profile the app needs",
         body="The app does not want rows. It wants one nested object per user, in the shape its screens read. "
              "Every team that reads the profile from these tables needs code like `load_profile`: "
              "it removes the duplicates and nests the rows again."),
    code(r'''
PROFILE_SQL = """
SELECT u.user_id, u.display_name, u.reward_points,
       s.place_id, s.label, s.address,
       p.pm_id, p.type, p.last4, p.balance
FROM Users u
LEFT JOIN SavedPlaces    s ON s.user_id = u.user_id
LEFT JOIN PaymentMethods p ON p.user_id = u.user_id
WHERE u.user_id = ?
ORDER BY s.place_id, p.pm_id
"""

def load_profile(user_id):
    rows = conn.execute(PROFILE_SQL, (user_id,)).fetchall()
    user_id, name, points = rows[0][:3]
    places, methods = {}, {}
    for row in rows:
        place_id, label, address, pm_id, pm_type, last4, balance = row[3:]
        if place_id is not None:
            places[place_id] = {"label": label, "address": address}
        if pm_id is not None:
            method = {"type": pm_type, "last4": last4, "balance": balance}
            methods[pm_id] = {k: v for k, v in method.items() if v is not None}
    return {"userId": user_id, "displayName": name, "rewardPoints": points,
            "savedPlaces": list(places.values()),
            "paymentMethods": list(methods.values())}

show(load_profile("passenger-1001"))
show(load_profile("passenger-1003"))
''', label="1.5"),
    expect("Sarah's profile with 2 saved places and 2 payment methods, with no duplicates. "
           "Rani's profile with an empty `savedPlaces` list and her wallet."),

    step("1.6", "Run the promotions team's nightly job",
         body="The promotions team wrote this job last year. It reads every user's reward points to decide who gets an offer. "
              "Run it now, before anything changes."),
    code(r'''
def promotions_job():
    for user_id, name, phone, points in conn.execute("SELECT * FROM Users"):
        print(f"{name}: {points} points")

promotions_job()
''', label="1.6"),
    expect("`Sarah Tan: 2840 points` and `Rani Devi: 450 points`."),

    step("1.7", "Add a feature: wheelchair access",
         body="The product team wants to record whether a passenger needs a wheelchair-accessible car. In tables, that means a migration: "
              "a new column in `Users`, or a new table that interested readers join. The profile team adds a column.",
         ask="What happens when the promotions job runs after the migration?"),
    code(r'''
try:
    conn.execute("ALTER TABLE Users ADD COLUMN needs_wheelchair INTEGER DEFAULT 0")
except sqlite3.OperationalError:
    pass  # already added, if you run this cell twice

try:
    promotions_job()
except ValueError as error:
    print("Promotions job failed:", error)
''', label="1.7"),
    answer("**`Promotions job failed: too many values to unpack (expected 4)`** (the wording varies a little between Python versions). "
           "The job unpacks every row of `SELECT *` into four names, so it depended on `Users` having exactly four columns. "
           "Nothing in the database recorded that dependency, so the profile team could not have known."),

    md(r'''
### What Part 1 showed

- **Rows, not profiles.** One query over three tables returned 4 rows for one user, with every place and payment method repeated.
- **Quiet gaps.** An inner join dropped Rani, and nothing raised an error.
- **Everyone rebuilds the shape.** `load_profile` exists only to turn rows back into the nested profile the app reads.
- **Changes reach every reader.** One new column broke a job that the profile team did not know depended on the table's shape.

Part 2 keeps each profile as one document, in the shape the app reads it.
'''),
]

P1 = "Part 1 · RideLink"


@slide_fn
def p1_title(C, O):
    body = '''
<p class="eyebrow">Part 1 · 15 min</p>
<h1>RideLink: one app, many teams</h1>
<p class="lede">Who reads a user’s profile, and what it costs to keep it in tables</p>'''
    return slide("p1-title", body=body, cls="dark", footer=False, notes="""
Part 1 runs in Python only (SQLite), so it works while MongoDB is still installing.""")


@slide_fn
def p1_roles(C, O):
    body = '''
<div class="cards">
<div class="card"><p class="label">Passenger</p><h3>Books rides and orders food</h3><p class="body">Sarah Tan: saved places, payment methods, reward points</p></div>
<div class="card"><p class="label">Driver</p><h3>Drives passengers or delivers food</h3><p class="body">Ahmad Ibrahim: vehicle, licence, preferred zones</p></div>
<div class="card"><p class="label">Merchant</p><h3>Sells food through the app</h3><p class="body">Ah Huat Chicken Rice: menu, opening hours, promotions</p></div>
</div>
<p class="note">Every user has a profile, and each kind of user has different fields in it.</p>'''
    return slide("p1-roles", eyebrow=P1, title="One app for rides, food and payments", body=body, notes="""
These are records from the notebook’s data, which Part 2 loads. A driver’s profile has a vehicle and a licence; a merchant’s has a menu. Different fields per role matters in Part 2.""")


@slide_fn
def p1_teams(C, O):
    rows = [
        ("Home screen", "display name, saved places, payment methods, reward points"),
        ("Ride matching", "role, driver type, vehicle, preferred zones, maximum distance"),
        ("Payments", "payment methods, the commission rate a driver or merchant signed up at"),
        ("Promotions", "tier, loyalty tier, reward points"),
    ]
    trs = "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in rows)
    body = ('<table class="t"><tr class="thead"><th style="width:22%">Team</th>'
            '<th style="width:78%">Reads from the profile</th></tr>' + trs + "</table>"
            '<p class="note">Each team reads a different part of the profile, and each depends on that part keeping its shape.</p>')
    return slide("p1-teams", eyebrow=P1, title="Four teams read the same profile", body=body, notes="""
Ask: if the profile team renamed “saved places”, which team would notice first? Keep this table in mind; Part 4 comes back to it as the contract.""")


@slide_fn
def p1_tables(C, O):
    def tbl(name, cols, extra=""):
        rows = "<br>".join(_plain(c) for c in cols)
        return f'<div class="tbl {extra}"><p class="tname">{name}</p><p class="mono">{rows}</p></div>'

    def link(kind):
        return f'<div class="link"><x-shape kind="{kind}" class="arrow"></x-shape><p class="linklabel">user_id</p></div>'

    body = f'''
<div class="schema">
{tbl("SavedPlaces", ["place_id  PK", "user_id   FK", "label", "address"])}
{link("arrow-right")}
{tbl("Users", ["user_id        PK", "display_name", "phone", "reward_points"], "main")}
{link("arrow-left")}
{tbl("PaymentMethods", ["pm_id    PK", "user_id  FK", "type", "last4", "balance"])}
</div>
<div class="runrow">
<p class="lede grow">Build the three tables and load Sarah’s and Rani’s rows.</p>
{panel_out(O["1.1"], cls="w-out")}
</div>'''
    return slide("p1-tables", eyebrow=P1, tags=[run("1.1")],
                 title="In tables, the profile is spread over three tables", body=body, notes="""
Run 1.1 together. Point out the payment table: a card has last4 and no balance, a wallet the reverse, so every row has an empty column.""")


@slide_fn
def p1_join_sarah(C, O):
    body = f'''
<p class="lede">Sarah has 2 saved places and 2 payment methods. The home screen loads them with one query.</p>
<div class="cols">
{panel_code(lines(C["1.2"], 2, 7), lang="sql", cls="grow")}
{panel_out(O["1.2"], cls="grow fragment")}
</div>
<p class="note fragment">4 rows: the join pairs each saved place with each payment method (2 × 2). Sarah’s name comes back four times, and the app has to remove the duplicates.</p>'''
    return slide("p1-join-sarah", eyebrow=P1, tags=[run("1.2"), ASK],
                 title="How many rows will Sarah’s home screen get?", body=body, notes="""
Take a show of hands: 2, 4, or something else? Then run 1.2 and click to reveal the output, then the explanation.""")


@slide_fn
def p1_join_rani(C, O):
    body = f'''
<p class="lede">Rani has no saved places and one payment method.</p>
<div class="cols">
{panel_code(lines(C["1.3"], 1, 1), lang="py", cls="grow")}
{panel_out(O["1.3"], cls="w-small fragment")}
</div>
<p class="note bad fragment">Nothing. An inner join keeps a user only when every joined table has a match. Rani’s home screen would be blank, and no error says why.</p>'''
    return slide("p1-join-rani", eyebrow=P1, tags=[run("1.3"), ASK],
                 title="What will the same query return for Rani?", body=body, notes="""
Most people expect one row, for her payment method. This is the first quiet failure of the day: wrong data, and no error.""")


@slide_fn
def p1_left_join(C, O):
    body = f'''
<div class="cols">
{panel_code(lines(C["1.4"], 2, 7), lang="sql", cls="grow")}
{panel_out(O["1.4"], cls="w-wide")}
</div>
<p class="note">Rani is back, as one row with None where a place would be. The app now has to handle duplicates for Sarah and None values for Rani.</p>'''
    return slide("p1-left-join", eyebrow=P1, tags=[run("1.4")],
                 title="A LEFT JOIN keeps Rani, with None for the gaps", body=body, notes="""
The fix is easy once you know it is needed. The point is what the app now receives: duplicates for one user, None values for another. Next: the code that turns this back into a profile.""")


def _between(src, first_marker, last_marker):
    src_lines = src.split("\n")
    a = next(i for i, l in enumerate(src_lines) if first_marker in l)
    b = next(i for i, l in enumerate(src_lines) if last_marker in l and i >= a)
    return src_lines[a:b + 1]


@slide_fn
def p1_rebuild(C, O):
    body = f'''
{panel_code(_between(C["1.5"], "def load_profile", '"paymentMethods": list'), lang="py")}
<p class="note">Every team that reads the profile from tables needs code like this.</p>'''
    return slide("p1-rebuild", eyebrow=P1, tags=[run("1.5")],
                 title="Every reader rebuilds the profile from rows", body=body, notes="""
Walk through it quickly: dictionaries keyed by id remove the duplicates, and None values are dropped. None of this is about the business. It is the cost of the storage shape not matching the app’s shape.""")


@slide_fn
def p1_rebuilt(C, O):
    out = O["1.5"].split("\n")
    end = out.index("}")
    sarah, rani = "\n".join(out[:end + 1]), "\n".join(out[end + 1:])
    body = f'''
<div class="cols">
{panel_out(sarah, cls="w-sarah", label="Sarah, passenger-1001")}
{panel_out(rani, cls="grow", label="Rani, passenger-1003")}
</div>
<p class="note">Part 2 stores each profile as one nested document like these.</p>'''
    return slide("p1-rebuilt", eyebrow=P1, tags=[run("1.5")],
                 title="The profile the app needs", body=body, notes="""
Point at Rani’s empty list: in a nested profile, having no saved places is just an empty array, not a row that a join can lose.""")


@slide_fn
def p1_feature(C, O):
    body = '''
<p class="lede">The product team wants to record whether a passenger needs a wheelchair-accessible car.</p>
<div class="cards two">
<div class="card"><p class="label">Option A</p><h3>Add a column to Users</h3><p class="body">One ALTER TABLE. Every program that reads Users now gets a table with one more column.</p></div>
<div class="card"><p class="label">Option B</p><h3>Add an AccessibilityNeeds table</h3><p class="body">Users stays as it is. Every reader that needs the feature adds another join, and the home screen’s rows multiply again.</p></div>
</div>
<p class="note">Either way, every team that reads these tables has to check its code.</p>'''
    return slide("p1-feature", eyebrow=P1, title="A new feature means a migration", body=body, notes="""
Ask who has to be told before the change ships. Answer: every team that reads these tables, including teams the profile team does not know about. The next two steps show one.""")


@slide_fn
def p1_job(C, O):
    body = f'''
<p class="lede">The promotions team wrote this nightly job last year. It reads every user’s points to decide who gets an offer.</p>
<div class="cols">
{panel_code(lines(C["1.6"], 1, 3), lang="py")}
{panel_out(O["1.6"], cls="grow")}
</div>
<p class="note good">It works today.</p>'''
    return slide("p1-job", eyebrow=P1, tags=[run("1.6")],
                 title="The promotions team’s nightly job", body=body, notes="""
Nothing special about this code: it reads the table as it is today. Ask whether anyone spots a risk before moving on.""")


@slide_fn
def p1_migration(C, O):
    body = f'''
{panel_code(C["1.7"], lang="py")}
{panel_out(O["1.7"], cls="fragment")}
<p class="note bad fragment">The job depended on Users having exactly four columns, and nothing recorded that.</p>'''
    return slide("p1-migration", eyebrow=P1, tags=[run("1.7"), ASK],
                 title="The profile team adds a column. What happens to the job?", body=body, notes="""
Ask for answers before running. The job unpacked every row of SELECT * into four names. The profile team had no way to know: nothing in the database records who reads a table, or how.""")


@slide_fn
def p1_summary(C, O):
    body = '''
<div class="cards two">
<div class="card"><h3>Rows, not profiles</h3><p class="body">One query returned 4 rows for one user.</p></div>
<div class="card"><h3>Quiet gaps</h3><p class="body">An inner join dropped Rani, with no error.</p></div>
<div class="card"><h3>Everyone rebuilds</h3><p class="body">load_profile exists only to turn rows back into the app’s shape.</p></div>
<div class="card"><h3>Changes reach every reader</h3><p class="body">One new column broke a job the profile team did not know about.</p></div>
</div>
<p class="note">Part 2: keep each profile as one document, in the shape the app reads it.</p>'''
    return slide("p1-summary", eyebrow=P1, title="What Part 1 showed", body=body, notes="""
Ask which of the four a document store fixes. It fixes the first three for the profile. The fourth comes back in Part 4 in a new form: with no schema in the database, nothing even fails loudly.""")
