"""Part 5 — How do we change the profile without breaking its readers?"""
import json
import re

from kit import (CELLS, SECTIONS, slide_fn, md, code, check, block, step, expect, answer,
                 panel_code, panel_out, panel_docs, turn, run, ASK, CHECKPOINT, slide, esc)
from part4 import MATCH
from seed import ADMIN

SECTIONS["s5"] = {"description": "Part 5: changing the profile without breaking its readers: safe and breaking "
                                 "changes, a new role, and a rename in three steps",
                  "start": "p5-title"}

# Which changes are safe: the notebook's table and slide p5-sort. Each example is one the
# lecture shows; the last column names the reader that the change breaks.
CHANGES = [
    ("Add a field", "`accessibility`, in Part 2", "reads every field, like Part 1's `SELECT *` job"),
    ("Add a value", "the role `corporate_admin`, in 5.2", "expects a fixed list of values (5.3)"),
    ("Rename a field", "`preferredZones` to `serviceAreas`", "still reads the old name, like the rides team in Part 4"),
    ("Change a type", "the year saved as text, in `films_v2`", "compares it with numbers, like last week's year query"),
    ("Remove a field", "`preferredZones`, in 5.7", "still reads it"),
]

# 5.2: Grace joins, then the promotions team's read from 2.5, unchanged
PROMOTIONS = 'db.users.find({"role": "passenger"}, {"_id": 0, "displayName": 1, "rewardPoints": 1})'
assert any(c.get("label") == "2.5" and PROMOTIONS in c["source"] for c in CELLS)

ADMIN_SIGN_UP = '''db.users.insertMany([
  {"userId": "admin-0001", "displayName": "Grace Lim",
   "role": "corporate_admin", "company": "Example Logistics Pte Ltd"}
])'''
# the cell inserts seed.ADMIN, field for field and in the same order, so checkpoint(6) can replay it
assert json.dumps(json.loads(ADMIN_SIGN_UP[len("db.users.insertMany("):-1])) == json.dumps([ADMIN])

# 5.3: two ways to choose the home screen from the profile's role
HOME = '''
HOME_SCREENS = {"passenger": "rides and food",
                "driver": "jobs and earnings",
                "merchant": "orders and menu"}
grace = db.users.find_one({"userId": "admin-0001"})

try:
    print("Strict reader:", HOME_SCREENS[grace["role"]])
except KeyError as error:
    print("Strict reader failed on", error)

print("Tolerant reader:",
      HOME_SCREENS.get(grace["role"], "a basic home screen"))
'''

