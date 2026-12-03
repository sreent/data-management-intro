"""Part 3 — How should the profile document be shaped? Split, embed, copy or snapshot."""
import json

from kit import (CELLS, SECTIONS, slide_fn, md, code, check, block, step, expect, answer,
                 panel_code, panel_out, panel_docs, turn, run, ASK, CHECKPOINT, slide, esc)
from seed import RIDES, ride_summary

SECTIONS["s3"] = {"description": "Part 3: what stays in the profile document and what gets a collection of its own: "
                                 "Design B, rides with a capped copy, and the plan with a snapshot",
                  "start": "p3-title"}

SARAH = '{"userId": "passenger-1001"}'
RECENT = f'db.users.findOne({SARAH}, {{"_id": 0, "recentRides.rideId": 1}})'


def _ride(ride):
    """One ride for insertMany, on two lines."""
    j = json.dumps
    return (f'  {{"rideId": {j(ride["rideId"])}, "passengerId": {j(ride["passengerId"])},\n'
            f'   "driverId": {j(ride["driverId"])}, "fare": {j(ride["fare"])}, "date": {j(ride["date"])}}}')


def _push(rides):
    """Push the rides' summaries into Sarah's recentRides, keeping the last 3."""
    items = ",\n".join("    " + json.dumps(ride_summary(r), ensure_ascii=False) for r in rides)
    return (f'db.users.updateOne({SARAH},\n'
            f'  {{"$push": {{"recentRides": {{"$each": [\n{items}],\n'
            f'    "$slice": -3}}}}}})')


# 3.2: Ahmad's profile from Design B (seed-data.md, Walkthrough 4: 1 $match + 4 $lookup)
SPLIT = '''
%%mongodb
db.users_b.aggregate([
  {"$match": {"userId": "driver-5582"}},
  {"$lookup": {"from": "vehicles_b", "as": "vehicle",
               "localField": "userId", "foreignField": "userId"}},
  {"$lookup": {"from": "preferences_b", "as": "preferences",
               "localField": "userId", "foreignField": "userId"}},
  {"$lookup": {"from": "earnings_b", "as": "earnings",
               "localField": "userId", "foreignField": "userId"}},
  {"$lookup": {"from": "paymentMethods_b", "as": "paymentMethods",
               "localField": "userId", "foreignField": "userId"}},
  {"$project": {"_id": 0, "displayName": 1, "vehicle.vehicle.model": 1,
                "preferences.preferences.maxDistance": 1,
                "earnings.earnings.currentWeek": 1, "paymentMethods.type": 1}}
])
'''

# 3.3 to 3.5: Sarah's rides (seed-data.md, Walkthrough 5)
INSERT_RIDES = "%%mongodb\ndb.rides.insertMany([\n" + ",\n".join(_ride(r) for r in RIDES[:4]) + "\n])"
PUSH_FOUR = "%%mongodb\n" + _push(RIDES[:4]) + "\n" + RECENT
NEW_RIDE = "%%mongodb\ndb.rides.insertMany([\n" + _ride(RIDES[4]) + "])\n" + _push(RIDES[4:]) + "\n" + RECENT

# 3.6 and 3.7: Ahmad's plan (seed-data.md, Walkthrough 3)
PLAN = '''
%%mongodb
db.plans.updateOne({"planId": "plan-premium"},
  {"$set": {"commissionRate": 0.18}})
db.users.findOne({"userId": "driver-5582"},
  {"_id": 0, "subscriptionSnapshot": 1})
'''

LOOKUP = '''
%%mongodb
db.users.aggregate([
  {"$match": {"userId": "driver-5582"}},
  {"$lookup": {"from": "plans", "as": "plan", "localField": "subscriptionSnapshot.planId",
               "foreignField": "planId"}},
  {"$unwind": "$plan"},
  {"$project": {"_id": 0, "displayName": 1,
                "rateAtSignUp": "$subscriptionSnapshot.commissionRateAtSignUp",
                "rateNow": "$plan.commissionRate"}}
])
'''

# What goes where: the notebook's closing table and the last slide
DECISIONS = [
    ("Saved places, payment methods", "In the profile", "Read with it; the app caps them at 10 and 5"),
    ("Vehicle, preferences, earnings", "In the profile", "One per driver; read with the profile"),
    ("Rides", "The `rides` collection", "Grow without limit; a life of their own"),
    ("The last 3 rides", "A copy in the profile", "The home screen reads them; `$slice` keeps 3"),
    ("The plan", "The `plans` collection", "Shared by many users; changes on its own"),
    ("The terms at sign-up", "A snapshot in the profile", "Must not change when the plan does"),
]

