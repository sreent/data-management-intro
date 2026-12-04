"""Part 5 — Where should the contract be checked?"""
import json

from kit import (CELLS, SECTIONS, slide_fn, md, code, block, step, expect, answer,
                 panel_code, panel_out, panel_docs, turn, run, ASK, CHECKPOINT, slide, recap,
                 blank_code, fill_answer, panel_answer, FILL)
from part4 import NEW_MATCH, _plain, _table
from seed import SITI

SECTIONS["s5"] = {"description": "Part 5: where the contract is checked: the data first, then the database with a "
                                 "$jsonSchema validator, the API, and the readers’ tests; and a payment to another "
                                 "company, where both sides check",
                  "start": "p5-title"}

# Where a check can sit: the notebook's table, and the lede of slide p5-title
PLACES = [
    ("The API", "the profile team's service, which the apps call", "on each request, before it saves anything"),
    ("The database", "MongoDB, with a `$jsonSchema` validator", "on every write, whoever sends it"),
    ("The readers' tests", "each team that reads the profile", "in the profile team's build, before each release"),
]

# 5.2: Siti signs up with an old version of the app (seed-data.md, Walkthrough 8)
OLD_SIGN_UP = '''db.users.insertMany([
  {"userId": "driver-5585", "displayName": "Siti Rahman",
   "role": "driver", "driverType": "grabcar",
   "vehicle": {"make": "Toyota", "model": "Vios", "year": 2019,
               "plateNumber": "SLA5678C", "vehicleType": "standard"},
   "preferences": {"maxDistance": 10,
                   "preferredZones": ["central", "west"],
                   "autoAccept": false}}
])'''
# the cell inserts seed.SITI, field for field and in the same order
assert json.dumps(json.loads(OLD_SIGN_UP[len("db.users.insertMany("):-1])) == json.dumps([SITI])

# 5.3: the contract as JSON Schema ("type", which MongoDB and Python's jsonschema both read),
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
# 5.3's blanks: the zones' name, required and a list
assert AUDIT.count('"serviceAreas"') == 2
AUDIT_BLANKS = AUDIT.replace('"serviceAreas"', '"___"')

# 5.4: Siti's profile is fixed
FIX = '''
%%mongodb
db.users.updateOne(
  {"userId": "driver-5585"},
  {"$rename": {"preferences.preferredZones": "preferences.serviceAreas"},
   "$set": {"schemaVersion": 2}})
''' + NEW_MATCH

# 5.5: the contract goes on the users collection as a validator, in error mode; the old app's
# next write is rejected
ERROR = '''
from pymongo.errors import WriteError

print("Profiles that break the contract:",
      db.users.count_documents(broken))
db.command("collMod", "users",
           validator={"$jsonSchema": PROFILE_CONTRACT},
           validationAction="error")

old_app = {"maxDistance": 10,
           "preferredZones": ["central", "west", "east"],
           "autoAccept": False}
try:
    db.users.update_one({"userId": "driver-5585"},
                        {"$set": {"preferences": old_app}})
    print("Saved")
except WriteError as error:
    print("Rejected:", error.details["errmsg"])
'''

# 5.6: a sketch of the profile team's API, checking with the same contract before it saves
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

# What each check catches: the notebook's table and slide p5-catches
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

## Part 5 — Where should the contract be checked? (~22 min)

Nothing in Part 4 stops an old version of the app from saving `preferredZones` again. The contract can be checked in three places:

''' + _table(("Where", "Who runs the check", "When"), PLACES) + r'''

