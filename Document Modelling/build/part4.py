"""Part 4 — How do we change the profile without breaking its readers? The contract, and a rename in three steps."""
import json
import re

from kit import (CELLS, SECTIONS, slide_fn, md, code, check, block, step, expect, answer,
                 panel_code, panel_out, panel_docs, turn, run, ASK, CHECKPOINT, slide, esc, recap, excerpt, compact,
                 blank_code, fill_answer, panel_answer, FILL)
from seed import DANIEL, USERS

SECTIONS["s4"] = {"description": "Part 4: what the profile’s readers rely on, the contract that writes it down, "
                                 "which changes are safe, and a rename in three steps",
                  "start": "p4-title"}

# 4.2 to 4.4: the rides team's query, and Daniel's sign-up (seed-data.md, Walkthrough 6)
MATCH = '''db.users.find({"vehicle.vehicleType": "standard",
               "preferences.preferredZones": "central"},
              {"_id": 0, "displayName": 1})'''
# 4.2's blanks: the two paths (4.3, 4.7 and 4.8 reuse MATCH as it is)
MATCH_BLANKS = MATCH.replace('"vehicle.vehicleType"', '"___"').replace('"preferences.preferredZones"', '"___"')
assert MATCH_BLANKS.count("___") == 2

# Ahmad's profile, in part, from the seed: where 4.2's two fields are
_AHMAD = next(u for u in USERS if u["userId"] == "driver-5582")
_v, _p, _j = _AHMAD["vehicle"], _AHMAD["preferences"], lambda x: json.dumps(x, ensure_ascii=False)
AHMAD_PART = (
    f'{{"displayName": {_j(_AHMAD["displayName"])}, "role": {_j(_AHMAD["role"])},\n'
    f' "vehicle": {{"make": {_j(_v["make"])}, "model": {_j(_v["model"])}, ..., "vehicleType": {_j(_v["vehicleType"])}}},\n'
    f' "preferences": {{"maxDistance": {_j(_p["maxDistance"])}, "preferredZones": {_j(_p["preferredZones"])}, ...}},\n'
    f' ...}}')

SIGN_UP = '''db.users.insertMany([
  {"userId": "driver-5584", "displayName": "Daniel Koh",
   "role": "driver", "driverType": "grabcar",
   "vehicle": {"make": "Honda", "model": "Jazz", "year": 2021,
               "plateNumber": "SKA4321B", "vehicleType": "standard"},
   "preferences": {"maxDistance": 15,
                   "serviceAreas": ["central", "north"],
                   "autoAccept": true}}
])'''
# the cell inserts seed.DANIEL, field for field and in the same order, so checkpoint(5) can replay it
assert json.dumps(json.loads(SIGN_UP[len("db.users.insertMany("):-1])) == json.dumps([DANIEL])

COMPARE = '''
%%mongodb
db.users.find({"driverType": "grabcar"}, {"_id": 0, "displayName": 1, "preferences": 1})
'''

# What a contract pins down: the notebook's table and slide p4-pins (facts from resources/ridelink/schema.md)
PINS = [
    ("Names and nesting", "`preferences.preferredZones`, not `serviceAreas`"),
    ("Types", "`rewardPoints` is an integer; `preferredZones` is a list of strings"),
    ("Allowed values", "zones: `central`, `east`, `west`, `north`, `northeast`; `driverType`: `grabcar` or `grabfood`"),
    ("Required or optional", "`vehicle` for GrabCar drivers only; `bike` for GrabFood drivers only"),
    ("Limits", "at most 5 preferred zones; at most 10 saved places"),
    ("Who reads it", "the rides team: vehicle and zones; the home screen and promotions: `rewardPoints`"),
]

