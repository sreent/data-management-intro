"""Part 6 — Where should the contract be checked?"""
import json

from kit import (CELLS, SECTIONS, slide_fn, md, code, check, block, step, expect, answer,
                 panel_code, panel_out, panel_docs, turn, run, ASK, CHECKPOINT, slide, esc)
from part5 import NEW_MATCH, _plain, _table
from seed import SITI

SECTIONS["s6"] = {"description": "Part 6: where the contract is checked: in the database with a $jsonSchema "
                                 "validator, warn before error, in the API, and in the readers’ tests; and a "
                                 "payment to another company, where both sides check",
                  "start": "p6-title"}

# Where a check can sit: the notebook's table and slide p6-where
PLACES = [
    ("The API", "the profile team's service, which the apps call", "on each request, before it saves anything"),
    ("The database", "MongoDB, with a `$jsonSchema` validator", "on every write, whoever sends it"),
    ("The readers' tests", "each team that reads the profile", "in the profile team's build, before each release"),
]

# 6.2: Siti signs up with an old version of the app (seed-data.md, Walkthrough 8)
OLD_SIGN_UP = '''db.users.insertMany([
  {"userId": "driver-5585", "displayName": "Siti Rahman",
   "role": "driver", "driverType": "grabcar",
   "vehicle": {"make": "Toyota", "model": "Vios", "year": 2019,
               "plateNumber": "SLA5678C", "vehicleType": "standard"},
   "preferences": {"maxDistance": 10,
                   "preferredZones": ["central", "west"],
                   "autoAccept": false}}
])'''
# the cell inserts seed.SITI, field for field and in the same order, so checkpoint(7) can replay it
assert json.dumps(json.loads(OLD_SIGN_UP[len("db.users.insertMany("):-1])) == json.dumps([SITI])

# 6.3: the contract as JSON Schema ("type", which MongoDB and Python's jsonschema both read),
# with the three roles of resources/ridelink/schema.md, section 6; then the profiles that break it
AUDIT = '''
PROFILE_CONTRACT = {
    "required": ["userId", "role"],
    "properties": {
        "userId": {"type": "string"},
        "role": {"enum": ["passenger", "driver", "merchant"]},
        "preferences": {
            "required": ["serviceAreas"],
            "properties": {"serviceAreas": {"type": "array"}},
        },
    },
}

broken = {"$nor": [{"$jsonSchema": PROFILE_CONTRACT}]}
for profile in db.users.find(broken):
    print(profile["displayName"], "breaks the contract")
'''

# 6.4: corporate_admin joins the list; the validator goes on in warn mode; Siti's old app saves
# her new maximum distance (checkpoint(7) replays it as $set preferences.maxDistance: 15)
WARN = '''
PROFILE_CONTRACT["properties"]["role"]["enum"] = [
    "passenger", "driver", "merchant", "corporate_admin"]
db.command("collMod", "users",
           validator={"$jsonSchema": PROFILE_CONTRACT},
           validationAction="warn")

old_app = {"maxDistance": 15,
           "preferredZones": ["central", "west"],
           "autoAccept": False}
result = db.users.update_one(
    {"userId": "driver-5585"},
    {"$set": {"preferences": old_app}})
print("Profiles saved:", result.modified_count)
print("Log:", last_warning())
'''

# 6.5: Siti's profile is fixed; checkpoint(7) replays the same update
FIX = '''
%%mongodb
db.users.updateOne(
  {"userId": "driver-5585"},
  {"$rename": {"preferences.preferredZones": "preferences.serviceAreas"},
   "$set": {"schemaVersion": 2}})
''' + NEW_MATCH

# 6.6: error mode; the old app's next write is rejected
ERROR = '''
from pymongo.errors import WriteError

print("Profiles that break the contract:",
      db.users.count_documents(broken))
db.command("collMod", "users", validationAction="error")

old_app = {"maxDistance": 15,
           "preferredZones": ["central", "west", "east"],
           "autoAccept": False}
try:
    db.users.update_one({"userId": "driver-5585"},
                        {"$set": {"preferences": old_app}})
    print("Saved")
except WriteError as error:
    print("Rejected:", error.details["errmsg"])
'''