This part checks the data the profile team already has, then switches on the database's check, then the API's, and asks what each one catches. It ends with a payment to another company, where both sides check.
'''),
    block("5.1", "5.3", "Find the profiles that break the contract"),
    step("5.1", "Rebuild the database (Part 5 checkpoint)",
         body="`checkpoint(5)` rebuilds RideLink's data as it stands at the end of Part 4: the plans, Sarah's rides, "
              "and 8 users, the 7 from the seed and Daniel. Every driver's zones are under `serviceAreas` now. "
              "Run it if you skipped a cell or your Colab restarted. If your Colab restarted, run the Setup cells "
              "first. After the checkpoint, run this part's cells in order up to where the class is."),
    code("checkpoint(5)", label="5.1"),
    expect("`Checkpoint: start of Part 5`, then `plans: 4 documents`, `rides: 5 documents` and `users: 8 documents`."),

    step("5.2", "Siti signs up with an old version of the app",
         body="Siti Rahman's phone still runs a version of the driver app from before the rename: apps update when "
              "their users choose to. She signs up as a GrabCar driver, with a standard car, for the central and west "
              "zones, and her old app saves her zones as `preferredZones`. Nothing checks what it sends. The cell "
              "saves her profile, then runs the rides team's query, which reads `serviceAreas` since Part 4."),
    code("%%mongodb\n" + OLD_SIGN_UP + "\n" + NEW_MATCH, label="5.2"),
    expect("`Inserted 1 document(s)`, then Ahmad and Daniel. Siti drives a standard car in central, and the rides "
           "team's query misses her, as it missed Daniel in 4.3. This time the old name is the wrong one. "
           "(If you run the cell twice, Siti is saved twice: run 5.1 to start Part 5 again.)"),

    step("5.3", "Write the contract as JSON Schema, and find the profiles that break it",
         body="The profile team writes down the part of the contract that a machine can check, as **JSON Schema**: "
              "every profile has a `userId`, which is text, and a `role`, from a list; a profile with `preferences` "
              "has the driver's zones in them, as a list. The roles are the three in RideLink's schema document "
              "(`resources/ridelink/schema.md`, section 6). Before a check rejects anything, the team checks the data "
              "it already has. In a query, `$jsonSchema` matches the documents that keep the contract, and `$nor` "
              "turns it round, to find the ones that break it.",
         task="the name of the zones field, twice: in `required`, and in `properties`. The contract uses the name "
              "that the rides team's query reads since the rename in Part 4."),
    blank_code(AUDIT_BLANKS, label="5.3", answers=["serviceAreas", "serviceAreas"], done=AUDIT),
    fill_answer("5.3", AUDIT_BLANKS, "py",
                "Since Part 4's rename, the rides team's query reads `preferences.serviceAreas`, so that is the name "
                "the contract requires, as a list."),
    expect("`Siti Rahman breaks the contract`: her zones are under `preferredZones`, and the contract requires "
           "`serviceAreas`. Every other profile keeps it. A check on writes would not have found her profile, "
           "which is already saved, so the team fixes it first."),

    block("5.4", "5.6", "Reject bad writes, and check in the API"),
    step("5.4", "Fix Siti's profile",
         body="Siti's is the one profile that breaks the contract. No reader uses the old name any more, so a "
              "`$rename` is safe now; her profile also gets `schemaVersion: 2`. Then the cell runs the rides team's "
              "query again."),
    code(FIX, label="5.4"),
    expect("`Matched: 1, Modified: 1`, then Ahmad, Daniel and Siti."),

    step("5.5", "Switch the check on: a validator, in error mode",
         body="No profile breaks the contract now, so the profile team puts it on the `users` collection as a "
              "**validator**, which MongoDB checks on every write. `%%mongodb` has no `collMod`, so the cell uses "
              "PyMongo's `db`, from the Helpers cell. It counts the profiles that break the contract, which should be "
              "none, then sets the validator with `validationAction=\"error\"`: a write that breaks the contract is "
              "rejected. Then Siti's old app saves her preferences: she adds the east zone. (5.5 and 5.6 use "
              "`PROFILE_CONTRACT` and `broken` from 5.3. If 5.3 still prints the reminder about blanks, fill them in "
              "from its Answer and run it first.)",
         ask="What will happen to Siti's write?"),
    code(ERROR, label="5.5"),
    answer("**MongoDB rejects it:** `Profiles that break the contract: 0`, then `Rejected: Document failed "
           "validation`. Her old app sent the whole `preferences` object, with `preferredZones` and no "
           "`serviceAreas`, which the contract does not allow, so nothing changed: her zones are still `central` "
           "and `west`. The database refuses the write but does not say why, so Siti's app has nothing useful to "
           "show her. (MongoDB 4.4, which the setup installs, gives no reason; versions 5.0 and later add one.)"),
    md(r'''