# Each interface style's contract language: the notebook's table, and the notes of slide p4-pins
LANGUAGES = [
    ("An HTTP API with JSON bodies", "OpenAPI, which describes the bodies with JSON Schema"),
    ("GraphQL", "The GraphQL schema"),
    ("gRPC", "Protocol Buffers (`.proto` files)"),
    ("Events on a message broker", "Avro, Protobuf or JSON Schema, kept in a schema registry"),
    ("XML documents", "XSD (Topic 7)"),
    ("A MongoDB collection", "A `$jsonSchema` validator (Part 5)"),
]

HYRUM = ("With a sufficient number of users of an API, it does not matter what you promise in the contract: "
         "all observable behaviors of your system will be depended on by somebody.")

# Which changes are safe: the notebook's table and slide p4-sort. The last column names the reader
# that the change breaks.
CHANGES = [
    ("Add a field", "`accessibility`, in Part 2", "reads every field, like Part 1's `SELECT *` job"),
    ("Add a value", "a new role, `corporate_admin` (the 06 lab)", "expects a fixed list of values"),
    ("Rename a field", "`preferredZones` to `serviceAreas`", "still reads the old name, like the rides team in 4.3"),
    ("Change a type", "`order_total` saved as text, `\"129.98\"`", "compares it with numbers, like last week's `$gt` query"),
    ("Remove a field", "`preferredZones`, in 4.8", "still reads it"),
]

# 4.5 to 4.8: preferredZones becomes serviceAreas in three steps (seed-data.md, Walkthrough 7).
# opening.checkpoint(5) replays the same statements with PyMongo.
EXPAND = '''
%%mongodb
db.users.updateMany(
  {"preferences.preferredZones": {"$exists": true}},
  [{"$set": {
      "preferences.serviceAreas": "$preferences.preferredZones",
      "schemaVersion": 2}}])
db.users.updateMany(
  {"preferences.serviceAreas": {"$exists": true},
   "preferences.preferredZones": {"$exists": false}},
  [{"$set": {
      "preferences.preferredZones": "$preferences.serviceAreas",
      "schemaVersion": 2}}])
'''

LOOK = '''
%%mongodb
db.users.findOne({"userId": "driver-5584"},
                 {"_id": 0, "preferences": 1,
                  "schemaVersion": 1})
'''

NEW_MATCH = MATCH.replace("preferredZones", "serviceAreas")
assert NEW_MATCH != MATCH

CONTRACT = '''db.users.updateMany(
  {"schemaVersion": 2},
  {"$unset": {"preferences.preferredZones": ""}})'''

STEPS = [
    ("1. Expand", "Every profile carries both names, and new sign-ups write both. "
                  "`schemaVersion` 2 marks the profiles that have the new name.", "Nobody"),
    ("2. Readers switch", "Each team moves to `serviceAreas` when it is ready.", "Nobody"),
    ("3. Remove the old name", "`preferredZones` is removed, from version 2 profiles only.",
     "Only a reader that never switched"),
]


def _table(head, rows):
    return ("| " + " | ".join(head) + " |\n|" + "---|" * len(head) + "\n"
            + "\n".join("| " + " | ".join(row) + " |" for row in rows))


def _plain(text):
    """A notebook cell's text for a slide: no Markdown backticks, curly apostrophes, and
    "schemaVersion 2" kept on one line."""
    return esc(text.replace("`", "").replace("'", "’")).replace("schemaVersion 2", "schemaVersion&#160;2")


def _results(text):
    """A cell's output cut after each query's closing line, "(2 documents)" or "(no results)".
    The words and values are the run's own."""
    chunks, current = [], []
    for line in text.split("\n"):
        current.append(line)
        if re.fullmatch(r"\((\d+ documents?|no results)\)", line):
            chunks.append("\n".join(current))
            current = []
    if current:
        chunks.append("\n".join(current))
    return chunks


