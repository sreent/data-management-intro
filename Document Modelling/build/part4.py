"""Part 4 — What do the profile's readers rely on? The contract."""
import json

from kit import (CELLS, SECTIONS, slide_fn, md, code, check, block, step, expect, answer,
                 panel_code, panel_out, panel_docs, turn, run, ASK, CHECKPOINT, slide, esc, recap, excerpt, compact)
from seed import DANIEL

SECTIONS["s4"] = {"description": "Part 4: what the profile’s readers rely on: the rides team’s query, "
                                 "Daniel’s sign-up, and the contract that writes it down",
                  "start": "p4-title"}

# 4.2 to 4.4: the rides team's query, and Daniel's sign-up (seed-data.md, Walkthrough 6)
MATCH = '''db.users.find({"vehicle.vehicleType": "standard",
               "preferences.preferredZones": "central"},
              {"_id": 0, "displayName": 1})'''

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

# Each interface style's contract language: the notebook's table and slide p4-languages
LANGUAGES = [
    ("An HTTP API with JSON bodies", "OpenAPI, which describes the bodies with JSON Schema"),
    ("GraphQL", "The GraphQL schema"),
    ("gRPC", "Protocol Buffers (`.proto` files)"),
    ("Events on a message broker", "Avro, Protobuf or JSON Schema, kept in a schema registry"),
    ("XML documents", "XSD (Topic 7)"),
    ("A MongoDB collection", "A `$jsonSchema` validator (Part 6)"),
]

HYRUM = ("With a sufficient number of users of an API, it does not matter what you promise in the contract: "
         "all observable behaviors of your system will be depended on by somebody.")


def _table(head, rows):
    return (f"| {head[0]} | {head[1]} |\n|---|---|\n"
            + "\n".join(f"| {a} | {b} |" for a, b in rows))


def _plain(text):
    """A notebook cell's text for a slide: no Markdown backticks."""
    return esc(text.replace("`", ""))