**Switching a check on is itself a change**, and it can break someone. Here the team checked its data first (5.3) and fixed what it found (5.4), and only then rejected writes. On a large collection, with many versions of the app writing to it, there is one more step: with `validationAction: "warn"`, MongoDB saves every write and logs each one that breaks the contract, so the team can find the apps that still send the old shape before it rejects anything. Warn, fix, then error: the same idea as Part 4's rename, which removed the old name only after every reader had switched.
'''),

    step("5.6", "Check in the API, with the same contract",
         body="The app does not write to MongoDB itself: it calls the profile team's API, which saves the profile. "
              "`save_preferences` is a sketch of one call. It checks the profile it would save against the same "
              "`PROFILE_CONTRACT`, with Python's `jsonschema` library, before it writes anything, and answers with an "
              "HTTP status, as an API does. The cell sends the request from Siti's old app."),
    code(API, label="5.6"),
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

### What Part 5 showed

- **Check the data first.** In a query, `$jsonSchema` finds the documents that break a contract, before anything is rejected.
- **Then switch the check on.** A validator in error mode rejects every write that breaks the contract, whoever sends it. On a busy collection, warn mode first logs what it would reject.
- **Three places.** The API checks each request and says why; the database checks every write, whoever sends it; the readers' tests catch the owner's own changes before they ship.
- **Across companies, both sides check** every message against the published contract.

The close asks when a document store is the wrong choice, and looks ahead to the 06 lab.
'''),
])

P5 = "Part 5 · Checking the contract"


@slide_fn
def p5_title(C, O):
    body = '''
<p class="eyebrow">Part 5 · 22 min</p>
<h1>Where should the contract be checked?</h1>
<p class="lede">In three places: the database, the profile team’s API, and the readers’ own tests.</p>
''' + recap("Part 4 showed", "A query is its reader’s assumption, and a contract writes the assumptions down. Adding is "
                             "safe for a tolerant reader; a rename goes in three steps. The database checked none of it.")
    return slide("p5-title", body=body, cls="opener", notes="""
Part 4 ended with a gap: nothing stops an old version of the app from saving preferredZones. This part checks the contract in three places. The profile team runs two of them: the API, which checks each request before it saves anything, and the database’s validator, which checks every write, whoever sends it. Each reading team writes the third: tests of what it reads, which the profile team runs before each release. We start with the database, MongoDB’s own check. The notebook ends the part with a payment to another company, where both sides check.""")


@slide_fn
def p5_siti(C, O):
    body = f'''
<div class="cols">
{panel_code(C["5.2"], lang="mongo")}
{panel_docs(O["5.2"], width=60)}
</div>
<p class="note bad">Siti drives a standard car in central, and the rides team’s query misses her: her old app saved preferredZones.</p>'''
    return slide("p5-siti", eyebrow=P5, tags=[CHECKPOINT, turn("5.1", "5.3"), run("5.2")],
                 title="Siti signs up with an old version of the app", body=body, notes="""
Your turn: 5.1 to 5.3, about seven minutes. 5.1 is the Part 5 checkpoint, for anyone who skipped a cell or whose Colab restarted; running it again does no harm. Its users are the 7 from the seed and Daniel (4.3), and every driver’s zones are under serviceAreas now. Then 5.2, and 5.3, which has two blanks to fill in.

Apps update when their users choose to, so some phones still run versions from before the rename. 4.8 removed preferredZones from the data, not from the old apps. This is Daniel’s case the other way round: now the old name is the wrong one. Nothing checked what her app sent.""")


@slide_fn
def p5_audit(C, O):
    body = f'''
<div class="cols">
{panel_code(C["5.3"], lang="py")}
<div class="grow stack">
<p class="note">The contract is written in JSON Schema. $nor finds the profiles that break it.</p>
{panel_answer([("serviceAreas", "both blanks: the name the rides team reads since Part 4")])}
{panel_out(O["5.3"], cls="fragment")}
<p class="note bad fragment">Siti’s profile is wrong: preferredZones, not serviceAreas.</p>
<p class="note">A validator checks writes, not the profiles already saved. So the team finds those first, and fixes them.</p>
</div>
</div>'''
    return slide("p5-audit", eyebrow=P5, tags=[FILL, run("5.3")],
                 title="Check the data first: which profiles break the contract?", body=body, notes="""
Fill in the blanks: about two minutes. Both blanks are the same name: the one the rides team’s query reads since Part 4’s rename. Reveal the answer, then the output.

The profile team writes down the part of the contract a machine can check, as JSON Schema. The three roles come from RideLink’s schema document, section 6. In a query, $jsonSchema matches the documents that keep the contract; $nor finds the rest: here, only Siti. MongoDB validates a document when it is written, so a validator switched on now would leave her profile as it is; the team fixes it first, in 5.4.

It says type, not MongoDB’s bsonType: MongoDB reads both, and Python’s jsonschema reads type, so 5.6 can use the same dictionary. The fixed list of roles comes back in the 06 lab: a new role, such as a corporate admin, would be rejected until someone adds it to the list.""")