# 6.7: a sketch of the profile team's API, checking with the same contract before it saves
API = '''
from jsonschema import validate, ValidationError

def save_preferences(user_id, preferences):
    profile = db.users.find_one({"userId": user_id})
    profile["preferences"] = preferences
    try:
        validate(profile, PROFILE_CONTRACT)
    except ValidationError as error:
        return "400 Bad Request: " + error.message
    db.users.update_one(
        {"userId": user_id},
        {"$set": {"preferences": preferences}})
    return "200 OK"

print(save_preferences("driver-5585", old_app))
'''

STEPS = [
    ("1. Warn", "Every write is saved; MongoDB logs each one that breaks the contract."),
    ("2. Fix", "The contract where it is wrong (Grace's role), and the data where it is wrong (Siti's zones)."),
    ("3. Error", "A write that breaks the contract is rejected."),
]

# What each check catches: the notebook's table and slide p6-catches
CATCHES = [
    ("The API", "A bad request from an app, and it can say why",
     "A write that skips the API: a script, a data fix, another service"),
    ("The database", "A write that breaks the contract, whoever sends it",
     "A change to the contract itself, like Part 4's rename"),
    ("The readers' tests", "A change that breaks a reader, before it ships", "Bad data from an old app"),
]

CELLS.extend([
    md(r'''
---

## Part 6 — Where should the contract be checked? (~20 min)

Nothing in Part 5 stops an old version of the app from saving `preferredZones` again. The contract can be checked in three places:

''' + _table(("Where", "Who runs the check", "When"), PLACES) + r'''

This part runs the database's check, then the API's, and then asks what each one catches. It ends with a payment to another company, where both sides check.
'''),
    block("6.1", "6.4", "The database checks the contract"),
    step("6.1", "Rebuild the database (Part 6 checkpoint)",
         body="`checkpoint(6)` rebuilds RideLink's data as it stands at the end of Part 5: the plans, Sarah's rides, "
              "and 9 users, with Daniel and Grace. Every driver's zones are under `serviceAreas` now. Run it if you "
              "skipped a cell or your Colab restarted."),
    code("checkpoint(6)", label="6.1"),
    expect("`Checkpoint: start of Part 6`, then `plans: 4 documents`, `rides: 5 documents` and `users: 9 documents`."),

    step("6.2", "Siti signs up with an old version of the app",
         body="Siti Rahman's phone still runs a version of the driver app from before the rename: apps update when "
              "their users choose to. She signs up as a GrabCar driver, with a standard car, for the central and west "
              "zones, and her old app saves her zones as `preferredZones`. Nothing checks what it sends. The cell "
              "saves her profile, then runs the rides team's query, which reads `serviceAreas` since Part 5."),
    code("%%mongodb\n" + OLD_SIGN_UP + "\n" + NEW_MATCH, label="6.2"),
    expect("`Inserted 1 document(s)`, then Ahmad and Daniel. Siti drives a standard car in central, and the rides "
           "team's query misses her, as it missed Daniel in Part 4. This time the old name is the wrong one."),

    step("6.3", "Write the contract as JSON Schema, and find the profiles that break it",
         body="The profile team writes down the part of the contract that a machine can check, as **JSON Schema**: "
              "every profile has a `userId`, which is text, and a `role`, from a list; a profile with `preferences` "
              "has `serviceAreas` in them, as a list. The roles are the three in RideLink's schema document "
              "(`resources/ridelink/schema.md`, section 6). Before a check rejects anything, the team checks the data "
              "it already has. In a query, `$jsonSchema` matches the documents that keep the contract, and `$nor` "
              "turns it round, to find the ones that break it.",
         ask="Which profiles will break the contract?"),
    code(AUDIT, label="6.3"),
    answer("**Grace and Siti.** `Grace Lim breaks the contract`, then `Siti Rahman breaks the contract`. Siti's "
           "profile is wrong: her zones are under `preferredZones`. Grace's profile is right, and the contract is out "
           "of date: the list of roles grew in 5.2, and nobody added `corporate_admin` to it. A validator with that "
           "list would have rejected Grace's sign-up, which is question 3(e) in the 06 lab."),

    step("6.4", "Fix the contract, and switch it on in warn mode",
         body="The list of roles gets `corporate_admin`. Then `collMod` puts the contract on the `users` collection "
              "as a **validator**. `%%mongodb` has no `collMod`, so the cell uses PyMongo's `db`, from the Helpers "
              "cell. With `validationAction=\"warn\"`, MongoDB saves a write that breaks the contract, and writes a "
              "warning to its log. Then Siti's old app saves her preferences, with a new maximum distance, and "
              "`last_warning()`, also from the Helpers cell, prints the last validation warning in MongoDB's log."),
    code(WARN, label="6.4"),
    expect("`Profiles saved: 1`, then `Log: Document would fail validation (driver-5585)`. Siti's app still works, "
           "and the log names her profile, so the team can see which app still saves the old name."),
    md(r'''
**Warn before error.** Switching a check on is itself a change, and it can break someone: in error mode with the old list of roles, Grace could not have signed up, or saved any change to her profile. Warn mode saves every write and logs each one that breaks the contract, so the team finds out what breaks it without breaking anyone. Then it fixes what the log shows, and only then rejects:

''' + _table(("Step", "What happens"), STEPS) + r'''

It is the same idea as Part 5's expand, switch, contract: a change that could break someone goes in steps.
'''),

    block("6.5", "6.7", "Reject bad writes, and check in the API"),
    step("6.5", "Fix Siti's profile",
         body="Siti's is the one profile left with `preferredZones`. No reader uses the old name any more, so a "
              "`$rename` is safe now; her profile also gets `schemaVersion: 2`. Then the cell runs the rides team's "
              "query again."),
    code(FIX, label="6.5"),
    expect("`Matched: 1, Modified: 1`, then Ahmad, Daniel and Siti."),

    step("6.6", "Switch to error mode",
         body="The cell counts the profiles that break the contract, which should be none now, and switches the "
              "validator to `validationAction=\"error\"`. Then Siti's old app saves her preferences again: she adds "
              "the east zone.",
         ask="What will happen to Siti's write?"),
    code(ERROR, label="6.6"),
    answer("**MongoDB rejects it:** `Profiles that break the contract: 0`, then `Rejected: Document failed "
           "validation`. Her old app sent the whole `preferences` object, with `preferredZones` and no "
           "`serviceAreas`, which the contract does not allow, so nothing changed: her zones are still `central` "
           "and `west`. The database refuses the write but does not say why, so Siti's app has nothing useful to "
           "show her. (MongoDB 4.4, which the setup installs, gives no reason; versions 5.0 and later add one.)"),

    step("6.7", "Check in the API, with the same contract",
         body="The app does not write to MongoDB itself: it calls the profile team's API, which saves the profile. "
              "`save_preferences` is a sketch of one call. It checks the profile it would save against the same "
              "`PROFILE_CONTRACT`, with Python's `jsonschema` library, before it writes anything, and answers with an "
              "HTTP status, as an API does. The cell sends the request from Siti's old app."),
    code(API, label="6.7"),
    expect("`400 Bad Request: 'serviceAreas' is a required property`. The API says what is wrong, so the old app can "
           "ask Siti to update it. A request from the updated app, with `serviceAreas`, passes the check and is saved."),
    md(r'''
### What each check catches

''' + _table(("Check", "Catches", "Misses"), CATCHES) + r'''

So teams use all three. The database's validator is the backstop: when the API checks first, it should never fire.

**The readers' tests.** Neither the API nor the database would have caught Part 4's rename. Both check the contract as the profile team writes it, and in Part 4 the profile team chose `serviceAreas` on purpose, so its validator would have accepted Daniel. Only the rides team knew that its query read `preferredZones`. A **consumer test** writes that down: the rides team writes a test of what it reads (a standard car in central must be found), and the profile team runs every reader's tests in its build, before each release. In Part 4, that test would have failed before the new sign-up screen shipped. This is called consumer-driven contract testing; Pact is one tool for it.

### Across companies, both sides check

To charge a fare, RideLink's payments team sends a `ChargeRequest` to a payment gateway, which is another company. The gateway publishes the contract, in JSON Schema. Neither company can read the other's code or run its tests, so each checks every message at its own door:

- **The gateway checks RideLink's request**, and refuses one that breaks its contract.
- **RideLink checks its request before sending it**, so a mistake is caught before any money can move.
- **RideLink checks what comes back.** The gateway's replies, and the messages it sends later (webhooks), are input from outside, so RideLink checks them before acting on them.

The 06 lab writes the `ChargeRequest` contract and runs RideLink's check. Topic 7 does the same between companies with XML: e-invoices, checked on both sides against an XSD that a standards body publishes.

### What Part 6 showed

- **Check the data first.** In a query, `$jsonSchema` finds the documents that break a contract, before anything is rejected.
- **Warn, fix, then error.** Warn mode logs bad writes without breaking anyone; error mode rejects them.
- **Three places.** The API checks each request and says why; the database checks every write, whoever sends it; the readers' tests catch the owner's own changes before they ship.
- **Across companies, both sides check** every message against the published contract.

Part 7 asks when a document store is the wrong choice, and looks at indexes, which the 06 lab uses.
'''),
    check(r'''
_names = ["plans", "rides", "users"]
_built = {name: list(db[name].find({}, {"_id": 0})) for name in _names}
checkpoint(7)
_rebuilt = {name: list(db[name].find({}, {"_id": 0})) for name in _names}
print("checkpoint(7) rebuilds the end of Part 6:", repr(_built) == repr(_rebuilt))
''', label="check-7"),
])