# 5.4 to 5.7: preferredZones becomes serviceAreas in three steps (seed-data.md, Walkthrough 7).
# opening.checkpoint(6) replays the same statements with PyMongo.
EXPAND = '''
%%mongodb
db.users.updateMany(
  {"preferences.preferredZones": {"$exists": true}},
  [{"$set": {"preferences.serviceAreas": "$preferences.preferredZones",
             "schemaVersion": 2}}])
db.users.updateMany(
  {"preferences.serviceAreas": {"$exists": true},
   "preferences.preferredZones": {"$exists": false}},
  [{"$set": {"preferences.preferredZones": "$preferences.serviceAreas",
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
    ("3. Contract", "The old name is removed, from version 2 profiles only.", "Only a reader that never switched"),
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

## Part 5 — How do we change the profile without breaking its readers? (~20 min)

Every change to the profile reaches the teams that read it. Some kinds of change are safe for every reader written with care; others break every reader of the field they touch. This part sorts the kinds of change, adds a new kind of user, and then makes the profile team's rename, `preferredZones` to `serviceAreas`, in three steps that break no reader.

### Which changes are safe?

''' + _table(("Change", "Today's example", "Breaks a reader that"), CHANGES) + r'''

Adding a field or a value is safe for a **tolerant reader**: one that reads only the fields it uses, and keeps a default for values it does not know. Renaming a field, changing its type or removing it breaks every reader of that field, so it needs steps.
'''),
    block("5.1", "5.3", "A new kind of user"),
    step("5.1", "Rebuild the database (Part 5 checkpoint)",
         body="`checkpoint(5)` rebuilds RideLink's data as it stands at the end of Part 4: the plans, Sarah's rides, "
              "and the 7 users from the seed with Daniel, who signed up in 4.6. It leaves out last week's films. "
              "Run it if you skipped a cell or your Colab restarted."),
    code("checkpoint(5)", label="5.1"),
    expect("`Checkpoint: start of Part 5`, then `plans: 4 documents`, `rides: 5 documents` and `users: 8 documents`."),

    step("5.2", "A corporate admin joins",
         body="RideLink starts selling rides to companies. A company's admin books rides for its staff, so the profile "
              "gets a new role, `corporate_admin`. Grace Lim, the admin for Example Logistics, is the first. The cell "
              "saves her profile, then runs the promotions team's read from 2.5 again."),
    code("%%mongodb\n" + ADMIN_SIGN_UP + "\n" + PROMOTIONS, label="5.2"),
    expect("`Inserted 1 document(s)`, then the same three passengers as in 2.5: Sarah Tan, Wei Ming Lim and Rani Devi. "
           "The promotions read asks for `role: passenger`, so a new role never reaches it."),

    step("5.3", "Choose Grace's home screen",
         body="The app opens on a home screen chosen by the profile's role. Here are two ways to write that lookup. "
              "The strict reader looks the role up in `HOME_SCREENS` directly; the tolerant reader uses `.get`, with a "
              "default for roles it does not know.",
         ask="Grace's role is new. What will each reader print?"),
    code(HOME, label="5.3"),
    answer("**The strict reader fails; the tolerant reader shows a basic home screen.** "
           "`Strict reader failed on 'corporate_admin'`, then `Tolerant reader: a basic home screen`. "
           "The strict reader assumed that `passenger`, `driver` and `merchant` were the only roles. Nothing in the "
           "database said so, and nothing warned the team that wrote it when Grace joined."),
    md(r'''
**A new value.** Adding a role changed no existing profile, and the promotions read, which asks for the role it wants, did not notice. The strict reader broke, because it expected a fixed list of roles. Adding a value is safe only for readers that keep a default for values they do not know. So the contract should say whether a list of values may grow: as Part 4 put it, a contract also says what readers may not rely on. (A validator with a fixed list of roles would reject Grace's profile outright. Part 6 comes back to that.)
'''),

    block("5.4", "5.7", "Rename a field in three steps"),
    step("5.4", "Step 1, expand: give every driver both names",
         body="The profile team still wants `serviceAreas`. Step 1 gives every driver's profile both names, with the same "
              "zones. The first update copies `preferredZones` into `serviceAreas` wherever `preferredZones` exists; the "
              "second copies Daniel's `serviceAreas` into `preferredZones`. Each also sets `schemaVersion: 2`, which records "
              "that the profile carries the new name. A profile without `schemaVersion` is in the original shape, version 1. "
              "The square brackets make each update a pipeline, as in Part 3's `aggregate`, so "
              "`\"$preferences.preferredZones\"` means this document's own value of that field. From now on the profile "
              "app writes both names for every new sign-up, until step 3."),
    code(EXPAND, label="5.4"),
    expect("`Matched: 2, Modified: 2` (Ahmad and Priya), then `Matched: 1, Modified: 1` (Daniel)."),

    step("5.5", "Look at Daniel's profile",
         body="Daniel signed up with `serviceAreas` only (4.6). Look at his `preferences` now."),
    code(LOOK, label="5.5"),
    expect('Both `serviceAreas` and `preferredZones`, each `["central", "north"]`, and `"schemaVersion": 2`. '
           "Ahmad and Priya got `serviceAreas` the same way."),

    step("5.6", "Step 2, readers switch: run the old and the new query",
         body="Each team that reads the zones now moves to `serviceAreas`, when it is ready. The first query is the "
              "rides team's query from 4.5, unchanged; the second is the same query with the new name.",
         ask="Which drivers will each query find?"),
    code("%%mongodb\n" + MATCH + "\n" + NEW_MATCH, label="5.6"),
    answer("**Both find Ahmad and Daniel.** Every driver now carries both names, so Daniel is back in the rides team's "
           "results, and the rides team can switch to `serviceAreas` whenever it is ready. Ahmad's profile also gained two "
           "fields, `serviceAreas` and `schemaVersion`, and the old query did not notice: it reads only the fields it names. "
           "Ignoring the fields it does not use is the other half of a tolerant reader."),

    step("5.7", "Step 3, contract: remove the old name",
         body="Once no reader uses `preferredZones`, the profile team removes it, from the profiles marked "
              "`schemaVersion: 2` only: those are known to carry `serviceAreas`, so no profile loses its zones. "
              "Then the cell runs both queries again."),
    code("%%mongodb\n" + CONTRACT + "\n" + MATCH + "\n" + NEW_MATCH, label="5.7"),
    expect("`Matched: 3, Modified: 3`. The old query returns `(no results)`; the new one returns Ahmad and Daniel. "
           "A reader still on the old name would now find no drivers, which is why this step waits until every "
           "reader has switched."),
    md(r'''
### Expand, switch, contract

''' + _table(("Step", "What changes", "Which reader notices"), STEPS) + r'''

`$rename` would do it in one step: every driver's zones would move at once, and every reader of `preferredZones` would lose every driver, as the rides team lost Daniel in Part 4.

### What Part 5 showed

- **Safe or breaking depends on the readers.** Adding a field or a value breaks only a reader that reads every field or expects a fixed list. Renaming, retyping or removing a field breaks every reader of it.
- **A tolerant reader** reads only the fields it uses, and keeps a default for values it does not know. It makes additions safe.
- **Expand, switch, contract** makes a rename in three steps, none of which breaks a reader.
- **`schemaVersion`** records which shape a profile is in, so a change can pick out the profiles in the right shape.

Nothing stops an old version of the app from saving `preferredZones` tomorrow, or a typo from reaching the database. Part 6 asks where the contract should be checked.
'''),
    check(r'''
_names = ["plans", "rides", "users"]
_built = {name: list(db[name].find({}, {"_id": 0})) for name in _names}
checkpoint(6)
_rebuilt = {name: list(db[name].find({}, {"_id": 0})) for name in _names}
print("checkpoint(6) rebuilds the end of Part 5:", repr(_built) == repr(_rebuilt))
''', label="check-6"),
])

