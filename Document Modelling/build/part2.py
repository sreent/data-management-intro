"""Part 2 — Why keep the profile in a document store? The profile as one MongoDB document."""
from kit import (CELLS, SECTIONS, slide_fn, md, code, check, block, step, expect, answer,
                 panel_code, panel_out, panel_docs, turn, run, ASK, CHECKPOINT, slide, esc)
from seed import role_table

SECTIONS["s2"] = {"description": "Part 2: the profile as one MongoDB document: one read, its own fields, "
                                 "no migration, one update",
                  "start": "p2-title"}

# The home screen's read: the same fields as 1.2's SELECT, from one document
HOME_SCREEN = '''
%%mongodb
db.users.findOne(
  {{"userId": "{user}"}},
  {{"_id": 0, "displayName": 1,
   "savedPlaces.label": 1, "paymentMethods.type": 1}}
)
'''

CELLS.extend([
    md(r'''
---

## Part 2 — Why keep the profile in a document store? (~20 min)

From here on, RideLink's profiles live in MongoDB: one **document** per user, in the `users` collection, in the shape the app reads it. The first steps ask Part 1's questions again: what does Sarah's home screen get back, what happens to Rani, and what does a new feature cost?
'''),
    block("2.1", "2.4", "One document per profile"),
    step("2.1", "Load RideLink's users (Part 2 checkpoint)",
         body="`checkpoint(2)`, from the Helpers cell, loads RideLink's 7 users (3 passengers, 2 drivers and 2 merchants) "
              "into `users`, and its 4 subscription plans into `plans`. It is also Part 2's checkpoint: "
              "run it again whenever you want to start Part 2 afresh."),
    code("checkpoint(2)", label="2.1"),
    expect("`Checkpoint: start of Part 2`, then `plans: 4 documents` and `users: 7 documents`."),

    step("2.2", "Load Sarah's home screen with one read",
         body="The home screen needs the same fields as in 1.2: Sarah's display name, her saved places and her payment methods. "
              "The second argument of `findOne` is a **projection**: the fields to return. "
              "`\"savedPlaces.label\": 1` returns only the `label` of each saved place.",
         ask="In 1.2, the join returned 4 rows for Sarah. What will this `findOne` return?"),
    code(HOME_SCREEN.format(user="passenger-1001"), label="2.2"),
    answer("**One document**, already in the shape the home screen reads: Sarah's name once, and her saved places "
           "and payment methods as two lists. Nothing is repeated, so there is nothing to remove and nothing to rebuild. "
           "A service would send the app this same JSON for Sarah's profile: the document is the resource."),

    step("2.3", "Run the same read for Rani",
         body="In 1.3, the inner join returned no rows for Rani."),
    code(HOME_SCREEN.format(user="passenger-1003"), label="2.3"),
    expect("Rani's document, with `\"savedPlaces\": []`. Having no saved places is an empty list inside her document, "
           "not a missing row, so there is nothing for a join to lose."),

    step("2.4", "Compare the two drivers",
         body="The ride-matching team reads drivers. This `find` returns every driver, with their name, their driver type, "
              "and what they drive."),
    code(r'''
%%mongodb
db.users.find(
  {"role": "driver"},
  {"_id": 0, "displayName": 1, "driverType": 1,
   "vehicle.model": 1, "bike.type": 1}
)
''', label="2.4"),
    expect("Two documents with different fields. Ahmad drives passengers in a car, so his document has a `vehicle`; "
           "Priya delivers food on an electric scooter, so hers has a `bike`. Each document carries its own fields, "
           "and a field that does not apply is simply absent. In a table, every driver row would have columns for both, "
           "and half of them would be NULL. The matching team has to know that a driver has either a `vehicle` "
           "or a `bike`. Nothing in the database says so; Part 4 comes back to that."),

    block("2.5", "2.6", "Changing the profile"),
    step("2.5", "Add wheelchair access again",
         body="Part 1's feature, again: record that Rani needs a wheelchair-accessible car. The first statement adds an `accessibility` "
              "object to Rani's document with `$set`. The second is the promotions team's read: the name and points of every passenger. "
              "(A `%%mongodb` cell runs its statements in order and prints each result.)",
         ask="In 1.7, the new column broke the promotions job. What happens to the promotions team's read this time?"),
    code(r'''
%%mongodb
db.users.updateOne({"userId": "passenger-1003"},
  {"$set": {"accessibility": {"wheelchair": true}}})
db.users.find({"role": "passenger"}, {"_id": 0, "displayName": 1, "rewardPoints": 1})
''', label="2.5"),
    answer("**Nothing changes for it.** `Matched: 1, Modified: 1`: the update changed Rani's document alone. "
           "There was no migration, and no other document gained a field. The promotions read names the two fields it uses, "
           "so a new field in some documents does not affect it. "
           "(A SQL query that named its columns would also have survived 1.7's new column. What broke there was `SELECT *` "
           "read by position. What the document store removes is the migration.)\n\n"
           "The catch, for Part 4: nothing in the database records that the promotions team reads `rewardPoints`. "
           "If the profile team renamed it, this read would still run, and return names without points.\n\n"
           "(Run the cell again and you get `Matched: 1, Modified: 0`: Rani already has that value.)"),

    step("2.6", "Save a place and add points in one update",
         body="Sarah saves her gym as a place, and RideLink gives her 50 reward points for it. One `updateOne` makes both changes: "
              "`$push` adds an item to the `savedPlaces` list and `$inc` adds 50 to `rewardPoints`. Then `findOne` reads them back."),
    code(r'''
%%mongodb
db.users.updateOne(
  {"userId": "passenger-1001"},
  {"$push": {"savedPlaces": {"label": "Gym", "address": "10 Bayfront Ave"}},
   "$inc": {"rewardPoints": 50}}
)
db.users.findOne({"userId": "passenger-1001"},
  {"_id": 0, "savedPlaces.label": 1, "rewardPoints": 1})
''', label="2.6"),
    expect("`Matched: 1, Modified: 1`, then Sarah's 3 saved places (`Home`, `Office`, `Gym`) and `2890` points. "
           "If you run it twice, Sarah gets a second `Gym` and 2940 points: run 2.1 to start Part 2 again."),
    md(r'''
Both changes are to one document, so MongoDB applies them together: no reader ever sees the gym without the points. In tables, this is an `INSERT` into `SavedPlaces` and an `UPDATE` of `Users`, and only a transaction makes the pair all-or-nothing.

### Last week's slide, corrected

Last week's slide said MongoDB has "not-so-great support for joins (or complex queries) or transactions".

- **MongoDB does have multi-document transactions:** since version 4.0 on replica sets, and since 4.2 on sharded clusters. They cost more than single-document writes, and the server in this notebook, one standalone `mongod`, cannot run them at all.
- **Most profile updates need none.** 2.6 changed one document, all at once. Keeping each user's profile in one document is what makes that possible.
- **Relational databases store JSON too:** MySQL has a `JSON` column type and PostgreSQL has `jsonb`. The choice is about the shape of the reads and writes more than about the product.

Money moving between accounts (payment settlement) changes several records that must stay consistent with each other. That stays in a relational database; Part 7 comes back to it.

### What Part 2 showed

- **One read, in the app's shape.** Sarah's home screen came back as one document, with nothing to rebuild.
- **Empty, not missing.** Rani's empty `savedPlaces` list is part of her document, so no join can lose her.
- **Each document has its own fields.** Ahmad's has a `vehicle` and Priya's a `bike`, in one collection, with no NULL columns.
- **No migration.** Rani's wheelchair need went into her document alone, and the promotions read did not notice.
- **One update, one document.** Sarah's new place and her points changed together, with no transaction.

The catch, which Part 4 takes up: nothing in the database records which fields each team reads. Part 3 asks first what belongs inside the profile document, and what should be a document of its own.
'''),
    check(r'''
_built = {name: list(db[name].find({}, {"_id": 0})) for name in sorted(db.list_collection_names())}
checkpoint(3)
_rebuilt = {name: list(db[name].find({}, {"_id": 0})) for name in _built}
print("checkpoint(3) rebuilds the end of Part 2:", repr(_built) == repr(_rebuilt))
''', label="check-3"),
])

