"""Opening: the notebook's title, setup and helper cells, and the opening slides."""
from kit import (CELLS, SECTIONS, slide_fn, md, code, expect, panel_code, turn, ASK,
                 CHECKPOINT, FILL, slide, esc)
from seed import helpers_data

COLAB_URL = ("https://colab.research.google.com/github/sreent/data-management-intro/"
             "blob/main/Document%20Modelling/06-code-along-document-modelling.ipynb")

CELLS.extend([
    md(f'<a href="{COLAB_URL}" target="_parent"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open In Colab"/></a>'),
    md(r'''
# Topic 6 Code-Along — Document Modelling: Profiles, Documents and Contracts

This notebook goes with the Topic 6 lecture. Each step on a slide has a number, such as **▶ 2.3**; the cell with the same heading here is the one to run. Run the cells in order, from the top.

**Last week's claim, and today's question.** Last week's code-along ended on a claim you will often read: MongoDB has "not-so-great support for joins (or complex queries) or transactions". Today asks: *many teams read the same user profile. How should it be stored, and how do the teams agree on its shape?* Part 2 tests the claim, and the close answers the question.

**RideLink**, a super-app for rides, food delivery and payments, runs through the whole lecture. Part 1 introduces it and keeps user profiles in MySQL tables. Parts 2–5 keep them in MongoDB: Parts 2 and 3 design the profile document, and Parts 4 and 5 work out how the teams that read profiles agree on its shape, change it safely, and check it.

**How the code-along works**

- The slides tell the story. A few times in each part, a slide marked **Your turn** starts a short block of cells to run. Each block has a heading here, such as *Your turn: 2.1–2.3*, and each cell's heading matches the step number on the slide.
- Some cells ask a question under **Before you run**. Write your answer down, then run the cell.
- Five cells, one in each part, have blanks, `___`, under **Fill in the blanks**. Fill them in, then run the cell; while a blank is left, the cell only prints a reminder. Stuck? The collapsed **Answer** under the cell has the completed code.
- Under each cell, an **Expected** line or a collapsed **Answer** tells you what you should see. The slides show the results we discuss.

**If you fall behind, or Colab restarts:** run the Setup cells again. From Part 2 on, each part starts with a checkpoint cell that rebuilds the database as it stands at that point; after it, run that part's cells in order up to where the class is.

**Time budget:** Opening and setup ~10 min | Part 1 ~17 min | Part 2 ~17 min | Part 3 ~27 min | Break 30 min | Part 4 ~27 min | Part 5 ~22 min | Close ~10 min | Spare ~20 min | **Total 3 h, including the break**

**Tools required:** Google Colab with MySQL (`%%sql` magic, as in Topics 4 and 5) and MongoDB (`%%mongodb` magic via `cellspell`)

---

## Setup

Run these cells now, while the opening slides are on. Installing MySQL and MongoDB takes two or three minutes.

**Cell 1 — Install MySQL and connect `%%sql`:**
'''),
    code(r'''
# Topic 6 — Document Modelling: Code-Along
!apt-get update -qq > /dev/null
!apt-get install -y -qq mysql-server > /dev/null
!service mysql start
!mysql -e "CREATE USER IF NOT EXISTS 'rideuser'@'localhost' IDENTIFIED BY 'ridepass';"
!mysql -e "CREATE DATABASE IF NOT EXISTS ridelink;"
!mysql -e "GRANT ALL PRIVILEGES ON *.* TO 'rideuser'@'localhost';"
!mysql -e "SELECT 'MySQL is ready!' AS status;"

!pip install -q "sqlalchemy>2.0.20" ipython-sql==0.5.0 pymysql==1.1.0 prettytable==2.0.0
%reload_ext sql
%sql mysql+pymysql://rideuser:ridepass@localhost/ridelink
''', label="setup-1", test=r'''
!mysql -e "CREATE USER IF NOT EXISTS 'rideuser'@'localhost' IDENTIFIED BY 'ridepass';"
!mysql -e "CREATE DATABASE IF NOT EXISTS ridelink;"
!mysql -e "GRANT ALL PRIVILEGES ON *.* TO 'rideuser'@'localhost';"
!mysql -e "SELECT 'MySQL is ready!' AS status;"

%reload_ext sql
%sql mysql+pymysql://rideuser:ridepass@localhost/ridelink
'''),
    md("**Cell 2 — Install MongoDB and connect `%%mongodb`:**"),
    code(r'''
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
%mongodb mongodb://localhost:27017/ridelink
''', label="setup-2", test=r'''
print("MongoDB ready! (local test server)")
%load_ext cellspell.mongodb
%mongodb mongodb://localhost:27017/ridelink
'''),
    md("**Cell 3 — Reset the MongoDB database (safe to re-run):**"),
    code("%%mongodb\ndb.dropDatabase()", label="setup-3"),
    md("**Cell 4 — Helpers** (run it once; you don't need to read it):"),
    code(r'''
#@title Cell 4 — Helpers (run once; no need to read)
import copy
import json
from decimal import Decimal
from pymongo import MongoClient
from sqlalchemy import create_engine, text

# Python's own connection to the MySQL database that %%sql uses (Part 1)
engine = create_engine("mysql+pymysql://rideuser:ridepass@localhost/ridelink")

# Python's own connection to the MongoDB database that %%mongodb uses (Parts 2-5)
client = MongoClient("mongodb://localhost:27017")
db = client["ridelink"]

def _json_value(value):
    # MySQL DECIMAL values arrive in Python as Decimal; print them as JSON numbers
    return float(value) if isinstance(value, Decimal) else str(value)

def show(doc):
    """Print a JSON document with each list item on one line."""
    fields = []
    for key, value in doc.items():
        if isinstance(value, list) and value:
            items = ",\n".join("    " + json.dumps(item, default=_json_value) for item in value)
            fields.append(f'  "{key}": [\n{items}\n  ]')
        else:
            fields.append(f'  "{key}": {json.dumps(value, default=_json_value)}')
    print("{\n" + ",\n".join(fields) + "\n}")

def checkpoint(part):
    """Rebuild the ridelink database as it stands at the start of Part `part`."""
    client.drop_database("ridelink")
    db.plans.insert_many(copy.deepcopy(PLANS))
    db.users.insert_many(copy.deepcopy(USERS))
    if part > 2:  # what Part 2 changed
        db.users.update_one({"userId": "passenger-1003"},
                            {"$set": {"accessibility": {"wheelchair": True}}})
        db.users.update_one({"userId": "passenger-1001"},
                            {"$push": {"savedPlaces": {"label": "Gym", "address": "10 Bayfront Ave"}},
                             "$inc": {"rewardPoints": 50}})
    if part > 3:  # what Part 3 changed
        names = {user["userId"]: user["displayName"] for user in USERS}
        summaries = [{"rideId": ride["rideId"], "fare": ride["fare"], "date": ride["date"],
                      "driver": names[ride["driverId"]]} for ride in RIDES]
        db.rides.insert_many(copy.deepcopy(RIDES))
        db.users.update_one({"userId": "passenger-1001"},
                            {"$push": {"recentRides": {"$each": summaries, "$slice": -3}}})
        db.plans.update_one({"planId": "plan-premium"}, {"$set": {"commissionRate": 0.18}})
    if part > 4:  # what Part 4 changed: Daniel joins; preferredZones becomes serviceAreas
        db.users.insert_one(copy.deepcopy(DANIEL))
        db.users.update_many({"preferences.preferredZones": {"$exists": True}},
                             [{"$set": {"preferences.serviceAreas": "$preferences.preferredZones",
                                        "schemaVersion": 2}}])
        db.users.update_many({"preferences.serviceAreas": {"$exists": True},
                              "preferences.preferredZones": {"$exists": False}},
                             [{"$set": {"preferences.preferredZones": "$preferences.serviceAreas",
                                        "schemaVersion": 2}}])
        db.users.update_many({"schemaVersion": 2}, {"$unset": {"preferences.preferredZones": ""}})
    print(f"Checkpoint: start of Part {part}")
    for name in sorted(db.list_collection_names()):
        print(f"  {name}: {db[name].count_documents({})} documents")

def role_fields():
    """Print the fields that only one role's documents have (Part 2)."""
    fields = {}   # role -> every field its documents have, in order
    for user in db.users.find({}, {"_id": 0}):
        names = fields.setdefault(user["role"], [])
        names += [field for field in user if field not in names]
    print("Fields only one role has:")
    for role, names in fields.items():
        others = {field for other, its in fields.items() if other != role for field in its}
        print(f"  {role}: " + ", ".join(field for field in names if field not in others))

# RideLink's data, from resources/ridelink/seed-data.js in the course repository.
# RIDES are Sarah's rides, which Part 3 inserts; DANIEL is the driver who signs up in
# Part 4; SITI is the driver who signs up with an old version of the app in Part 5.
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
''', label="setup-4", form=True),
    expect("`Helpers ready.`"),
])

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
<div class="bar"></div>
<p class="eyebrow">Data Models · Topic 6 · Code-along lecture</p>
<h1>Document Modelling</h1>
<p class="sub">Why a document store, how services agree on JSON, and how to change a shared document without breaking other teams</p>
<p class="byline">Tarapong Sreenuch</p>
</div>
{panel_code(profile, lang="json", cls="cover-code")}
</div>'''
    return slide("cover", body=body, cls="opener", footer=False, notes="""
Open with last week’s claim: MongoDB is weak at joins and transactions. If so, why do so many app teams keep their data in it? Today answers that, then adds what last week left out: the agreement between the teams that share a document.""")


@slide_fn
def how(C, O):
    body = f'''