P6 = "Part 6 · Checking the contract"


def _box(name, what, main=False):
    return (f'<div class="tbl{" main" if main else ""}"><p class="tname">{name}</p>'
            f'<p class="what">{what}</p></div>')


def _arrow(kind, label):
    return f'<div class="link"><x-shape kind="{kind}" class="arrow"></x-shape><p class="linklabel">{label}</p></div>'


@slide_fn
def p6_title(C, O):
    body = '''
<p class="eyebrow">Part 6 · 20 min</p>
<h1>Where should the contract be checked?</h1>
<p class="lede">In the database, in the API and in the readers’ tests; and a payment to another company, where both sides check.</p>'''
    return slide("p6-title", body=body, cls="opener", footer=False, notes="""
Part 5 ended with a gap: nothing stops an old version of the app from saving preferredZones. This part checks the contract in three places, starting with MongoDB’s own check, and ends with a case where both sides check: a payment to another company.""")


@slide_fn
def p6_where(C, O):
    body = f'''
<div class="schema">
{_box("Driver app", "old and new versions")}
{_arrow("arrow-right", "sends")}
{_box("Profile API", "the profile team’s service", main=True)}
{_arrow("arrow-right", "saves")}
{_box("users", "in MongoDB", main=True)}
{_arrow("arrow-right", "read by")}
{_box("Readers", "rides, promotions, home screen", main=True)}
</div>
<div class="cards">
<div class="card"><h3>The API</h3><p class="body">The profile team’s service checks each request before it saves anything.</p></div>
<div class="card"><h3>The database</h3><p class="body">A $jsonSchema validator checks every write, whoever sends it.</p></div>
<div class="card"><h3>The readers’ tests</h3><p class="body">Each team that reads the profile tests what it reads, before each release of the profile.</p></div>
</div>'''
    return slide("p6-where", eyebrow=P6, title="Three places to check the contract", body=body, notes="""
The boxes with a blue edge are where a check can sit, and each is run by a different team: the profile team runs the API and the database’s validator; each reading team writes its own tests. We start with the database, MongoDB’s own check, then the API, then the readers’ tests. Part 5’s tolerant reader is one more safeguard, inside each reader’s own code.""")