P5 = "Part 5 · Changing the profile"


@slide_fn
def p5_title(C, O):
    body = '''
<p class="eyebrow">Part 5 · 20 min</p>
<h1>How do we change the profile without breaking its readers?</h1>
<p class="lede">Safe and breaking changes, a new kind of user, and a rename in three steps.</p>'''
    return slide("p5-title", body=body, cls="opener", footer=False, notes="""
Part 4 ended with the profile team still wanting serviceAreas, and Daniel missing from the rides team’s results. This part makes that change without losing anyone, after first asking which changes are safe at all.""")


@slide_fn
def p5_sort(C, O):
    rows = "".join(f"<tr><td>{_plain(a)}</td><td>{_plain(b)}</td><td>{_plain(c)}</td></tr>"
                   for a, b, c in CHANGES)
    body = f'''
<table class="t">
<tr class="thead"><th style="width:21%">Change</th><th style="width:36%">Today’s example</th><th style="width:43%">Breaks a reader that</th></tr>
{rows}
</table>
<p class="note good fragment">Adding is safe for a tolerant reader: one that reads only the fields it uses, and keeps a default for values it does not know.</p>
<p class="note bad fragment">Renaming, retyping or removing breaks every reader of that field. It needs steps.</p>'''
    return slide("p5-sort", eyebrow=P5, title="Which changes are safe?", body=body, notes="""
Every example is one they have seen, or will run in this part. Ask the room to sort the five into safe and breaking before you reveal the two lines. The catch is the first two: adding broke Part 1’s SELECT * job, and 5.3 shows a new value breaking a reader. Safe depends on how the readers are written. This is where Part 4’s tolerant reader gets its name.""")