CELLS.extend([
    md(r'''
---

## Part 3 — How should the profile document be shaped? (~30 min)

Part 2 kept each profile in one document: RideLink's seed data calls this **Design A**. Should *everything* about a user go in it? This part starts from the other extreme, **Design B**, where each part of the profile has a collection of its own, the way Part 1 split it into tables. Then it decides piece by piece, with Sarah's rides and Ahmad's subscription plan.
'''),
    block("3.1", "3.2", "The profile, split into collections"),
    step("3.1", "Rebuild the database, with Design B beside it (Part 3 checkpoint)",
         body="`checkpoint(3)` rebuilds RideLink's data as it stands at the end of Part 2. It also loads **Design B**: "
              "the same 7 users, with each part of the profile in a collection of its own, linked by `userId`. "
              "Everyone runs this one: Part 3 needs Design B."),
    code("checkpoint(3)", label="3.1"),
    expect("`Checkpoint: start of Part 3`, `plans: 4 documents` and `users: 7 documents`, then Design B's 7 collections: "
           "`users_b` 7, `savedPlaces_b` 5, `preferences_b` 7, `vehicles_b` 2, `earnings_b` 2, `paymentMethods_b` 4 "
           "and `menuItems_b` 9."),

    step("3.2", "Load Ahmad's profile from Design B",
         body="In Design A, Ahmad's profile is one `findOne`. In Design B, an aggregation pipeline starts from his identity "
              "in `users_b`, and each `$lookup` stage fetches his documents from another collection, as a list. "
              "The `$project` stage keeps one field from each, so that the result fits on a screen.",
         ask="How many collections does this one read touch?"),
    code(SPLIT, label="3.2"),
    answer("**Five:** `users_b`, and the four collections that the `$lookup` stages read. That is Part 1's join again, "
           "in MongoDB. Each `$lookup` returns a list, so the app still has to dig Ahmad's vehicle out of "
           "`vehicle[0].vehicle`, and so on, to rebuild the profile it reads.\n\n"
           "Ahmad has no payment methods, so `paymentMethods` is an empty list. `$lookup` keeps him anyway: "
           "it is a left outer join, unlike 1.3's inner join, which lost Rani."),
    md(r'''
**What should move out of the profile?** Design B moved everything out, and every read pays for it. Three questions decide it for each part of the profile:

1. **Does it grow without limit?** A ride history grows with every ride, and a MongoDB document can hold at most 16 MB.
2. **Is it shared?** One subscription plan applies to many users. A copy in every profile would have to be updated in every profile when the plan changes.
3. **Does it have a life of its own?** A ride is paid for, receipted and sometimes disputed on its own, and other services read it without the profile.

If all three answers are no, the data stays in the profile document: saved places, payment methods, a driver's vehicle. If any answer is yes, it gets a collection of its own, and the profile keeps only what its readers need.
'''),

    block("3.3", "3.5", "Sarah's rides"),
    step("3.3", "Give rides a collection of their own",
         body="Sarah has taken four rides, all with Ahmad. Rides grow without limit and have a life of their own, "
              "so they go in a `rides` collection, linked to Sarah by `passengerId` and to Ahmad by `driverId`."),
    code(INSERT_RIDES, label="3.3"),
    expect("`Inserted 4 document(s)`."),

    step("3.4", "Copy the last three into Sarah's profile",
         body="The home screen shows Sarah's last three rides, and should still need only one read. So her profile keeps "
              "a summary of each ride in `recentRides`, with the driver's name copied in. `$push` with `$each` adds "
              "the four summaries in one update, then `\"$slice\": -3` keeps the last three.",
         ask="Four summaries go in, with `\"$slice\": -3`. Which rides will Sarah's profile keep?"),
    code(PUSH_FOUR, label="3.4"),
    answer("**R-1002, R-1003 and R-1004.** `$push` appends the four summaries in order, then `$slice: -3` keeps the "
           "last three, so R-1001 drops out of the profile. It is still in `rides`. Sarah's document had no "
           "`recentRides` field before: `$push` created it, with no migration, as in 2.5."),

    step("3.5", "Sarah's fifth ride: two writes",
         body="A new ride is written twice: the ride into `rides`, and its summary into Sarah's profile, with the same "
              "`$slice`. (`insertMany` with a list of one ride: `insertOne` prints the new document's `_id`, which is "
              "different every time.)"),
    code(NEW_RIDE, label="3.5"),
    expect("`Inserted 1 document(s)`, `Matched: 1, Modified: 1`, then R-1003, R-1004 and R-1005."),
    md(r'''
**A copy, kept small.** The home screen still loads Sarah's recent rides with her profile, in one read. The price is a second write for every ride, and a copy that has to be kept up to date: if the second write failed, Sarah's recent rides would skip that ride, and nothing would put it back. `"$slice": -3` keeps the copy small however many rides Sarah takes, and the full history stays in `rides`. The driver's name in each summary is a snapshot: the name at the time of the ride.
'''),

    block("3.6", "3.7", "Ahmad's plan"),
    step("3.6", "Change the plan's commission rate",
         body="Ahmad signed up to the GrabCar Premium plan at a 0.20 commission rate. His profile keeps a **snapshot** "
              "of the terms he signed up to, with the plan's `planId`. Now RideLink lowers the plan's rate to 0.18.",
         ask="The plan now says 0.18. What will Ahmad's snapshot say?"),
    code(PLAN, label="3.6"),
    answer("**Still 0.2** (Python prints 0.20 as 0.2). The snapshot is a copy taken at sign-up, and nothing updates it: "
           "one write changed the plan, and no profile. That is the point: the rate Ahmad agreed to should not change "
           "when the plan does."),

    step("3.7", "Look up the plan as it is now",
         body="The snapshot's `planId` is a reference, not a copy. A `$lookup` on it brings in the plan as it is now, "
              "beside the rate at sign-up. `$unwind` turns the one-item `plan` list into a document."),
    code(LOOKUP, label="3.7"),
    expect('`{"displayName": "Ahmad Ibrahim", "rateAtSignUp": 0.2, "rateNow": 0.18}`.'),

    md("### What Part 3 showed\n\n| Part of the profile | Where it lives | Why |\n|---|---|---|\n"
       + "\n".join(f"| {what} | {where} | {why} |"
                   for what, where, why in DECISIONS)
       + r'''

- **Splitting everything costs every read.** Design B needed five collections for one profile.
- **Split only when a question says so:** growth without limit, sharing, or a life of its own.
- **A copy keeps a read cheap and costs a write.** Cap it, and know which copy is the truth.
- **A snapshot records what was agreed; a reference finds what is true now.** Ahmad's snapshot kept 0.20; `planId` found 0.18.

After the break, Part 4 asks what the other teams rely on in this document, and how they would know if it changed.
'''),
    check(r'''
_built = {name: list(db[name].find({}, {"_id": 0})) for name in sorted(db.list_collection_names())}
checkpoint(4)
_rebuilt = {name: list(db[name].find({}, {"_id": 0})) for name in sorted(db.list_collection_names())}
print("checkpoint(4) rebuilds the end of Part 3:", repr(_built) == repr(_rebuilt))
''', label="check-4"),
    md(r'''
---

## Break (30 min)

If Colab disconnects during the break, run the Setup cells again, then Part 4's checkpoint cell.
'''),
])