P2 = "Part 2 · Document store"


@slide_fn
def p2_title(C, O):
    body = '''
<p class="eyebrow">Part 2 · 20 min</p>
<h1>Why keep the profile in a document store?</h1>
<p class="lede">One document per user, in the shape the app reads it</p>'''
    return slide("p2-title", body=body, cls="opener", footer=False, notes="""
From here on, MongoDB. Anyone whose MongoDB install was slow should have it now; 2.1 loads all the data they need.""")


@slide_fn
def p2_load(C, O):
    rows = []
    for role, names, own in role_table():
        fields = ", ".join(own[:4]) + (", …" if len(own) > 4 else "")
        rows.append(f"<tr><td>{esc(role)}</td><td>{esc(', '.join(names))}</td><td>{esc(fields)}</td></tr>")
    body = f'''
<div class="cols">
{panel_code(C["2.1"], lang="py", cls="w-small")}
{panel_out(O["2.1"], cls="grow")}
</div>
<table class="t">
<tr class="thead"><th style="width:15%">Role</th><th style="width:38%">Users</th><th style="width:47%">Fields only this role has</th></tr>
{"".join(rows)}
</table>'''
    return slide("p2-load", eyebrow=P2, tags=[CHECKPOINT, turn("2.1", "2.4"), run("2.1")],
                 title="RideLink’s users: three roles in one collection", body=body, notes="""
Your turn: 2.1 to 2.4, about six minutes. 2.1 is also Part 2’s checkpoint. The table comes from the same data: each role’s documents have fields that the other roles’ documents do not. In tables, that is one table per role, or one wide table full of NULLs.""")


