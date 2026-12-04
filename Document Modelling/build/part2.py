"""Part 2 — Why keep the profile in a document store? The profile as one MongoDB document."""
from kit import (CELLS, SECTIONS, slide_fn, md, code, check, block, step, expect, answer,
                 panel_code, panel_out, panel_docs, turn, run, ASK, CHECKPOINT, slide, esc, recap,
                 blank_code, fill_answer, panel_answer, FILL)
from seed import role_table

SECTIONS["s2"] = {"description": "Part 2: the profile as one MongoDB document: one read, its own fields, "
                                 "no migration, one update",
                  "start": "p2-title"}

# 2.5: two changes to Sarah's document in one update; the students fill in the two operators
ATOMIC = r'''
%%mongodb
db.users.updateOne(
  {"userId": "passenger-1001"},
  {"$push": {"savedPlaces": {"label": "Gym", "address": "10 Bayfront Ave"}},
   "$inc": {"rewardPoints": 50}}
)
db.users.findOne({"userId": "passenger-1001"},
  {"_id": 0, "savedPlaces.label": 1, "rewardPoints": 1})
'''
ATOMIC_BLANKS = ATOMIC.replace('{"$push":', '{"___":').replace('"$inc":', '"___":')
assert ATOMIC_BLANKS.count("___") == 2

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

## Part 2 — Why keep the profile in a document store? (~17 min)

From here on, RideLink's profiles live in MongoDB: one **document** per user, in the `users` collection, in the shape the app reads it. The first steps ask Part 1's questions again: what does Sarah's home screen get back, what happens to Rani, and what does a new feature cost?
'''),
    block("2.1", "2.3", "One document per profile"),
    step("2.1", "Load RideLink's users (Part 2 checkpoint)",
         body="`checkpoint(2)`, from the Helpers cell, loads RideLink's 7 users (3 passengers, 2 drivers and 2 merchants) "
              "into `users`, and its 4 subscription plans into `plans`. It is also Part 2's checkpoint: "
              "run it again whenever you want to start Part 2 afresh. `role_fields()` then lists the fields "
              "that only one role's documents have. "
              "If your Colab restarted, run the Setup cells first. After the checkpoint, run this part's cells in order up to where the class is."),
    code("checkpoint(2)\nrole_fields()", label="2.1"),
    expect("`Checkpoint: start of Part 2`, then `plans: 4 documents` and `users: 7 documents`. Then the fields "
           "that only one role's documents have: a passenger's `savedPlaces`, a driver's `vehicle`, a merchant's "
           "`menu`, and more. Each document has the fields of its role, with no empty columns for the others."),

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

    block("2.4", "2.5", "Changing the profile"),
    step("2.4", "Add wheelchair access again",
         body="Part 1's feature, again: record that Rani needs a wheelchair-accessible car. The first statement adds an `accessibility` "
              "object to Rani's document with `$set`. The second is the promotions team's read: the name and points of every passenger. "
              "(A `%%mongodb` cell runs its statements in order and prints each result.)",
         ask="In 1.6, the new column broke the promotions job. What happens to the promotions team's read this time?"),
    code(r'''
%%mongodb
db.users.updateOne({"userId": "passenger-1003"},
  {"$set": {"accessibility": {"wheelchair": true}}})
db.users.find({"role": "passenger"}, {"_id": 0, "displayName": 1, "rewardPoints": 1})
''', label="2.4"),
    answer("**Nothing changes for it.** `Matched: 1, Modified: 1`: the update changed Rani's document alone. "
           "There was no migration, and no other document gained a field. The promotions read names the two fields it uses, "
           "so a new field in some documents does not affect it. "
           "(A SQL query that named its columns would also have survived 1.6's new column. What broke there was `SELECT *` "
           "read by position. What the document store removes is the migration.)\n\n"
           "The catch, for Part 4: nothing in the database records that the promotions team reads `rewardPoints`. "
           "If the profile team renamed it, this read would still run, and return names without points.\n\n"
           "(Run the cell again and you get `Matched: 1, Modified: 0`: Rani already has that value.)"),

    step("2.5", "Save a place and add points in one update",
         body="Sarah saves her gym as a place, and RideLink gives her 50 reward points for it. One `updateOne` makes "
              "both changes; then `findOne` reads them back.",
         task="the two update operators. `$set` sets a field to a value (2.4 used it), `$push` adds an item to a "
              "list, and `$inc` adds to a number."),
    blank_code(ATOMIC_BLANKS, label="2.5", answers=["$push", "$inc"], done=ATOMIC),
    fill_answer("2.5", ATOMIC_BLANKS, "mongo",
                "`savedPlaces` is a list, so `$push` adds the gym to it. `rewardPoints` is a number, so `$inc` adds "
                "50 to it. `$set` would replace each value instead."),
    expect("`Matched: 1, Modified: 1`, then Sarah's 3 saved places (`Home`, `Office`, `Gym`) and `2890` points. "
           "Something else, or a second `Gym` because the cell ran twice? Run 2.1 to start Part 2 again."),
    md(r'''
