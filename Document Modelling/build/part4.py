"""Part 4 — What do the profile's readers rely on? The contract."""
import json

from kit import (CELLS, SECTIONS, slide_fn, md, code, check, block, step, expect, answer,
                 panel_code, panel_out, panel_docs, turn, run, ASK, CHECKPOINT, slide, esc)
from seed import DANIEL

SECTIONS["s4"] = {"description": "Part 4: what the profile’s readers rely on: last week’s films queries, "
                                 "the rides team’s query, and the contract that writes it down",
                  "start": "p4-title"}

# 4.2 to 4.4: last week's queries (MongoDB Hand-On Lab.ipynb, section 3), on films and films_v2
GENRE = '''
%%mongodb
db.films.find({"genre": "Adventure"}, {"_id": 0, "title": 1})
db.films_v2.find({"genre": "Adventure"}, {"_id": 0, "title": 1})
'''

YEAR = '''
%%mongodb
db.films.find({"year": {"$gt": 2009, "$lte": 2011}, "title": /^T/},
              {"_id": 0, "title": 1, "year": 1})
db.films_v2.find({"year": {"$gt": 2009, "$lte": 2011}, "title": /^T/},
                 {"_id": 0, "title": 1, "year": 1})
'''

FILM_V2 = '''
%%mongodb
db.films_v2.findOne({"title": "This Means War"}, {"_id": 0, "actors": 0, "releases": 0})
'''

# 4.5 to 4.7: the rides team's query, and Daniel's sign-up (seed-data.md, Walkthrough 6)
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
    ("Names and nesting", "`preferences.preferredZones`, not `serviceAreas`; `genre`, not `genres`"),
    ("Types", "`rewardPoints` is an integer; a year is a number, not text"),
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

## Part 4 — What do the profile's readers rely on? The contract (~20 min)

Every team that reads the profile relies on its shape: the field names, what is nested where, and the type of each value. MongoDB checks none of it. This part starts with last week's films queries, then runs the rides team's query on the drivers' profiles, and then writes down what the readers rely on: the **contract**.
'''),
    block("4.1", "4.4", "Last week's queries, on films saved differently"),
    step("4.1", "Rebuild the database, and load last week's films (Part 4 checkpoint)",
         body="`checkpoint(4)` rebuilds RideLink's data as it stands at the end of Part 3. It also loads two films "
              "collections: `films`, the four films from last week's lab, and `films_v2`, the same four films as a "
              "new version of the films app saves them. Everyone runs this one: it also catches up anyone whose "
              "Colab reset during the break."),
    code("checkpoint(4)", label="4.1"),
    expect("`Checkpoint: start of Part 4`, then `plans: 4 documents`, `rides: 5 documents` and `users: 7 documents`, "
           "then `films: 4 documents` and `films_v2: 4 documents`."),

    step("4.2", "Run last week's genre query on both",
         body="Last week this query returned the three Adventure films. The second line runs it on `films_v2`.",
         ask="`films_v2` holds the same four films. What will the query return there?"),
    code(GENRE, label="4.2"),
    answer("**Nothing, and no error.** `films` gives the same three films as last week; `films_v2` gives "
           "`(no results)`. 4.4 shows why."),

    step("4.3", "Run last week's year query on both",
         body="Films whose title starts with T, released after 2009 and up to 2011. Last week: *This Means War*."),
    code(YEAR, label="4.3"),
    expect("*This Means War* (2011) from `films`, then `(no results)` from `films_v2`."),

    step("4.4", "Look at a film in films_v2",
         body="Leave out the actors and the releases, and look at the rest of one film."),
    code(FILM_V2, label="4.4"),
    expect('`{"title": "This Means War", "year": "2011", "genres": ["Action", "Comedy", "Romance"]}`.'),
    md(r'''