@slide_fn
def p2_sarah(C, O):
    body = f'''
<div class="cols">
{panel_code(C["2.2"], lang="mongo", cls="grow")}
{panel_docs(O["2.2"], width=44, cls="fragment")}
</div>
<p class="note fragment">In 1.2 the join returned 4 rows. Here: one document, in the shape the home screen reads.</p>'''
    return slide("p2-sarah", eyebrow=P2, tags=[run("2.2"), ASK],
                 title="What will one read return for Sarah?", body=body, notes="""
Remind them that 1.2’s join returned 4 rows for Sarah, then ask for answers. The projection plays the part of the SELECT list. The slides print documents compactly; Colab prints the same document with one field per line. Point out that a service would send the app exactly this JSON: the document is the resource.""")


@slide_fn
def p2_rani(C, O):
    body = f'''
<div class="cols">
{panel_code(C["2.3"], lang="mongo", cls="grow")}
{panel_docs(O["2.3"], width=44)}
</div>
<p class="note good">In 1.3 the join returned no rows. Here: all of Rani, with an empty list for her places.</p>'''
    return slide("p2-rani", eyebrow=P2, tags=[run("2.3")],
                 title="The same read for Rani: all of her, with an empty list", body=body, notes="""
In 1.3 the inner join returned no rows for her. The quiet failure from Part 1 cannot happen here: there is no second table for her to be missing from. Keep it brisk: run, look, move on.""")


@slide_fn
def p2_drivers(C, O):
    body = f'''
<div class="cols">
{panel_code(C["2.4"], lang="mongo", cls="grow")}
{panel_docs(O["2.4"], width=50)}
</div>
<p class="note">Ahmad has a vehicle and Priya a bike. A table would give every driver both, half of them NULL.</p>'''
    return slide("p2-drivers", eyebrow=P2, tags=[run("2.4")],
                 title="Two drivers, one collection, different fields", body=body, notes="""
Each document carries its own field names; that is what schema-on-read means. The cost comes later: the matching team must know that a driver has either a vehicle or a bike, and nothing in the database says so. Part 4.""")