@slide_fn
def p6_load(C, O):
    body = f'''
<div class="cols">
{panel_code(C["6.1"], lang="py", cls="w-small")}
{panel_out(O["6.1"])}
<div class="grow stack">
<p class="note">users: the 7 from the seed, Daniel (4.6) and Grace (5.2).</p>
<p class="note">Every driver’s zones are under serviceAreas now.</p>
</div>
</div>'''
    return slide("p6-load", eyebrow=P6, tags=[CHECKPOINT, turn("6.1", "6.4"), run("6.1")],
                 title="Back to the end of Part 5", body=body, notes="""
Your turn: 6.1 to 6.4, about six minutes. 6.1 is for anyone who skipped a cell or whose Colab restarted; running it again does no harm.""")


@slide_fn
def p6_siti(C, O):
    body = f'''
<div class="cols">
{panel_code(C["6.2"], lang="mongo")}
{panel_docs(O["6.2"], width=60)}
</div>
<p class="note bad">Siti drives a standard car in central, and the rides team’s query misses her: her old app saved preferredZones.</p>'''
    return slide("p6-siti", eyebrow=P6, tags=[run("6.2")],
                 title="Siti signs up with an old version of the app", body=body, notes="""
Apps update when their users choose to, so some phones still run versions from before the rename. 5.7 removed preferredZones from the data, not from the old apps. This is Daniel’s case from Part 4 the other way round: now the old name is the wrong one. Nothing checked what her app sent.""")