CELLS.extend([
    md(r'''
---

## Part 4 — How do we change the profile without breaking its readers? (~27 min)

Every team that reads the profile relies on its shape: the field names, what is nested where, and the type of each value. MongoDB checks none of it. This part runs the rides team's query on the drivers' profiles, writes down what the readers rely on, the **contract**, and then makes the change the profile team wants without breaking any reader.
'''),
    block("4.1", "4.4", "The rides team's query"),
    step("4.1", "Rebuild the database (Part 4 checkpoint)",
         body="`checkpoint(4)` rebuilds RideLink's data as it stands at the end of Part 3. Everyone runs this one: "
              "it also catches up anyone whose Colab reset during the break. If yours did, run the Setup cells "
              "first. After the checkpoint, run this part's cells in order up to where the class is."),
    code("checkpoint(4)", label="4.1"),
    expect("`Checkpoint: start of Part 4`, then `plans: 4 documents`, `rides: 5 documents` and `users: 7 documents`."),

    step("4.2", "Run the rides team's matching query",
         body="To offer a ride in the central zone that needs a standard car, the rides team asks the profile for "
              "drivers who have a standard car and work in the central zone. Ahmad's profile, in part:\n\n"
              "```\n" + AHMAD_PART + "\n```",
         task="the path to each of the two fields, in dot notation: the outer field, a dot, then the field inside "
              "it, as in last week's `\"payment.method\"`."),
    blank_code("%%mongodb\n" + MATCH_BLANKS, label="4.2",
               answers=["vehicle.vehicleType", "preferences.preferredZones"], done="%%mongodb\n" + MATCH),
    fill_answer("4.2", "%%mongodb\n" + MATCH_BLANKS, "mongo",
                "`vehicleType` is inside `vehicle`, and `preferredZones` inside `preferences`. `preferredZones` is a "
                "list: matching it to one value finds the lists that contain that value."),
    expect('`{"displayName": "Ahmad Ibrahim"}`: Ahmad is the only GrabCar driver so far.'),

    step("4.3", "Daniel signs up",
         body="The profile team has a new sign-up screen. Daniel Koh signs up through it as a GrabCar driver, with a "
              "standard car, for the central and north zones. The cell saves his document, then runs the rides "
              "team's query again.",
         ask="Daniel drives a standard car in the central zone. Will the rides team's query find him?"),
    code("%%mongodb\n" + SIGN_UP + "\n" + MATCH, label="4.3"),
    answer("**No: the query still returns only Ahmad.** MongoDB saved Daniel's document, and the query ran without "
           "an error. 4.4 shows why he is missing. (If you run the cell twice, Daniel is saved twice: run 4.1 to "
           "start Part 4 again.)"),

    step("4.4", "Compare the two GrabCar drivers",
         body="The rides team reads `preferences`. Look at both drivers' `preferences`."),
    code(COMPARE, label="4.4"),
    expect("Ahmad's `preferences` has `preferredZones`; Daniel's has `serviceAreas`. The profile team is renaming "
           "the field, and its new sign-up screen already saves the new name. Nobody told the rides team."),
    md(r'''
**What the rides team relies on.** Its query names `vehicle.vehicleType` and `preferences.preferredZones`, and expects the zones as a list of lower-case names. Nothing in MongoDB records that, so the database saved Daniel's document with `serviceAreas` and no warning, and the rides team's query skipped him with no error. Until someone notices, Daniel gets no rides. In MySQL, a query that names a column the table does not have fails with an error; MongoDB has no schema to check a query against, so each query is its reader's own assumption. In Part 1, a new column broke the promotions team's job loudly; here nothing fails at all.

### What a contract pins down

A **contract** writes down what the readers of a document may rely on. For RideLink's profile (from `resources/ridelink/schema.md`):

''' + _table(("The contract pins down", "For example"), PINS) + r'''

It is also the record that Part 2 found missing: that the promotions team reads `rewardPoints`.

### Each interface style has a contract language

''' + _table(("Interface", "The contract is written in"), LANGUAGES) + r'''

They all pin down the same things: names, types, required fields and allowed values.

### Hyrum's law

> "''' + HYRUM + r'''" (Hyrum Wright)

Suppose the rides team takes the first zone in `preferredZones` as the driver's home zone. The contract says nothing about the order of the zones. If the profile app started adding new zones at the front, every driver's home zone would change, and nothing would fail. A contract should also say what readers may not rely on.

### Which changes are safe?

The profile team still wants `serviceAreas`. Before it makes the change, here are the kinds of change, and the readers each one breaks:

''' + _table(("Change", "Example", "Breaks a reader that"), CHANGES) + r'''

Adding a field or a value is safe for a **tolerant reader**: one that reads only the fields it uses, and keeps a default for values it does not know. A home screen chosen by the profile's role, for example, should show a basic screen for a role it does not know, not fail. Renaming a field, changing its type or removing it breaks every reader of that field, so it needs steps.
'''),
    block("4.5", "4.8", "Rename a field in three steps"),
    step("4.5", "Step 1, expand: give every driver both names",
         body="Step 1 gives every driver's profile both names, with the same zones. The first update copies "
              "`preferredZones` into `serviceAreas` wherever `preferredZones` exists; the second copies Daniel's "
              "`serviceAreas` into `preferredZones`. Each also sets `schemaVersion: 2`, which records that the profile "
              "carries the new name. A profile without `schemaVersion` is in the original shape, version 1. "
              "The square brackets make each update a pipeline, as in Part 3's `aggregate`, so "
              "`\"$preferences.preferredZones\"` means this document's own value of that field. From now on the profile "
              "app writes both names for every new sign-up, until step 3."),
    code(EXPAND, label="4.5"),
    expect("`Matched: 2, Modified: 2` (Ahmad and Priya), then `Matched: 1, Modified: 1` (Daniel)."),

    step("4.6", "Look at Daniel's profile",
         body="Daniel signed up with `serviceAreas` only (4.3). Look at his `preferences` now."),
    code(LOOK, label="4.6"),
    expect('Both `serviceAreas` and `preferredZones`, each `["central", "north"]`, and `"schemaVersion": 2`. '
           "Ahmad and Priya got `serviceAreas` the same way."),

    step("4.7", "Step 2, readers switch: run the old and the new query",
         body="Each team that reads the zones now moves to `serviceAreas`, when it is ready. The first query is the "
              "rides team's query from 4.2, unchanged; the second is the same query with the new name.",
         ask="Which drivers will each query find?"),
    code("%%mongodb\n" + MATCH + "\n" + NEW_MATCH, label="4.7"),
    answer("**Both find Ahmad and Daniel.** Every driver now carries both names, so Daniel is back in the rides team's "
           "results, and the rides team can switch to `serviceAreas` whenever it is ready. Ahmad's profile also gained two "
           "fields, `serviceAreas` and `schemaVersion`, and the old query did not notice: it reads only the fields it "
           "names, which is what makes a reader tolerant of new fields."),

    step("4.8", "Step 3: remove the old name",
         body="Once no reader uses `preferredZones`, the profile team removes it, from the profiles marked "
              "`schemaVersion: 2` only: those are known to carry `serviceAreas`, so no profile loses its zones. "
              "Then the cell runs both queries again."),
    code("%%mongodb\n" + CONTRACT + "\n" + MATCH + "\n" + NEW_MATCH, label="4.8"),
    expect("`Matched: 3, Modified: 3`. The old query returns `(no results)`; the new one returns Ahmad and Daniel. "
           "A reader still on the old name would now find no drivers, which is why this step waits until every "
           "reader has switched."),
    md(r'''
### A rename in three steps

''' + _table(("Step", "What changes", "Which reader notices"), STEPS) + r'''

The pattern is known as *expand and contract*, or *parallel change*: the profile grows to carry both names, then shrinks back to one. That *contract* means shrink; it is not the contract that writes down what readers rely on.

`$rename` would do it in one step: every driver's zones would move at once, and every reader of `preferredZones` would lose every driver, as the rides team lost Daniel in 4.3.

### What Part 4 showed

- **A query is its reader's assumption** about names, nesting and types. MongoDB checks none of them, so a wrong assumption gives wrong results, not an error: the rides team lost Daniel.
- **A contract writes the assumptions down:** names and nesting, types, allowed values, required fields, limits, and who reads what. Each interface style has a contract language; for JSON, it is JSON Schema, on its own or inside OpenAPI.
- **Safe or breaking depends on the readers.** Adding a field or a value is safe for a tolerant reader, which reads only the fields it uses and keeps a default for values it does not know. Renaming, retyping or removing a field breaks every reader of it.
- **A rename goes in three steps** (expand, switch, remove the old name), none of which breaks a reader; **`schemaVersion`** records which shape a profile is in.

Nothing stops an old version of the app from saving `preferredZones` tomorrow, or a typo from reaching the database. Part 5 asks where the contract should be checked.
'''),
    check(r'''
_names = ["plans", "rides", "users"]
_built = {name: list(db[name].find({}, {"_id": 0})) for name in _names}
checkpoint(5)
_rebuilt = {name: list(db[name].find({}, {"_id": 0})) for name in _names}
print("checkpoint(5) rebuilds the end of Part 4:", repr(_built) == repr(_rebuilt))
''', label="check-5"),
])