Both changes are to one document, so MongoDB applies them together: no reader ever sees the gym without the points. In tables, this is an `INSERT` into `SavedPlaces` and an `UPDATE` of `Users`, and only a transaction makes the pair all-or-nothing.

### Last week's claim, tested

Last week's code-along ended on a claim you will often read: MongoDB has "not-so-great support for joins (or complex queries) or transactions".

- **MongoDB does have multi-document transactions:** since version 4.0 on replica sets, and since 4.2 on sharded clusters. They cost more than single-document writes, and the server in this notebook, one standalone `mongod`, cannot run them at all.
- **Most profile updates need none.** 2.5 changed one document, all at once. Keeping each user's profile in one document is what makes that possible.
- **Relational databases store JSON too:** MySQL has a `JSON` column type and PostgreSQL has `jsonb`. The choice is about the shape of the reads and writes more than about the product.

Money moving between accounts (payment settlement) changes several records that must stay consistent with each other. That stays in a relational database; the close comes back to it.

### What Part 2 showed

- **One read, in the app's shape.** Sarah's home screen came back as one document, with nothing to rebuild.
- **Empty, not missing.** Rani's empty `savedPlaces` list is part of her document, so no join can lose her.
- **Each document has its own fields.** Passengers, drivers and merchants share one collection, each document with the fields of its role, and no NULL columns (2.1).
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
<p class="eyebrow">Part 2 · 17 min</p>
<h1>Why keep the profile in a document store?</h1>
<p class="lede">One document per user, in the shape the app reads it</p>
''' + recap("Part 1 showed", "In tables, the profile comes back as rows, a join can drop a user without an error, "
                                 "every reader rebuilds the profile, and one new column broke another team’s job.")
    return slide("p2-title", body=body, cls="opener", notes="""
Recap Part 1 in a sentence, then ask which of the four a document store fixes. It fixes the first three for the profile. The fourth comes back in Part 4 in a new form: with no schema in the database, nothing even fails loudly.

From here on, MongoDB. Anyone whose MongoDB install was slow should have it now; 2.1 loads all the data they need.""")


@slide_fn
def p2_load(C, O):
    # 2.1 prints the checkpoint's counts, then each role's own fields: the table's last column
    lines = O["2.1"].split("\n")
    cut = lines.index("Fields only one role has:")
    printed = dict(line.strip().split(": ", 1) for line in lines[cut + 1:])
    rows = []
    for role, names, own in role_table():
        assert printed[role] == ", ".join(own), (role, printed[role])
        fields = ", ".join(own[:4]) + (", …" if len(own) > 4 else "")
        rows.append(f"<tr><td>{esc(role)}</td><td>{esc(', '.join(names))}</td><td>{esc(fields)}</td></tr>")
    counts = "\n".join(lines[:cut])
    body = f'''