<p class="note">Open <b>06-code-along-document-modelling.ipynb</b> in Colab now and run the four Setup cells. Installing MySQL and MongoDB takes two or three minutes.</p>
<div class="cards four">
<div class="card">{turn("1.1", "1.4")}<h3>Run in short blocks</h3><p class="body">A “Your turn” slide starts a block: a few cells to run. ▶ 1.2 is the cell headed ▶ 1.2. Between blocks, just listen.</p></div>
<div class="card">{ASK}<h3>Answer, then run</h3><p class="body">Some cells ask a question first. Write your answer down, then run the cell and compare.</p></div>
<div class="card">{FILL}<h3>Fill in, then run</h3><p class="body">Five cells have blanks, ___, to fill in. Stuck? Open the Answer under the cell.</p></div>
<div class="card">{CHECKPOINT}<h3>Fell behind?</h3><p class="body">From Part 2 on, each part starts with a checkpoint cell that rebuilds the database. The slides show each block’s results too.</p></div>
</div>'''
    return slide("how", eyebrow="Before we start", title="Today you code along in Colab", body=body, notes="""
Give them two minutes to start the installs. Setup cell 1 prints “MySQL is ready!” and cell 2 prints “MongoDB ready!”. Part 1 uses only MySQL, the same %%sql setup as in Topics 4 and 5.

The rhythm for the day: story on the slides, then a short block of cells to run, then we talk about what came out. Most cells are already written; five, one in each part, have two blanks to fill in, and the slides reveal the answers. If someone’s Colab fails, they can follow from the slides, which show each result we talk about.""")


@slide_fn
def question(C, O):
    body = '''