@slide_fn
def p6_audit(C, O):
    body = f'''
<div class="cols">
{panel_code(C["6.3"], lang="py")}
<div class="grow stack">
{panel_out(O["6.3"], cls="fragment")}
<p class="note warn fragment">Grace’s profile is right. The list of roles is out of date.</p>
<p class="note bad fragment">Siti’s profile is wrong: preferredZones, not serviceAreas.</p>
</div>
</div>'''
    return slide("p6-audit", eyebrow=P6, tags=[run("6.3"), ASK],
                 title="Which profiles break the contract?", body=body, notes="""
The profile team writes down the part of the contract a machine can check, as JSON Schema. The three roles come from RideLink’s schema document, section 6, written before Part 5. In a query, $jsonSchema matches the documents that keep the contract; $nor finds the rest. Ask which profiles will break it, then reveal. Most will say Siti; Grace is the surprise, and the 06 lab’s question 3(e). It says type, not MongoDB’s bsonType: MongoDB reads both, and Python’s jsonschema reads type, so 6.7 can use the same dictionary.""")


@slide_fn
def p6_warn(C, O):
    body = f'''
<div class="cols">
{panel_code(C["6.4"], lang="py")}
<div class="grow stack">
{panel_out(O["6.4"])}
<p class="note good">Siti’s write is saved: her app still works.</p>
<p class="note">The log names her profile, so the team can see which app still saves the old name.</p>
</div>
</div>'''
    return slide("p6-warn", eyebrow=P6, tags=[run("6.4")],
                 title="Warn mode: the write is saved, and logged", body=body, notes="""
corporate_admin joins the list of roles, then collMod puts the contract on the users collection, in warn mode. %%mongodb has no collMod, so this is PyMongo, with the db from the Helpers cell. last_warning, also from the Helpers cell, reads MongoDB’s own log with the getLog command and returns the last validation warning.""")