<div class="cols">
{panel_code(C["2.1"], lang="py", cls="w-small")}
{panel_out(counts, cls="grow")}
</div>
<table class="t">
<tr class="thead"><th style="width:15%">Role</th><th style="width:38%">Users</th><th style="width:47%">Fields only this role has</th></tr>
{"".join(rows)}
</table>'''
    return slide("p2-load", eyebrow=P2, tags=[CHECKPOINT, turn("2.1", "2.3"), run("2.1")],
                 title="RideLink’s users: three roles in one collection", body=body, notes="""
Your turn: 2.1 to 2.3, about five minutes. Run 2.1, then stop at 2.2’s question. 2.1 is also Part 2’s checkpoint, and its role_fields() prints the table’s last column: each role’s documents have fields that the other roles’ documents do not. In tables, that is one table per role, or one wide table full of NULLs.

Fields differ within a role too: Ahmad drives passengers, so his document has a vehicle; Priya delivers food on a scooter, so hers has a bike. The matching team has to know that a driver has one or the other, and nothing in the database says so. Part 4 comes back to that.""")


@slide_fn
def p2_read(C, O):
    body = f'''
{panel_code(C["2.2"], lang="mongo")}
<div class="cols">
{panel_docs(O["2.2"], width=60, cls="fragment", label="2.2 · Sarah")}
{panel_docs(O["2.3"], width=60, cls="fragment grow", label="2.3 · Rani, the same read")}
</div>
<p class="note good fragment">In Part 1: 4 rows for Sarah, and none for Rani. Here: one document each, in the shape the app reads.</p>'''
    return slide("p2-read", eyebrow=P2, tags=[run("2.2"), run("2.3"), ASK],
                 title="What will one read return for Sarah, and for Rani?", body=body, notes="""
Remind them that 1.2’s join returned 4 rows for Sarah and 1.3’s none for Rani, then ask for answers. The projection plays the part of the SELECT list. The slides print documents compactly; Colab prints the same document with one field per line.

Rani comes back whole, with an empty list for her places: there is no second table for her to be missing from. Point out that a service would send the app exactly this JSON: the document is the resource.""")


@slide_fn
def p2_wheelchair(C, O):
    body = f'''
{panel_code(C["2.4"], lang="mongo")}
<div class="cols">
{panel_docs(O["2.4"], width=56, cls="fragment")}
<div class="grow stack">
<p class="note good fragment">Nothing breaks. Only Rani’s document changed, with no migration.</p>
<p class="note fragment">Fair to SQL: 1.6 broke SELECT *, read by position. A query that named its columns would have survived it too, as this read names the fields it uses.</p>
<p class="note warn fragment">But nothing records that the promotions team reads rewardPoints. Part 4 comes back to that.</p>
</div>
</div>'''
    return slide("p2-wheelchair", eyebrow=P2, tags=[turn("2.4", "2.5"), run("2.4"), ASK],
                 title="Wheelchair access again: what breaks this time?", body=body, notes="""
Ask the title’s question before anyone runs 2.4. Then your turn: 2.4 and 2.5, about six minutes; 2.5 has two blanks to fill in. In 2.4, the first statement adds Rani’s need to her document; the second is the promotions team’s read. Be fair to SQL: a query that named its columns would also have survived 1.6; what broke was SELECT * read by position. What the document store removes is the migration. Then plant Part 4: nothing records that the promotions team reads rewardPoints. Rename it, and this read still runs, returning names without points.""")


@slide_fn
def p2_atomic(C, O):
    body = f'''
<p class="lede">Sarah saves her gym as a place, and RideLink gives her 50 reward points for it.</p>
<div class="cols">
{panel_code(C["2.5"], lang="mongo")}
<div class="grow stack">
{panel_answer([("$push", "adds the gym to a list"),
               ("$inc", "adds 50 to a number")])}
{panel_docs(O["2.5"], width=44, cls="fragment")}
</div>
</div>'''
    return slide("p2-atomic", eyebrow=P2, tags=[FILL, run("2.5")],
                 title="Sarah’s gym and 50 points: one update, one document", body=body, notes="""
Fill in the blanks: about two minutes. The step lists three operators: $set sets a value, $push adds to a list, $inc adds to a number. savedPlaces is a list and rewardPoints a number. Reveal the answer, then the output. Anyone who used $set has overwritten Sarah’s places or points, and anyone who ran 2.5 twice has given Sarah a second Gym: either way, running 2.1 resets Part 2.

A write to one document is atomic in MongoDB, however many fields it changes: no reader ever sees the gym without the points.""")


@slide_fn
def p2_corrected(C, O):
    body = '''
<div class="cols">
<div class="card quote">
<p class="label">Last week’s claim</p>
<p class="quote-text">“Not-so-great support for joins (or complex queries) or transactions”</p>
</div>
<div class="grow stack">
<p class="note fragment">Joins: 2.2 read Sarah’s home screen from one document, with no join. In tables, 1.2 needed two.</p>
<p class="note fragment">One update to one document is all or nothing. In tables, 2.5 is an INSERT and an UPDATE, and needs a transaction.</p>
<p class="note fragment">MongoDB has multi-document transactions too (since 4.0), but most profile updates need none. Settlement stays relational: see the close.</p>
</div>
</div>'''
    return slide("p2-corrected", eyebrow=P2, title="Last week’s claim, tested", body=body, notes="""
Answer the question from the start of the lecture. Joins first: the profile is one document, so the home screen needs none. The line was about transactions in general; the design answer is to make the common operation touch one document, and to keep data whose operations span many records somewhere built for that. Multi-document transactions need a replica set (4.0) or a sharded cluster (4.2); on our standalone Colab server, starting one fails with “Transaction numbers are only allowed on a replica set member or mongos”. Relational databases store JSON too: MySQL has a JSON column type, PostgreSQL has jsonb.""")