**Wrong results, and no error.** The new version of the films app saves `genres` where the old one saved `genre`, and the year as text. Last week's genre query asks for a field that no document in `films_v2` has, so nothing matches. The year query compares `year` with numbers, a comparison with numbers matches only numbers, and `"2011"` is text, so nothing matches either. In MySQL, a query that names a column the table does not have fails with an error. MongoDB has no schema to check a query against, so every statement here succeeded: each query is its reader's own assumption about names and types.
'''),

    block("4.5", "4.7", "The rides team's query"),
    step("4.5", "Run the rides team's matching query",
         body="To offer a ride in the central zone that needs a standard car, the rides team asks the profile for "
              "drivers whose `vehicle.vehicleType` is `standard` and whose `preferences.preferredZones` include "
              "`central`."),
    code("%%mongodb\n" + MATCH, label="4.5"),
    expect('`{"displayName": "Ahmad Ibrahim"}`: Ahmad is the only GrabCar driver so far.'),

    step("4.6", "Daniel signs up",
         body="The profile team has a new sign-up screen. Daniel Koh signs up through it as a GrabCar driver, with a "
              "standard car, for the central and north zones. The cell saves his document, then runs the rides "
              "team's query again.",
         ask="Daniel drives a standard car in the central zone. Will the rides team's query find him?"),
    code("%%mongodb\n" + SIGN_UP + "\n" + MATCH, label="4.6"),
    answer("**No: the query still returns only Ahmad.** MongoDB saved Daniel's document, and the query ran without "
           "an error. 4.7 shows why he is missing."),

    step("4.7", "Compare the two GrabCar drivers",
         body="The rides team reads `preferences`. Look at both drivers' `preferences`."),
    code(COMPARE, label="4.7"),
    expect("Ahmad's `preferences` has `preferredZones`; Daniel's has `serviceAreas`. The profile team is renaming "
           "the field, and its new sign-up screen already saves the new name. Nobody told the rides team."),
    md(r'''
**What the rides team relies on.** Its query names `vehicle.vehicleType` and `preferences.preferredZones`, and expects the zones as a list of lower-case names. Nothing in MongoDB records that, so the database saved Daniel's document with `serviceAreas` and no warning, and the rides team's query skipped him with no error. Until someone notices, Daniel gets no rides. In Part 1, a new column broke the promotions team's job loudly; here nothing fails at all.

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

- **A query is its reader's assumption** about names, nesting and types. MongoDB checks none of them, so a wrong assumption gives wrong results, not an error: `films_v2` returned nothing, and the rides team lost Daniel.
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
<p class="eyebrow">Part 4 · 20 min</p>
<h1>What do the profile’s readers rely on?</h1>
<p class="lede">Last week’s queries, the rides team’s query, and the contract that writes it down.</p>'''
    return slide("p4-title", body=body, cls="dark", footer=False, notes="""
After the break. Parts 1 to 3 stored the profile; Parts 4 to 6 are about the agreement between the teams that read it. Start with 4.1, the Part 4 checkpoint: everyone runs it, and it catches up anyone whose Colab reset during the break.""")


@slide_fn
def p4_load(C, O):
    body = f'''
<div class="cols">
{panel_code(C["4.1"], lang="py", cls="w-small")}
{panel_out(O["4.1"])}
<div class="grow stack">
<p class="note">films: the four films from last week’s lab, as you inserted them.</p>
<p class="note">films_v2: the same four films, as a new version of the films app saves them.</p>
</div>
</div>'''
    return slide("p4-load", eyebrow=P4, tags=[CHECKPOINT, turn("4.1", "4.4"), run("4.1")],
                 title="Last week’s films, saved by two versions of the app", body=body, notes="""
Your turn: 4.1 to 4.4, about five minutes. Everyone runs 4.1. films holds last week’s four films exactly as the lab inserted them. Do not say yet how films_v2 differs: 4.4 shows it.""")


@slide_fn
def p4_genre(C, O):
    body = f'''
{panel_code(C["4.2"], lang="mongo")}
<div class="cols">
{panel_docs(O["4.2"], width=60, cls="fragment")}
<p class="note bad grow fragment">Nothing from films_v2, and no error.</p>
</div>'''
    return slide("p4-genre", eyebrow=P4, tags=[run("4.2"), ASK],
                 title="Last week’s genre query, on the same four films", body=body, notes="""
Their own query from last week, which returned these three films. Ask what films_v2 will return: the same three films, an error, or something else? Then reveal. The second half is the point: no error.""")


@slide_fn
def p4_year(C, O):
    body = f'''
{panel_code(C["4.3"], lang="mongo")}
<div class="cols">
{panel_docs(O["4.3"], width=60)}
<p class="note bad grow">Again: the right film from films, nothing from films_v2, and no error.</p>
</div>'''
    return slide("p4-year", eyebrow=P4, tags=[run("4.3")],
                 title="Last week’s year query: the same again", body=body, notes="""
Last week’s range query, unchanged. Keep moving: 4.4 shows why both queries came back empty.""")


@slide_fn
def p4_film_v2(C, O):
    body = f'''
{panel_code(C["4.4"], lang="mongo")}
{panel_docs(O["4.4"], width=90)}
<div class="cards two">
<div class="card"><h3>genre is now genres</h3><p class="body">The genre query names a field that no film in films_v2 has.</p></div>
<div class="card"><h3>The year is text</h3><p class="body">A comparison with numbers matches only numbers, and "2011" is text.</p></div>
</div>
<p class="note">Every statement succeeded. MongoDB has no schema to check a query against: each query is its reader’s own assumption.</p>'''
    return slide("p4-film-v2", eyebrow=P4, tags=[run("4.4")],
                 title="Why: genre is now genres, and the year is text", body=body, notes="""
Two quiet changes: a renamed field, and a number saved as text, as a web form sends it. In MySQL, a query on a column the table does not have fails with an error; here nothing failed. Ask: which of last week’s other queries would also come back wrong? Any that use genre or year.""")


@slide_fn
def p4_match(C, O):
    body = f'''