CELLS.extend([
    md(r'''
---

## Part 4 — What do the profile's readers rely on? The contract (~15 min)

Every team that reads the profile relies on its shape: the field names, what is nested where, and the type of each value. MongoDB checks none of it. This part runs the rides team's query on the drivers' profiles, then writes down what the readers rely on: the **contract**.
'''),
    block("4.1", "4.4", "The rides team's query"),
    step("4.1", "Rebuild the database (Part 4 checkpoint)",
         body="`checkpoint(4)` rebuilds RideLink's data as it stands at the end of Part 3. Everyone runs this one: "
              "it also catches up anyone whose Colab reset during the break."),
    code("checkpoint(4)", label="4.1"),
    expect("`Checkpoint: start of Part 4`, then `plans: 4 documents`, `rides: 5 documents` and `users: 7 documents`."),

    step("4.2", "Run the rides team's matching query",
         body="To offer a ride in the central zone that needs a standard car, the rides team asks the profile for "
              "drivers whose `vehicle.vehicleType` is `standard` and whose `preferences.preferredZones` include "
              "`central`."),
    code("%%mongodb\n" + MATCH, label="4.2"),
    expect('`{"displayName": "Ahmad Ibrahim"}`: Ahmad is the only GrabCar driver so far.'),

    step("4.3", "Daniel signs up",
         body="The profile team has a new sign-up screen. Daniel Koh signs up through it as a GrabCar driver, with a "
              "standard car, for the central and north zones. The cell saves his document, then runs the rides "
              "team's query again.",
         ask="Daniel drives a standard car in the central zone. Will the rides team's query find him?"),
    code("%%mongodb\n" + SIGN_UP + "\n" + MATCH, label="4.3"),
    answer("**No: the query still returns only Ahmad.** MongoDB saved Daniel's document, and the query ran without "
           "an error. 4.4 shows why he is missing."),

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

### What Part 4 showed

- **A query is its reader's assumption** about names, nesting and types. MongoDB checks none of them, so a wrong assumption gives wrong results, not an error: the rides team lost Daniel.
- **A contract writes the assumptions down:** names and nesting, types, allowed values, required fields, limits, and who reads what.
- **Each interface style has a contract language.** For JSON, it is JSON Schema, on its own or inside OpenAPI.
- **Hyrum's law:** readers come to rely on more than the contract says.

The profile team still wants `serviceAreas`. Part 5 asks how to make that change without losing Daniel, or anyone else.
'''),
    check(r'''
_names = ["plans", "rides", "users"]
_built = {name: list(db[name].find({}, {"_id": 0})) for name in _names}
checkpoint(5)
_rebuilt = {name: list(db[name].find({}, {"_id": 0})) for name in _names}
print("checkpoint(5) rebuilds the end of Part 4:", repr(_built) == repr(_rebuilt))
''', label="check-5"),
])

P4 = "Part 4 · The contract"


@slide_fn
def p4_title(C, O):
    body = '''
<p class="eyebrow">Part 4 · 15 min</p>
<h1>What do the profile’s readers rely on?</h1>
<p class="lede">The rides team’s query, and the contract that writes down what it relies on.</p>
''' + recap("Before the break", "Each profile is one document, shaped by how the app reads it. A part moves out "
                                "only if it grows without limit, is shared, or has a life of its own.")
    return slide("p4-title", body=body, cls="opener", footer=False, notes="""
After the break. Parts 1 to 3 stored the profile; Parts 4 to 6 are about the agreement between the teams that read it. Start with 4.1, the Part 4 checkpoint: everyone runs it, and it catches up anyone whose Colab reset during the break.""")


@slide_fn
def p4_match(C, O):
    body = f'''
<div class="cols">
{panel_code(C["4.2"], lang="mongo")}
<div class="grow stack">
{panel_docs(O["4.2"], width=60)}
<p class="note">The rides team reads a driver’s vehicle and zones. Ahmad is the only GrabCar driver so far.</p>
</div>
</div>'''
    return slide("p4-match", eyebrow=P4, tags=[CHECKPOINT, turn("4.1", "4.4"), run("4.2")],
                 title="The rides team’s query: a standard car, in central", body=body, notes="""
Your turn: 4.1 to 4.4, about six minutes. Everyone runs 4.1, the Part 4 checkpoint, then 4.2, and stops at 4.3’s question. A real matching query has more conditions; two are enough here: a standard car, and the central zone. This is the ride matching row of Part 1’s table of teams.""")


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
The rows come from RideLink’s schema document. Point at the first row: Daniel broke on a name. The last row is Part 1’s table of teams, which Part 1 promised would come back as the contract. Ask: which row would have saved Daniel? The first, if the rides team had been asked before the rename.

Each interface style writes its contract in its own language: OpenAPI for an HTTP API with JSON bodies, the GraphQL schema, Protocol Buffers for gRPC, a schema registry for events, XSD for XML (Topic 7), and a $jsonSchema validator for a MongoDB collection (Part 6). The notebook has the table. No need to teach them today: JSON Schema is the one to know for JSON.""")


@slide_fn
def p4_hyrum(C, O):
    body = f'''
<div class="cols">
<div class="card quote">
<p class="label">Hyrum’s law</p>
<p class="quote-text">“{esc(HYRUM)}”</p>
<p class="body">Hyrum Wright</p>
</div>
<div class="grow stack">
<p class="note">Suppose the rides team takes the first zone in preferredZones as the driver’s home zone.</p>
<p class="note warn">The contract says nothing about the order of the zones. If the profile app started adding new zones at the front, every home zone would change, and nothing would fail.</p>
<p class="note good">So a contract also says what readers may not rely on.</p>
</div>
</div>'''
    return slide("p4-hyrum", eyebrow=P4, title="Hyrum’s law: readers rely on more than you promise", body=body, notes="""
A contract covers what the profile team promises; readers will still find things it never promised, and build on them. The defence is two-sided: the contract says what is not promised, and the readers read only what is. Part 5 calls such a reader tolerant.""")