@slide_fn
def p5_error(C, O):
    body = f'''
<div class="cols">
{panel_code(C["5.5"], lang="py")}
<div class="grow stack">
<p class="note good">5.4 fixed Siti’s profile with a $rename, and the rides team now finds her. No reader uses preferredZones any more.</p>
{panel_out(O["5.5"], cls="fragment")}
<p class="note bad fragment">Rejected, but without a reason: Siti’s app has nothing to show her.</p>
</div>
</div>'''
    return slide("p5-error", eyebrow=P5, tags=[turn("5.4", "5.6"), run("5.5"), ASK],
                 title="The validator, in error mode: what happens to Siti’s write?", body=body, notes="""
Your turn: 5.4 to 5.6, about five minutes. Run 5.4, then stop at 5.5’s question. 5.4 fixes Siti’s profile: Part 4 said $rename would break every reader of preferredZones at once; now there are none. She now gets rides.

No profile breaks the contract, so the team puts it on the users collection as a validator, in error mode. %%mongodb has no collMod, so this is PyMongo, with the db from the Helpers cell. Her old app sends the whole preferences object, with preferredZones and no serviceAreas. Ask what will happen, then reveal. Nothing changes: her zones stay central and west. MongoDB 4.4, which the setup installs, gives no reason; versions 5.0 and later add one, but even then the reason reaches the app only if someone passes it on.

Switching a check on is itself a change that can break someone. Here the team checked its data first. On a busy collection it would also run the validator in warn mode for a while: MongoDB saves every write and logs each one that breaks the contract. Then it fixes what the log shows, and only then switches to error. The same idea as Part 4’s rename in three steps; the notebook has a paragraph on it.""")


@slide_fn
def p5_api(C, O):
    body = f'''
<div class="cols">
{panel_code(C["5.6"], lang="py")}
<div class="grow stack">
{panel_out(O["5.6"])}
<p class="note good">The API answers with the reason, so the old app can ask Siti to update it.</p>
<p class="note">One contract, two checks: MongoDB and jsonschema read the same dictionary.</p>
</div>
</div>'''
    return slide("p5-api", eyebrow=P5, tags=[run("5.6")],
                 title="The API checks first, and says why", body=body, notes="""
The app never writes to MongoDB itself: it calls the profile team’s API. save_preferences is a sketch of one call: it checks the profile it would save, with the jsonschema library, and reaches the update only if the check passes. 400 tells the app that its request was wrong, and why. A request from the updated app, with serviceAreas, passes and is saved. The validator stays on behind the API, for every write that does not come through it.""")


@slide_fn
def p5_catches(C, O):
    rows = "".join(f"<tr><td>{_plain(a)}</td><td>{_plain(b)}</td><td>{_plain(c)}</td></tr>"
                   for a, b, c in CATCHES)
    body = f'''
<table class="t">
<tr class="thead"><th style="width:22%">Check</th><th style="width:36%">Catches</th><th style="width:42%">Misses</th></tr>
{rows}
</table>
<p class="note good fragment">Only a consumer test would have caught Part 4’s rename. The API and the validator check the contract as the profile team writes it, and the profile team renamed the field on purpose. The rides team’s test checks what it reads, and the profile team runs it before each release.</p>
<p class="note fragment">So teams use all three. The database is the backstop: when the API checks first, its validator should never fire.</p>'''
    return slide("p5-catches", eyebrow=P5, title="Each check catches a different mistake", body=body, notes="""
Read the Misses column: each check’s gap is covered by another. A script or a data fix that writes straight to MongoDB skips the API, which is why the validator stays on. The order matters too: the cheap check at the door first, the database as the floor under it.

The API and the validator check the contract as the profile team writes it. In Part 4 the profile team chose serviceAreas on purpose, so its validator would have accepted Daniel; only the rides team knew that its query read preferredZones. Its test can be as small as: a standard car in central is found by our query. This is consumer-driven contract testing; Pact is one tool for it. The readers write the tests; the owner runs them.

The notebook ends Part 5 with a payment to another company: RideLink’s ChargeRequest to a payment gateway, where each side checks every message against the published contract, because neither can run the other’s tests. The 06 lab writes that contract and runs RideLink’s check; Topic 7 does the same between companies with XML.""")