P4 = "Part 4 · Changing the profile"


@slide_fn
def p4_title(C, O):
    body = '''
<p class="eyebrow">Part 4 · 27 min</p>
<h1>How do we change the profile without breaking its readers?</h1>
<p class="lede">The rides team’s query, the contract that writes down what it relies on, and a rename in three steps.</p>
''' + recap("Before the break", "Each profile is one document, shaped by how the app reads it. A part moves out "
                                "only if it grows without limit, is shared, or has a life of its own.")
    return slide("p4-title", body=body, cls="opener", notes="""
After the break. Parts 1 to 3 stored the profile; Parts 4 and 5 are about the agreement between the teams that read it. Start with 4.1, the Part 4 checkpoint: everyone runs it, and it catches up anyone whose Colab reset during the break. Anyone whose Colab disconnected runs the four Setup cells first.""")


@slide_fn
def p4_match(C, O):
    body = f'''
{panel_out(AHMAD_PART, label="Ahmad’s profile, in part")}
<div class="cols">
{panel_code(C["4.2"], lang="mongo")}
<div class="grow stack">
{panel_answer([("vehicle.vehicleType", "the car’s type, inside vehicle"),
               ("preferences.preferredZones", "the zones, inside preferences")])}
{panel_docs(O["4.2"], width=60, cls="fragment")}
</div>
</div>'''
    return slide("p4-match", eyebrow=P4, tags=[CHECKPOINT, turn("4.1", "4.4"), FILL, run("4.2")],
                 title="The rides team’s query: a standard car, in central", body=body, notes="""
Your turn: 4.1 to 4.4, about eight minutes. Everyone runs 4.1, the Part 4 checkpoint, then fills in 4.2’s two blanks, runs it, and stops at 4.3’s question. Ahmad’s profile, at the top, shows where the two fields are; the paths use dot notation, as in last week’s payment.method. Reveal the answer, then the output: Ahmad is the only GrabCar driver so far. A real matching query has more conditions; two are enough here: a standard car, and the central zone. This is the ride matching row of Part 1’s table of teams.""")