@slide_fn
def p5_load(C, O):
    body = f'''
<div class="cols">
{panel_code(C["5.1"], lang="py", cls="w-small")}
{panel_out(O["5.1"])}
<div class="grow stack">
<p class="note">users: the 7 from the seed, and Daniel, who signed up in 4.6.</p>
<p class="note">Daniel’s zones are still under serviceAreas; Ahmad’s and Priya’s under preferredZones.</p>
</div>
</div>'''
    return slide("p5-load", eyebrow=P5, tags=[CHECKPOINT, turn("5.1", "5.3"), run("5.1")],
                 title="Back to the end of Part 4", body=body, notes="""
Your turn: 5.1 to 5.3, about five minutes. 5.1 is for anyone who skipped a cell or whose Colab restarted; running it again does no harm. The films from Part 4 are gone: this part is all RideLink.""")


@slide_fn
def p5_admin(C, O):
    body = f'''
{panel_code(C["5.2"], lang="mongo")}
<div class="cols">
{panel_docs(O["5.2"], width=60)}
<div class="grow stack">
<p class="note good">The promotions read asks for role: passenger, so a new role never reaches it.</p>
</div>
</div>'''
    return slide("p5-admin", eyebrow=P5, tags=[run("5.2")],
                 title="A new kind of user: a corporate admin", body=body, notes="""
RideLink starts selling rides to companies: a company’s admin books rides for its staff. Grace Lim is the first, with a new role and a company field. No other profile changed. The second statement is the promotions read from 2.5, unchanged: it still returns the three passengers. Sarah has 2890 points now, after 2.6.""")


@slide_fn
def p5_home(C, O):
    body = f'''
<div class="cols">
{panel_code(C["5.3"], lang="py")}
<div class="grow stack">
{panel_out(O["5.3"], cls="fragment")}
<p class="note bad fragment">The strict reader expected a fixed list of roles.</p>
</div>
</div>'''
    return slide("p5-home", eyebrow=P5, tags=[run("5.3"), ASK],
                 title="Grace’s role is new. What will each reader do?", body=body, notes="""
The app opens on a home screen chosen by the role. Two ways to write the lookup: square brackets, or .get with a default. Ask what each will print for Grace, then reveal. The strict one fails with a KeyError, which the cell catches and prints. Nothing warned the team that wrote it: Grace’s profile was saved without a complaint.""")


@slide_fn
def p5_role(C, O):
    body = '''
<p class="note good">Promotions asks for role: passenger, so Grace never reaches it.</p>
<p class="note bad">The strict reader expected passenger, driver or merchant, and failed on Grace.</p>
<p class="note good">The tolerant reader keeps a default for roles it does not know.</p>
<p class="note">So a contract should say whether a list of values may grow. Part 4: a contract also says what readers may not rely on.</p>'''
    return slide("p5-role", eyebrow=P5, title="A new value breaks readers that expect a fixed list", body=body, notes="""
Adding a value looks like an addition, so it looks safe; it is safe only for readers written to expect new values. If the contract says the list of roles may grow, the home screen team knows to keep a default. A validator with a fixed list of roles would reject Grace’s profile outright: Part 6 comes back to that. The 06 lab’s question 3(e) asks the same thing.""")


@slide_fn
def p5_expand(C, O):
    body = f'''
<p class="lede">The profile team still wants serviceAreas. Step 1: every driver gets both names, with the same zones.</p>
<div class="cols">
{panel_code(C["5.4"], lang="mongo")}
<div class="grow stack">
{panel_out(O["5.4"])}
<p class="note">schemaVersion&#160;2 marks a profile that has the new name. No schemaVersion means version 1.</p>
</div>
</div>'''
    return slide("p5-expand", eyebrow=P5, tags=[turn("5.4", "5.7"), run("5.4")],
                 title="Step 1, expand: give every driver both names", body=body, notes="""
Your turn: 5.4 to 5.7, about six minutes. The first update copies preferredZones into serviceAreas for Ahmad and Priya; the second copies Daniel’s serviceAreas into preferredZones. The square brackets make each update a pipeline, as in Part 3’s aggregate, so a value starting with a dollar sign is the document’s own field. From now on, the sign-up screen writes both names too.""")