<div class="cols">
<div class="grow stack">
<p class="eyebrow">Last week</p>
<p class="lede">In the JSON and MongoDB code-along you stored the shop’s orders as JSON documents, filtered on fields, arrays and nested documents, and corrected a line in place with $set.</p>
</div>
<div class="card quote">
<p class="label">Last week’s claim</p>
<p class="quote-text">“Not-so-great support for joins (or complex queries) or transactions”</p>
</div>
</div>
<p class="eyebrow">Today’s question</p>
<h2 class="statement">Many teams read the same user profile. How should it be stored, and how do the teams agree on its shape?</h2>'''
    return slide("question", body=body, cls="opener", notes="""
Ask: if last week’s line were the whole story, why would so many apps keep their data in MongoDB? Leave it open; Part 2 tests the claim on joins and transactions.

Then the question. Parts 1 to 3 answer how to store the profile; Parts 4 and 5 how the teams agree on its shape, change it and check it; the close, when not to use a document store at all.""")


@slide_fn
def plan(C, O):
    rows = [
        ("1", "RideLink: one app, many teams", "17"),
        ("2", "Why keep the profile in a document store?", "17"),
        ("3", "What stays in the profile, and what moves out?", "27"),
        ("", "Break", "30"),
        ("4", "How do we change the profile without breaking its readers?", "27"),
        ("5", "Where should the contract be checked?", "22"),
        ("", "Close: when is a document store the wrong choice? The 06 lab, and what comes next", "10"),
    ]
    trs = []
    for part, q, mins in rows:
        cls = ' class="band"' if q == "Break" else ""
        trs.append(f"<tr{cls}><td>{part}</td><td>{esc(q)}</td><td>{mins}</td></tr>")
    body = ('<table class="t">'
            '<tr class="thead"><th style="width:10%">Part</th><th style="width:76%">Question</th>'
            '<th style="width:14%;text-align:right">Minutes</th></tr>'
            + "".join(trs) + "</table>")
    return slide("plan", eyebrow="Plan", title="Five parts and a close, with a break after Part 3", body=body, notes="""
Parts 1 to 3 are about storing the profile; Parts 4 and 5 about the agreement between the teams that read it. Part 4 starts with a checkpoint cell, in case Colab has reset over the break. The plan leaves about 20 minutes spare, for setup, questions and anyone who falls behind.""")