@slide_fn
def p6_order(C, O):
    cards = "".join(f'<div class="card"><h3>{esc(name)}</h3><p class="body">{_plain(what)}</p></div>'
                    for name, what in STEPS)
    body = f'''
<div class="cards">
{cards}
</div>
<p class="note bad">Straight to error mode, with the old list of roles, Grace could not have signed up.</p>
<p class="note">Switching a check on is itself a change that can break someone, so it goes in steps.</p>'''
    return slide("p6-order", eyebrow=P6, title="Warn, fix, then error", body=body, notes="""
The same idea as Part 5’s expand, switch, contract: a change that could break someone goes in steps. In a real database, warn mode runs for days or weeks while the team reads the log. With the old list in error mode, every later change to Grace’s profile would have been rejected too.""")


@slide_fn
def p6_fix(C, O):
    body = f'''
<div class="cols">
{panel_code(C["6.5"], lang="mongo")}
{panel_docs(O["6.5"], width=60)}
</div>
<p class="note good">No reader uses preferredZones any more, so a $rename breaks nobody now.</p>'''
    return slide("p6-fix", eyebrow=P6, tags=[turn("6.5", "6.7"), run("6.5")],
                 title="Fix Siti’s profile: a $rename is safe now", body=body, notes="""
Your turn: 6.5 to 6.7, about five minutes. Part 5 said $rename would break every reader of preferredZones at once; now there are none. In a real database, the log from warn mode would list every profile like Siti’s; here there is one. She now gets rides.""")


@slide_fn
def p6_error(C, O):
    body = f'''
<div class="cols">
{panel_code(C["6.6"], lang="py")}
<div class="grow stack">
{panel_out(O["6.6"], cls="fragment")}
<p class="note bad fragment">Rejected, but without a reason: Siti’s app has nothing to show her.</p>
</div>
</div>'''
    return slide("p6-error", eyebrow=P6, tags=[run("6.6"), ASK],
                 title="Error mode: what happens to Siti’s write now?", body=body, notes="""
No profile breaks the contract, so the team switches to error mode. Her old app sends the whole preferences object, with preferredZones and no serviceAreas. Ask what will happen, then reveal. Nothing changes: her zones stay central and west. MongoDB 4.4, which the setup installs, gives no reason; versions 5.0 and later add one, but even then the reason reaches the app only if someone passes it on.""")


@slide_fn
def p6_api(C, O):
    body = f'''
<div class="cols">
{panel_code(C["6.7"], lang="py")}
<div class="grow stack">
{panel_out(O["6.7"])}
<p class="note good">The API answers with the reason, so the old app can ask Siti to update it.</p>
<p class="note">One contract, two checks: MongoDB and jsonschema read the same dictionary.</p>
</div>
</div>'''
    return slide("p6-api", eyebrow=P6, tags=[run("6.7")],
                 title="The API checks first, and says why", body=body, notes="""
The app never writes to MongoDB itself: it calls the profile team’s API. save_preferences is a sketch of one call: it checks the profile it would save, with the jsonschema library, and reaches the update only if the check passes. 400 tells the app that its request was wrong, and why. A request from the updated app, with serviceAreas, passes and is saved. The validator stays on behind the API, for every write that does not come through it.""")


@slide_fn
def p6_tests(C, O):
    body = '''
<div class="cards">
<div class="card"><h3>The validator is the profile team’s</h3><p class="body">In Part 4 the profile team chose serviceAreas on purpose. Its validator would have accepted Daniel.</p></div>
<div class="card"><h3>Only the readers know what they read</h3><p class="body">The rides team’s query read preferredZones; none of the profile team’s checks knew it.</p></div>
<div class="card"><h3>A consumer test</h3><p class="body">The rides team writes a test of what it reads. The profile team runs it in its build, before each release.</p></div>
</div>
<p class="note good">In Part 4, that test would have failed before the new sign-up screen shipped, and Daniel would never have gone missing.</p>'''
    return slide("p6-tests", eyebrow=P6, title="Neither check would have caught Part 4’s rename", body=body, notes="""
The API and the database check the contract as the profile team writes it; in Part 4 the profile team changed the contract itself. The rides team’s test can be as small as: a standard car in central is found by our query. This is consumer-driven contract testing; Pact is one tool for it. The readers write the tests; the owner runs them.""")