@slide_fn
def p4_daniel(C, O):
    lines_to_read = excerpt(compact(O["4.4"], 60),
                            ['"displayName"', '"preferredZones"', '"displayName"', '"serviceAreas"'])
    body = f'''
<div class="cols">
{panel_code(C["4.3"], lang="mongo")}
<div class="grow stack">
{panel_docs(O["4.3"], width=60, cls="fragment", label="4.3 · Output")}
{panel_out(lines_to_read, cls="fragment", label="4.4 · Lines to read")}
</div>
</div>
<p class="note bad fragment">Only Ahmad. Daniel’s zones are saved as serviceAreas, and the query ran with no error.</p>'''
    return slide("p4-daniel", eyebrow=P4, tags=[run("4.3"), run("4.4"), ASK],
                 title="Daniel signs up. Will the rides team find him?", body=body, notes="""
Daniel signs up through the profile team’s new sign-up screen. Do not point at serviceAreas yet. Ask: will the rides team’s query find him? Then reveal: only Ahmad. Daniel is saved, the query ran, and nothing complained.

4.4 shows why. The profile team is renaming preferredZones to serviceAreas, and its new sign-up screen already saves the new name. Nobody told the rides team. One renamed field, and Daniel drops out of matching: he gets no rides, and no error appears anywhere. In MySQL, a query on a column the table does not have fails with an error; MongoDB has no schema to check a query against. Ask who would notice first. Probably Daniel. In Part 1, a new column broke the promotions job loudly; here nothing fails at all.""")