@slide_fn
def p2_wheelchair(C, O):
    body = f'''
{panel_code(C["2.5"], lang="mongo")}
<div class="cols">
{panel_docs(O["2.5"], width=56, cls="fragment")}
<div class="grow stack">
<p class="note good fragment">Nothing breaks. Only Rani’s document changed, with no migration, and the promotions read names the fields it uses.</p>
<p class="note warn fragment">But nothing records that the promotions team reads rewardPoints. Part 4 comes back to that.</p>
</div>
</div>'''
    return slide("p2-wheelchair", eyebrow=P2, tags=[turn("2.5", "2.6"), run("2.5"), ASK],
                 title="Wheelchair access again: what breaks this time?", body=body, notes="""
Your turn: 2.5 and 2.6, about four minutes. The first statement adds Rani’s need to her document; the second is the promotions team’s read. Be fair to SQL: a query that named its columns would also have survived 1.7; what broke was SELECT * read by position. What the document store removes is the migration. Then plant Part 4: nothing records that the promotions team reads rewardPoints. Rename it, and this read still runs, returning names without points.""")


@slide_fn
def p2_atomic(C, O):
    body = f'''
<p class="lede">Sarah saves her gym, and RideLink gives her 50 points for it.</p>
<div class="cols">
{panel_code(C["2.6"], lang="mongo", cls="grow")}
{panel_docs(O["2.6"], width=44)}
</div>
<p class="note">Both changes are to one document, so MongoDB applies them together. In tables, this is an INSERT and an UPDATE, and only a transaction makes the pair all-or-nothing.</p>'''
    return slide("p2-atomic", eyebrow=P2, tags=[run("2.6")],
                 title="One update, one document: all of it or none of it", body=body, notes="""
$push adds to a list; $inc adds to a number. A write to one document is atomic in MongoDB, however many fields it changes. If anyone runs it twice, Sarah gets a second Gym: 2.1 resets Part 2.""")


@slide_fn
def p2_transactions(C, O):
    body = '''
<div class="cols">
<div class="card quote">
<p class="label">Last week’s slide</p>
<p class="quote-text">“Not-so-great support for joins (or complex queries) or transactions”</p>
</div>
<div class="grow stack">
<ul class="list">
<li>MongoDB has had multi-document transactions since version 4.0 on replica sets, and since 4.2 on sharded clusters.</li>
<li>They cost more than single-document writes, and our Colab server, one standalone mongod, cannot run them.</li>
<li>Most profile updates need none: 2.6 changed one document, all at once.</li>
<li>Relational databases store JSON too: MySQL has a JSON column type, PostgreSQL has jsonb.</li>
</ul>
</div>
</div>
<p class="note">Payment settlement moves money between accounts: several records that must change together. That stays relational (Part 7).</p>'''
    return slide("p2-transactions", eyebrow=P2, title="Last week’s slide, corrected", body=body, notes="""
Answer the question from the start of the lecture. The line was about transactions in general; the design answer is to make the common operation touch one document, and to keep data whose operations span many records somewhere built for that. On a standalone server, starting a transaction fails with “Transaction numbers are only allowed on a replica set member or mongos”.""")


@slide_fn
def p2_summary(C, O):
    body = '''
<div class="cards">
<div class="card"><h3>One read</h3><p class="body">Sarah’s profile came back as one document, in the app’s shape.</p></div>
<div class="card"><h3>Empty, not missing</h3><p class="body">Rani’s empty list is part of her document.</p></div>
<div class="card"><h3>Its own fields</h3><p class="body">Ahmad has a vehicle, Priya a bike, in one collection.</p></div>
<div class="card"><h3>No migration</h3><p class="body">Rani’s new field went into her document alone.</p></div>
<div class="card"><h3>One update</h3><p class="body">Sarah’s place and points changed together.</p></div>
</div>
<p class="note">The catch, for Part 4: nothing records which fields each team reads. First, Part 3: what belongs inside the profile?</p>'''
    return slide("p2-summary", eyebrow=P2, title="What Part 2 showed", body=body, notes="""
Compare with Part 1’s four points: rows, quiet gaps, rebuilding, and changes reaching every reader. The document store fixed the first three for the profile. The fourth is still there, in a quieter form.""")