@slide_fn
def p6_catches(C, O):
    rows = "".join(f"<tr><td>{_plain(a)}</td><td>{_plain(b)}</td><td>{_plain(c)}</td></tr>"
                   for a, b, c in CATCHES)
    body = f'''
<table class="t">
<tr class="thead"><th style="width:22%">Check</th><th style="width:36%">Catches</th><th style="width:42%">Misses</th></tr>
{rows}
</table>
<p class="note">So teams use all three. The database is the backstop: when the API checks first, its validator should never fire.</p>'''
    return slide("p6-catches", eyebrow=P6, title="Each check catches a different mistake", body=body, notes="""
Read the Misses column: each check’s gap is covered by another. A script or a data fix that writes straight to MongoDB skips the API, which is why the validator stays on. The order matters too: the cheap check at the door first, the database as the floor under it.""")


@slide_fn
def p6_gateway(C, O):
    body = f'''
<div class="schema">
{_box("RideLink", "the payments team", main=True)}
<div class="link wide">
<p class="linklabel">ChargeRequest</p>
<x-shape kind="arrow-right" class="arrow"></x-shape>
<x-shape kind="arrow-left" class="arrow"></x-shape>
<p class="linklabel">replies, webhooks</p>
</div>
{_box("Payment gateway", "another company", main=True)}
</div>
<div class="cards">
<div class="card"><h3>The gateway checks our request</h3><p class="body">It refuses a request that breaks the contract it publishes.</p></div>
<div class="card"><h3>We check before we send</h3><p class="body">A mistake is caught before any money can move.</p></div>
<div class="card"><h3>We check what comes back</h3><p class="body">Replies and webhooks come from outside: we check them before acting on them.</p></div>
</div>
<p class="note">Neither company can run the other’s tests: the published contract is all they share.</p>
<p class="note">Topic 7: contracts between companies, written in XML.</p>'''
    return slide("p6-gateway", eyebrow=P6, title="Across companies, both sides check", body=body, notes="""
To charge a fare, RideLink’s payments team sends a ChargeRequest to a payment gateway, which is another company. Inside RideLink, the rides team can put a test in the profile team’s build; across companies nobody can, so each side checks every message at its own door. A webhook is the gateway calling RideLink back later, for example when a charge settles. The 06 lab writes the ChargeRequest’s contract in JSON Schema, with the amount as text such as "18.50", the currency from a list and a card token, never a card number, and runs RideLink’s check. Topic 7 does the same between companies with XML: e-invoices, checked on both sides against an XSD that a standards body publishes.""")


@slide_fn
def p6_summary(C, O):
    body = '''
<div class="cards two">
<div class="card"><h3>Check the data first</h3><p class="body">In a query, $jsonSchema finds the profiles that break the contract, before anything is rejected.</p></div>
<div class="card"><h3>Warn, fix, then error</h3><p class="body">Warn mode logs bad writes without breaking anyone; error mode rejects them.</p></div>
<div class="card"><h3>Three places</h3><p class="body">The API says why; the database catches every writer; the readers’ tests catch the owner’s own changes.</p></div>
<div class="card"><h3>Across companies</h3><p class="body">Both sides check every message against the published contract.</p></div>
</div>
<p class="note">Part 7: when is a document store the wrong choice? And indexes, which the 06 lab uses.</p>'''
    return slide("p6-summary", eyebrow=P6, title="What Part 6 showed", body=body, notes="""
Parts 4 to 6 in one line: write the contract down, change it in steps, and check it where each mistake can be caught. Part 7 steps back: when a document store is the wrong choice at all, one slide on indexes for the lab, and what comes after Topic 6.""")