@slide_fn
def p4_pins(C, O):
    rows = "".join(f"<tr><td>{_plain(a)}</td><td>{_plain(b)}</td></tr>" for a, b in PINS)
    body = f'''
<table class="t">
<tr class="thead"><th style="width:26%">The contract pins down</th><th style="width:74%">For example</th></tr>
{rows}
</table>
<p class="note">A contract writes down what the readers of a document may rely on. Part 2’s missing record, that promotions reads rewardPoints, belongs here.</p>'''
    return slide("p4-pins", eyebrow=P4, title="What a contract pins down", body=body, notes="""
The rows come from RideLink’s schema document. Point at the first row: Daniel broke on a name. The last row is Part 1’s table of teams, which Part 1 promised would come back as the contract. Ask: which row would have saved Daniel? The first, but only if someone had asked the rides team before the rename: the profile team renamed the field on purpose. Part 5 ends with the check that does not depend on anyone asking, the rides team’s own test.

Each interface style writes its contract in its own language: OpenAPI for an HTTP API with JSON bodies, the GraphQL schema, Protocol Buffers for gRPC, a schema registry for events, XSD for XML (Topic 7), and a $jsonSchema validator for a MongoDB collection (Part 5). The notebook has the table. No need to teach them today: JSON Schema is the one to know for JSON.

Readers also come to rely on more than the contract promises: Hyrum’s law, quoted in the notebook. Suppose the rides team took the first zone in preferredZones as the driver’s home zone. Nothing promises an order, so if the profile app started adding new zones at the front, every home zone would change, and nothing would fail. So a contract also says what readers may not rely on.""")


@slide_fn
def p4_sort(C, O):
    rows = "".join(f"<tr><td>{_plain(a)}</td><td>{_plain(b)}</td><td>{_plain(c)}</td></tr>"
                   for a, b, c in CHANGES)
    body = f'''
<table class="t">
<tr class="thead"><th style="width:21%">Change</th><th style="width:36%">Example</th><th style="width:43%">Breaks a reader that</th></tr>
{rows}
</table>
<p class="note good fragment">Adding is safe for a tolerant reader: one that reads only the fields it uses, and keeps a default for values it does not know.</p>
<p class="note bad fragment">Renaming, retyping or removing breaks every reader of that field. It needs steps.</p>'''
    return slide("p4-sort", eyebrow=P4, title="Which changes are safe?", body=body, notes="""
The profile team still wants serviceAreas. Before the change, ask which kinds of change are safe at all. Three examples are from today; the new role comes back in the 06 lab, and the type change is last week’s $gt query on order_total meeting a total saved as text. Ask the room to sort the five into safe and breaking before you reveal the two lines.

The catch is the first two. Adding a field broke Part 1’s SELECT * job, and a new value breaks a reader that expects a fixed list, such as a home screen chosen by role with no default for a role it does not know. Safe depends on how the readers are written. The next block makes the breaking change from 4.3, the rename, in steps.""")