<div class="cols">
{panel_code(C["4.5"], lang="mongo")}
<div class="grow stack">
{panel_docs(O["4.5"], width=60)}
<p class="note">The rides team reads a driver’s vehicle and zones. Ahmad is the only GrabCar driver so far.</p>
</div>
</div>'''
    return slide("p4-match", eyebrow=P4, tags=[turn("4.5", "4.7"), run("4.5")],
                 title="The rides team’s query: a standard car, in central", body=body, notes="""
Your turn: 4.5 to 4.7, about five minutes. A real matching query has more conditions; two are enough here: a standard car, and the central zone. This is the ride matching row of Part 1’s table of teams.""")


@slide_fn
def p4_daniel(C, O):
    body = f'''
<div class="cols">
{panel_code(C["4.6"], lang="mongo")}
{panel_docs(O["4.6"], width=60, cls="fragment")}
</div>
<p class="note bad fragment">Only Ahmad. Daniel’s document was saved, and the query ran, with no error.</p>'''
    return slide("p4-daniel", eyebrow=P4, tags=[run("4.6"), ASK],
                 title="Daniel signs up. Will the rides team find him?", body=body, notes="""
Daniel signs up through the profile team’s new sign-up screen. Do not point at serviceAreas yet. Ask: will the rides team’s query find him? Then reveal: only Ahmad. Daniel is saved, the query ran, and nothing complained.""")


@slide_fn
def p4_compare(C, O):
    body = f'''
{panel_code(C["4.7"], lang="mongo")}
{panel_docs(O["4.7"], width=100)}'''
    return slide("p4-compare", eyebrow=P4, tags=[run("4.7")],
                 title="Daniel’s zones are saved under another name", body=body, notes="""
The profile team is renaming preferredZones to serviceAreas, and its new sign-up screen already saves the new name. Nobody told the rides team. One renamed field, and Daniel drops out of matching: he gets no rides, and no error appears anywhere. Ask who would notice first. Probably Daniel. In Part 1, a new column broke the promotions job loudly; here nothing fails at all.""")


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
The rows come from RideLink’s schema document. Point at the first two rows: the films broke on names and types; Daniel broke on a name. The last row is Part 1’s table of teams, which Part 1 promised would come back as the contract. Ask: which row would have saved Daniel? The first, if the rides team had been asked before the rename.""")


@slide_fn
def p4_languages(C, O):
    rows = "".join(f"<tr><td>{_plain(a)}</td><td>{_plain(b)}</td></tr>" for a, b in LANGUAGES)
    body = f'''
<table class="t">
<tr class="thead"><th style="width:38%">Interface</th><th style="width:62%">The contract is written in</th></tr>
{rows}
</table>
<p class="note">They all pin down the same things: names, types, required fields and allowed values.</p>'''
    return slide("p4-languages", eyebrow=P4, title="Each interface style has a contract language", body=body, notes="""
No need to teach any of these today. JSON Schema is the one to know for JSON: OpenAPI uses it for request and response bodies, and Part 6 uses MongoDB’s form of it. XSD is next week, in Topic 7.""")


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


@slide_fn
def p4_summary(C, O):
    body = '''
<div class="cards two">
<div class="card"><h3>A query is an assumption</h3><p class="body">About names, nesting and types. MongoDB checks none of them.</p></div>
<div class="card"><h3>Wrong results, not errors</h3><p class="body">films_v2 returned nothing, and the rides team lost Daniel.</p></div>
<div class="card"><h3>A contract writes it down</h3><p class="body">Names, types, allowed values, required fields, limits, and who reads what.</p></div>
<div class="card"><h3>Readers rely on more</h3><p class="body">Hyrum’s law: say what is not promised, too.</p></div>
</div>
<p class="note">The profile team still wants serviceAreas. Part 5: how to make that change without losing Daniel, or anyone else.</p>'''
    return slide("p4-summary", eyebrow=P4, title="What Part 4 showed", body=body, notes="""
Part 1’s fourth problem, changes reaching every reader, is back without the error message. Part 5 takes the profile team’s rename and makes it safely; Part 6 asks where the contract should be checked.""")