@slide_fn
def p5_look(C, O):
    body = f'''
<div class="cols">
{panel_code(C["5.5"], lang="mongo")}
{panel_docs(O["5.5"], width=60)}
</div>
<p class="note good">Daniel now has both names, with the same zones, and schemaVersion&#160;2. Ahmad and Priya got serviceAreas the same way.</p>'''
    return slide("p5-look", eyebrow=P5, tags=[run("5.5")],
                 title="Daniel’s profile now carries both names", body=body, notes="""
Compare with 4.7, where Daniel had serviceAreas only. The new field sits at the end of preferences: MongoDB keeps fields in the order they were added, and no reader should rely on that order.""")


@slide_fn
def p5_both(C, O):
    old, new = _results(O["5.6"])
    body = f'''
<div class="cols">
{panel_code(C["5.6"], lang="mongo")}
<div class="grow stack">
{panel_docs(old, width=60, cls="fragment", label="Old name")}
{panel_docs(new, width=60, cls="fragment", label="New name")}
</div>
</div>
<p class="note good fragment">Both find Ahmad and Daniel. The rides team can switch whenever it is ready.</p>'''
    return slide("p5-both", eyebrow=P5, tags=[run("5.6"), ASK],
                 title="Step 2, readers switch: who does each query find?", body=body, notes="""
The first query is the rides team’s query from 4.5, unchanged; the second uses the new name. Ask which drivers each will find, then reveal. Daniel is back. Point out that Ahmad gained two fields, serviceAreas and schemaVersion, and the old query did not notice: it reads only the fields it names. That is the other half of a tolerant reader.""")


@slide_fn
def p5_contract(C, O):
    chunks = _results(O["5.7"])
    assert len(chunks) == 2 and chunks[0].startswith("Matched:"), chunks
    update, old = chunks[0].split("\n", 1)
    body = f'''
<div class="cols">
{panel_code(C["5.7"], lang="mongo")}
<div class="grow stack">
{panel_out(update)}
{panel_docs(old, width=60, label="Old name")}
{panel_docs(chunks[1], width=60, label="New name")}
</div>
</div>
<p class="note warn">A reader still on the old name now finds no drivers. Contract only once every reader has switched.</p>'''
    return slide("p5-contract", eyebrow=P5, tags=[run("5.7")],
                 title="Step 3, contract: remove the old name", body=body, notes="""
The update removes preferredZones only from profiles marked schemaVersion 2, which are known to have serviceAreas, so no profile loses its zones. In real life this step waits until every team has confirmed the switch, often weeks later; the lecture runs it now.""")


@slide_fn
def p5_steps(C, O):
    cards = "".join(f'<div class="card"><h3>{esc(step_name)}</h3><p class="body">{_plain(what)}</p></div>'
                    for step_name, what, _ in STEPS)
    body = f'''
<div class="cards">
{cards}
</div>
<p class="note bad">$rename would do it in one step: every reader of preferredZones would lose every driver at once.</p>
<p class="note good">A reader that ignores fields it does not use never noticed the new ones.</p>'''
    return slide("p5-steps", eyebrow=P5, title="A rename in three steps: expand, switch, contract", body=body, notes="""
At no point did a reader break: during expand and the switch, both names work; the contract step waits until nobody reads the old one. The cost is time and a few extra writes, and someone has to know who the readers are, which is Part 4’s contract again. With $rename, it would be Daniel’s case from Part 4, for every driver at once.""")


@slide_fn
def p5_summary(C, O):
    body = '''
<div class="cards two">
<div class="card"><h3>Safe depends on the reader</h3><p class="body">Adding breaks only readers that read every field, or expect a fixed list.</p></div>
<div class="card"><h3>Tolerant readers</h3><p class="body">Read only the fields they use; keep a default for values they do not know.</p></div>
<div class="card"><h3>Expand, switch, contract</h3><p class="body">A rename in three steps, none of which breaks a reader.</p></div>
<div class="card"><h3>schemaVersion</h3><p class="body">Records which shape a profile is in, so a change can pick out the right profiles.</p></div>
</div>
<p class="note">Nothing stops an old version of the app from saving preferredZones tomorrow. Part 6: where should the contract be checked?</p>'''
    return slide("p5-summary", eyebrow=P5, title="What Part 5 showed", body=body, notes="""
Every safeguard in this part lives in the readers and in the profile team’s discipline; the database checked nothing. Part 6 asks where the contract should be checked: in the API, in the database with a validator, or in the other teams’ tests.""")
