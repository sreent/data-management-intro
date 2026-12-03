"""Opening: the notebook's title, setup and helper cells, and the opening slides."""
from kit import (CELLS, SECTIONS, slide_fn, md, code, expect, panel_code, run, ASK,
                 CHECKPOINT, slide, esc)
from seed import helpers_data

COLAB_URL = ("https://colab.research.google.com/github/sreent/data-management-intro/"
             "blob/main/Document%20Modelling/06-code-along-document-modelling.ipynb")

CELLS.extend([
    md(f'<a href="{COLAB_URL}" target="_parent"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open In Colab"/></a>'),
    md(r'''
# Topic 6 Code-Along — Document Modelling: Profiles, Documents and Contracts

This notebook goes with the Topic 6 lecture. Each step on a slide has a number, such as **▶ 2.3**; the cell with the same heading here is the one to run. Run the cells in order, from the top.

**RideLink**, a super-app for rides, food delivery and payments, runs through the whole lecture. Part 1 introduces it and keeps user profiles in MySQL tables. Parts 2–7 keep them in MongoDB, design the profile document, and work out how the teams that read profiles agree on their shape and change it safely.

**How each step works**

- Some steps ask a question under **Before you run**. Write your answer down, then run the cell.
- Under each cell, an **Expected** line or a collapsed **Answer** tells you what you should see.

**If you fall behind, or Colab restarts:** run the Setup cells again. From Part 2 on, each part starts with a checkpoint cell that rebuilds the database as it stands at that point.

**Time budget:** Opening and setup ~10 min | Part 1 ~15 min | Part 2 ~20 min | Part 3 ~30 min | Break 30 min | Part 4 ~20 min | Part 5 ~20 min | Part 6 ~20 min | Part 7 ~15 min | **Total 3 h, including the break**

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
from sqlalchemy import create_engine

# Python's own connection to the MySQL database that %%sql uses (Part 1)
engine = create_engine("mysql+pymysql://rideuser:ridepass@localhost/ridelink")

# Python's own connection to the MongoDB database that %%mongodb uses (Parts 2-7)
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
    print(f"Checkpoint: start of Part {part}")
    for name in sorted(db.list_collection_names()):
        print(f"  {name}: {db[name].count_documents({})} documents")

# RideLink's data, from resources/ridelink/seed-data.js in the course repository.
# RIDES are Sarah's rides, which Part 3 inserts; DESIGN_B is the seed's Design B.
''' + helpers_data() + '''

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
<p class="note">Open <b>06-code-along-document-modelling.ipynb</b> in Colab now and run the four Setup cells. Installing MySQL and MongoDB takes two or three minutes.</p>
<div class="cards">
<div class="card">{run("1.2")}<h3>Follow the numbers</h3><p class="body">A step marked 1.2 on a slide is the cell headed ▶ 1.2 in the notebook. The notebook runs top to bottom, in slide order.</p></div>
<div class="card">{ASK}<h3>Answer, then run</h3><p class="body">Some steps ask a question first. Write your answer down, then run the cell and compare.</p></div>
<div class="card">{CHECKPOINT}<h3>Fell behind?</h3><p class="body">From Part 2 on, each part starts with a checkpoint cell that rebuilds the database as it stands at that point.</p></div>
</div>'''
    return slide("how", eyebrow="Before we start", title="Today you code along in Colab", body=body, notes="""
Give them two minutes to start the installs. Setup cell 1 prints “MySQL is ready!” and cell 2 prints “MongoDB ready!”. Part 1 uses only MySQL, the same %%sql setup as in Topics 4 and 5.""")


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