P3 = "Part 3 · Shaping the profile"


@slide_fn
def p3_title(C, O):
    body = '''
<p class="eyebrow">Part 3 · 30 min</p>
<h1>How should the profile document be shaped?</h1>
<p class="lede">Everything in one document, or split into collections like Part 1’s tables?</p>'''
    return slide("p3-title", body=body, cls="dark", footer=False, notes="""
Part 2 argued for one document per profile. This part tries the opposite design first, then decides piece by piece: Sarah’s rides, then Ahmad’s plan. The first block starts with 3.1, the Part 3 checkpoint, which everyone runs: it also loads Design B.""")


@slide_fn
def p3_load(C, O):
    body = f'''
<div class="cols">
{panel_code(C["3.1"], lang="py", cls="w-small")}
{panel_out(O["3.1"])}
<div class="grow stack">
<p class="note">Design A: users, as Part 2 left it, one document per profile.</p>
<p class="note">Design B: each part of the profile in a collection of its own, linked by userId. Part 1’s tables, as documents.</p>
</div>
</div>'''
    return slide("p3-load", eyebrow=P3, tags=[CHECKPOINT, turn("3.1", "3.2"), run("3.1")],
                 title="The same users, split into seven collections", body=body, notes="""
Your turn: 3.1 and 3.2, about four minutes. Everyone runs 3.1: it rebuilds the end of Part 2 and loads Design B. The counts are the seed’s: seed-data.md lists the same seven collections. menuItems_b holds the two merchants’ menus, one document per item.""")