@slide_fn
def p4_expand(C, O):
    daniel = excerpt(compact(O["4.6"], 60), ['"serviceAreas"', '"preferredZones"', '"schemaVersion"'])
    body = f'''
<div class="cols">
{panel_code(C["4.5"], lang="mongo")}
<div class="grow stack">
{panel_out(O["4.5"], label="4.5 · Output")}
{panel_out(daniel, label="4.6 · Lines to read")}
</div>
</div>
<p class="note good">Daniel now has both names, and schemaVersion&#160;2, which marks a profile with the new name. No schemaVersion means version&#160;1.</p>'''
    return slide("p4-expand", eyebrow=P4, tags=[turn("4.5", "4.8"), run("4.5"), run("4.6")],
                 title="Step 1, expand: give every driver both names", body=body, notes="""
Step 1 gives every driver both names, with the same zones. Your turn: 4.5 to 4.8, about six minutes. Run 4.5 and 4.6, then stop at 4.7’s question. The first update copies preferredZones into serviceAreas for Ahmad and Priya; the second copies Daniel’s serviceAreas into preferredZones. The square brackets make each update a pipeline, as in Part 3’s aggregate, so a value starting with a dollar sign is the document’s own field. From now on, the sign-up screen writes both names too.

4.6 looks at Daniel, who signed up in 4.3 with serviceAreas only. The new field sits at the end of preferences: MongoDB keeps fields in the order they were added, and no reader should rely on that order.""")


@slide_fn
def p4_both(C, O):
    old, new = _results(O["4.7"])
    body = f'''
<div class="cols">
{panel_code(C["4.7"], lang="mongo")}
<div class="grow stack">
{panel_docs(old, width=60, cls="fragment", label="Old name")}
{panel_docs(new, width=60, cls="fragment", label="New name")}
</div>
</div>
<p class="note good fragment">Both find Ahmad and Daniel. The rides team can switch whenever it is ready.</p>'''
    return slide("p4-both", eyebrow=P4, tags=[run("4.7"), ASK],
                 title="Step 2, readers switch: who does each query find?", body=body, notes="""
The first query is the rides team’s query from 4.2, unchanged; the second uses the new name. Ask which drivers each will find, then reveal. Daniel is back. Point out that Ahmad gained two fields, serviceAreas and schemaVersion, and the old query did not notice: it reads only the fields it names. That is what makes a reader tolerant of new fields.""")


@slide_fn
def p4_contract(C, O):
    chunks = _results(O["4.8"])
    assert len(chunks) == 2 and chunks[0].startswith("Matched:"), chunks
    update, old = chunks[0].split("\n", 1)
    body = f'''
<div class="cols">
{panel_code(C["4.8"], lang="mongo")}
<div class="grow stack">
{panel_out(update)}
{panel_docs(old, width=60, label="Old name")}
{panel_docs(chunks[1], width=60, label="New name")}
</div>
</div>
<p class="note warn">This step waits until every reader has switched: a reader still on the old name now finds no drivers. $rename, in one step, would do this to every reader at once.</p>'''
    return slide("p4-contract", eyebrow=P4, tags=[run("4.8")],
                 title="Step 3: remove the old name", body=body, notes="""
The update removes preferredZones only from profiles marked schemaVersion 2, which are known to have serviceAreas, so no profile loses its zones. In real life this step waits until every team has confirmed the switch, often weeks later; the lecture runs it now.

Sum up the three steps: at no point did a reader break. During expand and the switch, both names work; the last step waits until nobody reads the old one. The pattern is known as expand and contract, or parallel change; if you name it, say that this contract means shrink, not today’s contract. The cost is time and a few extra writes, and someone has to know who the readers are, which is the contract again. The notebook has the three steps as a table.""")
