"""Part 3 — What stays in the profile, and what moves out? Embed, copy or snapshot."""
import json

from kit import (CELLS, SECTIONS, slide_fn, md, code, check, block, step, expect, answer,
                 panel_code, panel_docs, turn, run, ASK, CHECKPOINT, slide, esc, recap,
                 blank_code, fill_answer, panel_answer, FILL)
from seed import RIDES, ride_summary

SECTIONS["s3"] = {"description": "Part 3: what stays in the profile document and what gets a collection of its own: "
                                 "three questions, rides with a capped copy, and the plan with a snapshot",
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


# 3.2 to 3.4: Sarah's rides (seed-data.md, Walkthrough 5)
INSERT_RIDES = "%%mongodb\ndb.rides.insertMany([\n" + ",\n".join(_ride(r) for r in RIDES[:4]) + "\n])"
PUSH_FOUR = "%%mongodb\n" + _push(RIDES[:4]) + "\n" + RECENT
NEW_RIDE = "%%mongodb\ndb.rides.insertMany([\n" + _ride(RIDES[4]) + "])\n" + _push(RIDES[4:]) + "\n" + RECENT
# 3.4's blanks: the ride's collection, and the $slice value
assert NEW_RIDE.count("db.rides.insertMany") == 1 and NEW_RIDE.count('"$slice": -3') == 1
NEW_RIDE_BLANKS = NEW_RIDE.replace("db.rides.insertMany", "db.___.insertMany").replace('"$slice": -3', '"$slice": ___')

# 3.5 and 3.6: Ahmad's plan (seed-data.md, Walkthrough 3)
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

## Part 3 — What stays in the profile, and what moves out? (~27 min)

Part 2 kept each profile in one document. Should *everything* about a user go in it? Three questions decide it for each part of the profile:

1. **Does it grow without limit?** A ride history grows with every ride, and a MongoDB document can hold at most 16 MB.
2. **Is it shared?** One subscription plan applies to many users. A copy in every profile would have to be updated in every profile when the plan changes.
3. **Does it have a life of its own?** A ride is paid for, receipted and sometimes disputed on its own, and other services read it without the profile.

If all three answers are no, the data stays in the profile document: saved places, payment methods, a driver's vehicle. If any answer is yes, it gets a collection of its own, and the profile keeps only what its readers need.

RideLink's seed data also has the other extreme, **Design B**: every part of the profile in a collection of its own, the way Part 1 split it into tables. Loading one profile from Design B takes five collections, and the app still has to put the pieces back together. The 06 lab builds both designs and compares them. This part asks the three questions about Sarah's rides and Ahmad's subscription plan.
'''),
    block("3.1", "3.4", "Sarah's rides"),
    step("3.1", "Rebuild the database (Part 3 checkpoint)",
         body="`checkpoint(3)` rebuilds RideLink's data as it stands at the end of Part 2. "
              "Run it if you skipped a cell or your Colab restarted. If your Colab restarted, run the Setup cells "
              "first. After the checkpoint, run this part's cells in order up to where the class is."),
    code("checkpoint(3)", label="3.1"),
    expect("`Checkpoint: start of Part 3`, then `plans: 4 documents` and `users: 7 documents`."),

    step("3.2", "Give rides a collection of their own",
         body="Sarah has taken four rides, all with Ahmad. Rides grow without limit and have a life of their own, "
              "so they go in a `rides` collection, linked to Sarah by `passengerId` and to Ahmad by `driverId`."),
    code(INSERT_RIDES, label="3.2"),
    expect("`Inserted 4 document(s)`."),

    step("3.3", "Copy the last three into Sarah's profile",
         body="The home screen shows Sarah's last three rides, and should still need only one read. So her profile keeps "
              "a summary of each ride in `recentRides`, with the driver's name copied in. `$push` with `$each` adds "
              "the four summaries in one update, then `\"$slice\": -3` keeps the last three.",
         ask="Four summaries go in, with `\"$slice\": -3`. Which rides will Sarah's profile keep?"),
    code(PUSH_FOUR, label="3.3"),
    answer("**R-1002, R-1003 and R-1004.** `$push` appends the four summaries in order, then `$slice: -3` keeps the "
           "last three, so R-1001 drops out of the profile. It is still in `rides`. Sarah's document had no "
           "`recentRides` field before: `$push` created it, with no migration, as in 2.4."),

    step("3.4", "Sarah's fifth ride: two writes",
         body="A new ride is written twice: the ride itself, then its summary into Sarah's profile. (`insertMany` "
              "with a list of one ride: `insertOne` prints the new document's `_id`, which is different every time.)",
         task="the collection the ride goes into, as in 3.2, and the `$slice` value that keeps the last three "
              "summaries, as in 3.3."),
    blank_code(NEW_RIDE_BLANKS, label="3.4", answers=["rides", "-3"], done=NEW_RIDE),
    fill_answer("3.4", NEW_RIDE_BLANKS, "mongo",
                "Rides have a collection of their own (3.2). The profile keeps a copy of the last three, so "
                "`$slice` is `-3`, as in 3.3."),
    expect("`Inserted 1 document(s)`, `Matched: 1, Modified: 1`, then R-1003, R-1004 and R-1005. "
           "(If you run the cell twice, the ride is saved twice, and Sarah's profile lists R-1005 twice: "
           "run 3.1 to start Part 3 again.)"),
    md(r'''
**A copy, kept small.** The home screen still loads Sarah's recent rides with her profile, in one read. The price is a second write for every ride, and a copy that has to be kept up to date: if the second write failed, Sarah's recent rides would skip that ride, and nothing would put it back. `"$slice": -3` keeps the copy small however many rides Sarah takes, and the full history stays in `rides`. The driver's name in each summary is a snapshot: the name at the time of the ride.
'''),

    block("3.5", "3.6", "Ahmad's plan"),
    step("3.5", "Change the plan's commission rate",
         body="Ahmad signed up to the GrabCar Premium plan at a 0.20 commission rate. His profile keeps a **snapshot** "
              "of the terms he signed up to, with the plan's `planId`. Now RideLink lowers the plan's rate to 0.18.",
         ask="The plan now says 0.18. What will Ahmad's snapshot say?"),
    code(PLAN, label="3.5"),
    answer("**Still 0.2** (Python prints 0.20 as 0.2). The snapshot is a copy taken at sign-up, and nothing updates it: "
           "one write changed the plan, and no profile. That is the point: the rate Ahmad agreed to should not change "
           "when the plan does."),

    step("3.6", "Look up the plan as it is now",
         body="The snapshot's `planId` is a reference, not a copy. A `$lookup` on it brings in the plan as it is now, "
              "beside the rate at sign-up. `$unwind` turns the one-item `plan` list into a document."),
    code(LOOKUP, label="3.6"),
    expect('`{"displayName": "Ahmad Ibrahim", "rateAtSignUp": 0.2, "rateNow": 0.18}`.'),

    md("### What Part 3 showed\n\n| Part of the profile | Where it lives | Why |\n|---|---|---|\n"
       + "\n".join(f"| {what} | {where} | {why} |"
                   for what, where, why in DECISIONS)
       + r'''

- **Split only when a question says so:** growth without limit, sharing, or a life of its own. Design B, which splits everything, pays for it on every read.
- **A copy keeps a read cheap and costs a write.** Cap it, and know which copy is the truth.
- **A snapshot records what was agreed; a reference finds what is true now.** Ahmad's snapshot kept 0.20; `planId` found 0.18.

After the break, Part 4 asks what the other teams rely on in this document, and how to change it without breaking them.
'''),
    check(r'''
_names = ["plans", "rides", "users"]
_built = {name: list(db[name].find({}, {"_id": 0})) for name in _names}
checkpoint(4)
_rebuilt = {name: list(db[name].find({}, {"_id": 0})) for name in _names}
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
<p class="eyebrow">Part 3 · 27 min</p>
<h1>What stays in the profile, and what moves out?</h1>
<p class="lede">Three questions decide. Then Sarah’s rides, and Ahmad’s subscription plan.</p>
''' + recap("Part 2 showed", "One document per user comes back in one read, in the app’s shape; each document has its own fields; "
                                 "a new field needs no migration; and one update to one document is all or nothing.")
    return slide("p3-title", body=body, cls="opener", notes="""
Recap Part 2 in a sentence. The catch, which Part 4 takes up: nothing in the database records which fields each team reads.

Part 2 argued for one document per profile. Should everything about a user go in it? This part asks three questions of each piece of the profile, then tries them on Sarah’s rides and Ahmad’s plan.""")


@slide_fn
def p3_questions(C, O):
    body = '''
<div class="cards">
<div class="card"><h3>Does it grow without limit?</h3><p class="body">A ride history grows with every ride. A MongoDB document can hold at most 16 MB.</p></div>
<div class="card"><h3>Is it shared?</h3><p class="body">One plan applies to many users. A copy in every profile means updating every profile when the plan changes.</p></div>
<div class="card"><h3>Does it have a life of its own?</h3><p class="body">A ride is paid, receipted and disputed on its own. Other services read it without the profile.</p></div>
</div>
<p class="note">All three no: it stays in the profile, like saved places and a vehicle. Any yes: it gets a collection of its own, and the profile keeps only what its readers need.</p>
<p class="note">RideLink’s seed also has Design B, which moves every part out, like Part 1’s tables. The 06 lab builds both designs and compares them.</p>'''
    return slide("p3-questions", eyebrow=P3, title="Three questions for each part of the profile", body=body, notes="""
These questions decide each part on its own. Ask the room about saved places (no, no, no: they stay) and about rides (yes to the first and the third). The next block gives rides a collection of their own, and keeps a small copy in the profile.

Design B answers yes for everything. Loading Ahmad’s profile from it takes a $match and four $lookup stages over five collections, and the app still digs his vehicle out of a list: Part 1’s join and load_profile again, in MongoDB. RideLink’s seed-data.md traces it as Walkthrough 4. The 06 lab builds Design B and runs the same tasks on both designs.""")


@slide_fn
def p3_recent(C, O):
    body = f'''
<p class="lede">3.2 puts Sarah’s four rides in a collection of their own. Her profile keeps a copy of the last three.</p>
{panel_code(C["3.3"], lang="mongo")}
<div class="cols">
{panel_docs(O["3.3"], width=90, cls="fragment")}
<p class="note grow fragment">$slice: -3 keeps the last three. <span class="nw">R-1001</span> leaves the profile, but stays in rides.</p>
</div>'''
    return slide("p3-recent", eyebrow=P3, tags=[CHECKPOINT, turn("3.1", "3.4"), run("3.3"), ASK],
                 title="Four summaries in, $slice: -3. Which rides stay?", body=body, notes="""
Your turn: 3.1 to 3.4, about eight minutes. 3.1 is the Part 3 checkpoint, for anyone who skipped a cell or whose Colab restarted; running it again does no harm. Then 3.2, and stop at 3.3’s question. 3.4, after it, has two blanks to fill in.

Rides grow without limit and have a life of their own, so 3.2 gives them a collection, linked to Sarah by passengerId and to Ahmad by driverId: plain userId values, which nothing in MongoDB checks. The home screen shows the last three rides. Each summary copies what that screen shows, including the driver’s name. Ask which rides stay before revealing. Sarah’s document had no recentRides field: $push created it, with no migration.""")


@slide_fn
def p3_new_ride(C, O):
    body = f'''
{panel_code(C["3.4"], lang="mongo")}
<div class="cols">
{panel_answer([("rides", "its own collection (3.2)"),
               ("-3", "the last three (3.3)")])}
<div class="grow stack">
{panel_docs(O["3.4"], width=90, cls="fragment")}
<p class="note">Two writes for one ride; the home screen still reads one document.</p>
</div>
</div>'''
    return slide("p3-new-ride", eyebrow=P3, tags=[FILL, run("3.4")],
                 title="Sarah’s fifth ride: two writes", body=body, notes="""
Fill in the blanks: about two minutes. The ride goes into rides, its own collection since 3.2; the summary goes into Sarah’s profile with the same $slice as 3.3. Reveal the answer, then the output.

insertMany with a list of one, because insertOne prints the new _id, which differs in every notebook. Then the same $push and $slice.

The trade: one read for the home screen, two writes for every ride. If the second write fails, the profile skips that ride, and nothing puts it back. The driver’s name in each summary is a snapshot: if Ahmad’s display name changes, old summaries keep the old one. rides is the truth for the ride; the profile holds a capped copy for one reader. Ask: what should happen to old summaries if a fare is corrected? Whoever corrects it in rides also has to decide about the copies.""")


@slide_fn
def p3_plan(C, O):
    body = f'''
<p class="lede">Ahmad signed up to GrabCar Premium at a 0.20 commission rate. RideLink now lowers the plan’s rate to 0.18.</p>
<div class="cols">
{panel_code(C["3.5"], lang="mongo")}
{panel_docs(O["3.5"], width=46, cls="grow fragment")}
</div>
<p class="note fragment">Still 0.2: the snapshot is a copy taken at sign-up. One write changed the plan, and no profile.</p>'''
    return slide("p3-plan", eyebrow=P3, tags=[turn("3.5", "3.6"), run("3.5"), ASK],
                 title="The plan changes. What will Ahmad’s snapshot say?", body=body, notes="""
Ask the title’s question before anyone runs 3.5: once the plan says 0.18, what will Ahmad’s snapshot say? Then your turn: 3.5 and 3.6, about four minutes. The plan is shared by many users, so it has a collection of its own. The profile keeps a snapshot of what Ahmad agreed to, labelled AtSignUp, with the plan’s planId. Reveal once they have run 3.5. Python prints 0.20 as 0.2.""")


@slide_fn
def p3_lookup(C, O):
    body = f'''
{panel_code(C["3.6"], lang="mongo")}
<div class="cols">
{panel_docs(O["3.6"], width=80)}
<p class="note good grow">The snapshot’s planId is a reference: $lookup finds the plan as it is now, beside the rate at sign-up.</p>
</div>'''
    return slide("p3-lookup", eyebrow=P3, tags=[run("3.6")],
                 title="Snapshot for the past, reference for the present", body=body, notes="""
Both are right, for different readers: a commission dispute needs the rate at sign-up; the plan page needs today’s rate. planId is the one field in the snapshot that is not a copy. $lookup is MongoDB’s join, and it runs only when a question needs the plan as it is now: the home screen still reads one document. $unwind turns the one-item plan list into a document.""")


@slide_fn
def p3_break(C, O):
    rows = "".join(f"<tr><td>{esc(what)}</td><td>{esc(where.replace('`', ''))}</td><td>{esc(why.replace('`', ''))}</td></tr>"
                   for what, where, why in DECISIONS)
    body = f'''
<table class="t">
<tr class="thead"><th style="width:30%">Part of the profile</th><th style="width:28%">Where it lives</th><th style="width:42%">Why</th></tr>
{rows}
</table>
<p class="note">Split only when a question says so. A copy keeps a read cheap and costs a write; a snapshot keeps what was agreed.</p>
<p class="note">After the break: how do we change the profile without breaking its readers? If Colab disconnects, run the Setup cells again, then Part 4’s checkpoint cell.</p>'''
    return slide("p3-break", eyebrow="Break · 30 min", title="What Part 3 showed: what goes where, and why", body=body, notes="""
Read the table from the top: everything stays in the profile unless one of the three questions says otherwise.

Leave this up over the break. Part 4 starts with a checkpoint cell, so anyone whose Colab reset can catch up in one step.""")