@slide_fn
def p3_split(C, O):
    body = f'''
{panel_code(C["3.2"], lang="mongo")}'''
    return slide("p3-split", eyebrow=P3, tags=[run("3.2"), ASK],
                 title="Ahmad’s profile from Design B: how many collections?", body=body, notes="""
In Design A this is one findOne. Read the pipeline with them: $match finds Ahmad in users_b; each $lookup fetches his documents from one more collection, as a list; $project keeps one field from each so the result fits on a screen. Ask how many collections this one read touches, then run it.""")


@slide_fn
def p3_split_result(C, O):
    body = f'''
<div class="cols">
{panel_docs(O["3.2"], width=60)}
<div class="grow stack">
<p class="note fragment">Five collections: users_b and four $lookup stages. Part 1’s join, in MongoDB.</p>
<p class="note warn fragment">Each $lookup returns a list. The app still digs the vehicle out of vehicle[0].vehicle: rebuilding again.</p>
<p class="note good fragment">No payment methods, and Ahmad is still here: $lookup is a left outer join. 1.3’s inner join lost Rani.</p>
</div>
</div>'''
    return slide("p3-split-result", eyebrow=P3, tags=[run("3.2")],
                 title="Five collections for one profile", body=body, notes="""
Click through the three points. The second is Part 1’s load_profile again: Design B stores the profile in pieces, so every reader reassembles it. The third is a small good surprise: a driver with no payment methods still comes back, with an empty list.""")


@slide_fn
def p3_questions(C, O):
    body = '''
<div class="cards">
<div class="card"><h3>Does it grow without limit?</h3><p class="body">A ride history grows with every ride. A MongoDB document can hold at most 16 MB.</p></div>
<div class="card"><h3>Is it shared?</h3><p class="body">One plan applies to many users. A copy in every profile means updating every profile when the plan changes.</p></div>
<div class="card"><h3>Does it have a life of its own?</h3><p class="body">A ride is paid, receipted and disputed on its own. Other services read it without the profile.</p></div>
</div>
<p class="note">All three no: it stays in the profile, like saved places and a vehicle. Any yes: it gets a collection of its own, and the profile keeps only what its readers need.</p>'''
    return slide("p3-questions", eyebrow=P3, title="What should move out of the profile? Three questions", body=body, notes="""
Design B moved everything out, and every read paid for it. These questions decide each part on its own. Ask the room about saved places (no, no, no: they stay) and about rides (yes to the first and the third). The next block gives rides a collection of their own, and keeps a small copy in the profile.""")


@slide_fn
def p3_rides(C, O):
    body = f'''
<div class="cols">
{panel_code(C["3.3"], lang="mongo")}
<div class="grow stack">
{panel_out(O["3.3"])}
<p class="note">Rides grow without limit and have a life of their own, so they get a collection, linked to Sarah by passengerId.</p>
</div>
</div>'''
    return slide("p3-rides", eyebrow=P3, tags=[turn("3.3", "3.5"), run("3.3")],
                 title="Rides get a collection of their own", body=body, notes="""
Your turn: 3.3 to 3.5, about six minutes. Four of Sarah’s rides, all with Ahmad, the only GrabCar driver in the data. passengerId and driverId are references: plain userId values, which nothing in MongoDB checks.""")


@slide_fn
def p3_recent(C, O):
    body = f'''
{panel_code(C["3.4"], lang="mongo")}
<div class="cols">
{panel_docs(O["3.4"], width=90, cls="fragment")}
<p class="note grow fragment">$slice: -3 keeps the last three. R-1001 leaves the profile, but stays in rides.</p>
</div>'''
    return slide("p3-recent", eyebrow=P3, tags=[run("3.4"), ASK],
                 title="Four summaries in, $slice: -3. Which rides stay?", body=body, notes="""
The home screen shows the last three rides. Each summary copies what that screen shows, including the driver’s name. Ask which rides stay before revealing. Sarah’s document had no recentRides field: $push created it, with no migration.""")


@slide_fn
def p3_new_ride(C, O):
    body = f'''
{panel_code(C["3.5"], lang="mongo")}
<div class="cols">
{panel_docs(O["3.5"], width=90)}
<p class="note grow">Two writes for one ride: the ride, and its copy. The home screen still reads one document.</p>
</div>'''
    return slide("p3-new-ride", eyebrow=P3, tags=[run("3.5")],
                 title="Sarah’s fifth ride: two writes", body=body, notes="""
insertMany with a list of one, because insertOne prints the new _id, which differs in every notebook. Then the same $push and $slice. Keep moving: the next slide is where to talk about the cost.""")


@slide_fn
def p3_copy(C, O):
    body = '''
<div class="cards two">
<div class="card"><h3>One read</h3><p class="body">The home screen gets Sarah’s last rides with her profile: no $lookup.</p></div>
<div class="card"><h3>Two writes</h3><p class="body">Every ride goes into rides and into the profile. If the second write fails, the profile skips that ride, and nothing puts it back.</p></div>
<div class="card"><h3>Capped</h3><p class="body">$slice: -3 keeps three rides, however many Sarah takes. The full history stays in rides.</p></div>
<div class="card"><h3>A snapshot of the driver</h3><p class="body">“Ahmad Ibrahim” is the name at the time of the ride. If Ahmad’s display name changes, old summaries keep the old one.</p></div>
</div>'''
    return slide("p3-copy", eyebrow=P3, title="A capped copy: one read, two writes", body=body, notes="""
The trade: reads get cheaper, writes get dearer, and the copy has a truth somewhere else. rides is the truth for the ride; the profile holds a copy for one reader, the home screen. The schema docs call this the truth map. Ask: what should happen to old summaries if a fare is corrected? Whoever corrects it in rides also has to decide about the copies.""")


@slide_fn
def p3_plan(C, O):
    body = f'''
<p class="lede">Ahmad signed up to GrabCar Premium at a 0.20 commission rate. RideLink now lowers the plan’s rate to 0.18.</p>
<div class="cols">
{panel_code(C["3.6"], lang="mongo")}
{panel_docs(O["3.6"], width=46, cls="grow fragment")}
</div>
<p class="note fragment">Still 0.2: the snapshot is a copy taken at sign-up. One write changed the plan, and no profile.</p>'''
    return slide("p3-plan", eyebrow=P3, tags=[turn("3.6", "3.7"), run("3.6"), ASK],
                 title="The plan changes. What will Ahmad’s snapshot say?", body=body, notes="""
Your turn: 3.6 and 3.7, about four minutes. The plan is shared by many users, so it has a collection of its own. The profile keeps a snapshot of what Ahmad agreed to, labelled AtSignUp, with the plan’s planId. Ask what the snapshot will say once the plan says 0.18, then reveal. Python prints 0.20 as 0.2.""")


@slide_fn
def p3_lookup(C, O):
    body = f'''
{panel_code(C["3.7"], lang="mongo")}
<div class="cols">
{panel_docs(O["3.7"], width=80)}
<p class="note good grow">The snapshot’s planId is a reference: $lookup finds the plan as it is now, beside the rate at sign-up.</p>
</div>'''
    return slide("p3-lookup", eyebrow=P3, tags=[run("3.7")],
                 title="Snapshot for the past, reference for the present", body=body, notes="""
Both are right, for different readers: a commission dispute needs the rate at sign-up; the plan page needs today’s rate. planId is the one field in the snapshot that is not a copy. $unwind turns the one-item plan list into a document.""")


@slide_fn
def p3_summary(C, O):
    rows = "".join(f"<tr><td>{esc(what)}</td><td>{esc(where.replace('`', ''))}</td><td>{esc(why.replace('`', ''))}</td></tr>"
                   for what, where, why in DECISIONS)
    body = f'''
<table class="t">
<tr class="thead"><th style="width:30%">Part of the profile</th><th style="width:28%">Where it lives</th><th style="width:42%">Why</th></tr>
{rows}
</table>
<p class="note">Split only when a question says so. A copy keeps a read cheap and costs a write; a snapshot keeps what was agreed.</p>'''
    return slide("p3-summary", eyebrow=P3, title="What Part 3 showed: what goes where, and why", body=body, notes="""
Read the table from the top: everything in the profile unless one of the three questions says otherwise. Design B split everything, and one profile took five collections. After the break, Part 4 asks which of these fields the other teams rely on, and how they would know if one changed.""")


@slide_fn
def p3_break(C, O):
    body = '''
<p class="eyebrow">Break · 30 min</p>
<h1>After the break: what do the profile’s readers rely on?</h1>
<p class="lede">If Colab disconnects, run the Setup cells again, then Part 4’s checkpoint cell.</p>'''
    return slide("p3-break", body=body, cls="dark", footer=False, notes="""
Part 4 starts with a checkpoint cell, so anyone whose Colab reset over the break can catch up in one step.""")
