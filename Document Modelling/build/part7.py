"""Part 7 — When is a document store the wrong choice? Indexes, and what comes next."""
from pathlib import Path

from kit import (CELLS, SECTIONS, slide_fn, md, code, block, step, expect, answer,
                 panel_code, panel_out, turn, run, ASK, CHECKPOINT, slide, esc)
from part5 import _plain, _table
from part6 import _box, _arrow
from seed import RIDES, USERS, DANIEL, ADMIN, SITI

SECTIONS["s7"] = {"description": "Part 7: when a document store is the wrong choice (settlement, and data whose "
                                 "value is in its relationships), the boundaries in Topics 6, 7 and 11, one index "
                                 "with explain(), and the 06 lab",
                  "start": "p7-title"}

RESOURCES = Path(__file__).resolve().parents[2] / "resources"

# Settlement: Sarah's last ride from Part 3 (R-1005, inserted in 3.5), and the commission rate in
# Ahmad's snapshot (3.6), the rate he agreed to at sign-up. One payment, three records.
RIDE = RIDES[-1]
AHMAD = next(u for u in USERS if u["userId"] == RIDE["driverId"])
RATE = AHMAD["subscriptionSnapshot"]["commissionRateAtSignUp"]
FARE = RIDE["fare"]
COMMISSION = round(FARE * RATE, 2)
SHARE = round(FARE - COMMISSION, 2)
assert (RIDE["rideId"], AHMAD["displayName"], FARE, RATE, COMMISSION, SHARE) == \
    ("R-1005", "Ahmad Ibrahim", 16.5, 0.2, 3.3, 13.2)
SETTLEMENT = [
    ("The payment", f"Sarah pays {FARE:.2f} for ride {RIDE['rideId']}"),
    ("Ahmad's balance", f"+ {SHARE:.2f}: the fare less his {RATE:.2f} commission"),
    ("RideLink's commission", f"+ {COMMISSION:.2f}"),
]

# Topic 10's fraud ring 1 (resources/financial-transfers/seed-data.md, Section 3): name, account type
RING = [("Alice Chen", "personal, flagged"), ("Bob Rivera", "business"),
        ("David Okonkwo", "personal"), ("Alice Chen", "the same account")]
RING_TRANSFERS = [("acct_2049", "acct_3017", "$8,000", "2024-03-01", "wire"),
                  ("acct_3017", "acct_7801", "$12,000", "2024-03-05", "wire"),
                  ("acct_7801", "acct_2049", "$7,000", "2024-03-08", "wire")]
_TRANSFERS_MD = (RESOURCES / "financial-transfers" / "seed-data.md").read_text()
assert all(f"| {' | '.join(t)} |" in _TRANSFERS_MD for t in RING_TRANSFERS)
# Topic 10's lab, Q7: the pattern that finds every ring of 3 to 6 transfers
RING_PATTERN = "MATCH p = (a:Account)-[:TRANSFERRED_TO*3..6]->(a)"
_TOPIC10_LAB = (RESOURCES.parent / "Property Graphs" / "10-lab-property-graphs-cypher-traversal.ipynb").read_text()
assert RING_PATTERN in _TOPIC10_LAB

# The boundaries in Topics 6, 7 and 11: the notebook's table and slide p7-boundaries
BOUNDARIES = [
    ("6, today", "A service and the teams that read its data", "JSON Schema, which the teams agree on",
     "The teams together, in steps"),
    ("7", "RideLink and the e-invoicing network", "An XSD that a standards body publishes",
     "Not RideLink: it checks each invoice before sending"),
    ("11", "RideLink's own stores", "Each copy, translated into another data model", "RideLink, on both sides"),
]

# 7.2 and 7.3: the profile read every app starts with, before and after an index on userId
FIND_SITI = 'db.users.find({"userId": "driver-5585"}).explain("executionStats")'
ALL_USERS = USERS + [DANIEL, ADMIN, SITI]
DRIVERS = sum(u["role"] == "driver" for u in ALL_USERS)
assert (len(ALL_USERS), DRIVERS) == (10, 4)

# The 06 lab, part by part, and where today's lecture met each part: the notebook's table and slide p7-lab
LAB = [
    ("1 · Design A", "Write the profiles, one document each, and a `$jsonSchema` validator", "Parts 2, 3 and 6"),
    ("2 · Design B", "Split the profile into a collection per concern, linked by `userId`", "Part 3"),
    ("3 · Queries", "Dot notation, `$elemMatch` and regular expressions, on Design A", "Part 2, the films lab"),
    ("4 · Both designs", "Load a profile, query a nested field, aggregate, rename a merchant: on A and on B",
     "Part 3"),
    ("5 · Indexes", "`explain()` before and after an index, and which index helps most", "7.2 and 7.3"),
    ("6 · Verdict", "Pick a design, and map where each copied field's truth lives", "Parts 3 and 7"),
]

CELLS.extend([
    md(r'''
---

## Part 7 — When is a document store the wrong choice? Indexes, and what comes next (~15 min)

Parts 1 to 6 kept RideLink's profiles in MongoDB, for the reasons in Part 2: the app reads a profile in one go, in its own shape, and most changes touch one document. Not all of RideLink's data works like that. This part looks at two kinds that belong in other stores, at how the boundaries in Topics 7 and 11 grow from today's, and at one index, which the 06 lab uses.

### Settlement: three records that must change together

When Sarah pays for her last ride, R-1005 (3.5), the money moves in three records:

''' + _table(("Record", "What changes"), SETTLEMENT) + rf'''

The {RATE:.2f} is the commission rate in Ahmad's snapshot (3.6), the rate he agreed to at sign-up. The three records must agree, {SHARE:.2f} + {COMMISSION:.2f} = {FARE:.2f}, so they change together or not at all: if the payment were saved and Ahmad's balance were not, RideLink would owe him money that no record shows.

- **In a relational database** this is the normal case. One transaction changes all three records, and foreign keys and checks run on every write: a balance must belong to a real driver, an amount must be positive (Topic 5).
- **In MongoDB** the three records are three documents, so every settlement needs a multi-document transaction, which costs more than a single-document write, and runs only on a replica set or a sharded cluster (Part 2). MongoDB has no foreign keys: a check across documents is the app's job, as RideLink's schema document records (`resources/ridelink/schema.md`, section 8).

So RideLink keeps settlement in a relational database, as Part 2 said. The 06 lab's verdict question says the same: the transactional core, ride matching and payments, is a separate question with a different answer.

### Data whose value is in its relationships

Topic 10 uses a network of transfers between bank accounts (`resources/financial-transfers/seed-data.md`). Three of its transfers, in March 2024, form a ring:

''' + _table(("From", "To", "Amount", "Date", "Type"), RING_TRANSFERS) + rf'''

`acct_2049` is Alice Chen's account, which is flagged; `acct_3017` is Bob Rivera's and `acct_7801` is David Okonkwo's. Each account, read on its own, looks ordinary, and so does each transfer. The ring shows only when you follow the money from account to account, and see it come back. A document store reads one account per lookup, so the question becomes a lookup for every hop, with the path remembered along the way. A **property graph** stores each transfer as an edge, with its amount and date, and finds every ring with one pattern. Topic 10's lab writes it as `{RING_PATTERN}`.

### Boundaries: Topics 6, 7 and 11

''' + _table(("Topic", "The boundary is between", "The contract", "Who can change it"), BOUNDARIES) + r'''

Topic 11 follows one ride through RideLink's stores. In its design, the ride and its payment are written to a relational database together, for the reason above. The copy in Sarah's profile (Part 3) is made a moment later, in MongoDB; at the end of the month, Ahmad's rides go into an e-invoice, in XML (Topic 7). Each copy has a trigger, a translation into the other store's model, a delay it can accept, and a plan for when it fails.
'''),
    block("7.1", "7.3", "One index"),
    step("7.1", "Rebuild the database (Part 7 checkpoint)",
         body="`checkpoint(7)` rebuilds RideLink's data as it stands at the end of Part 6: the plans, Sarah's rides, "
              "and 10 users, with Siti's profile fixed. It has no validator, and no index except the one on `_id` "
              "that every collection has. Run it if you skipped a cell or your Colab restarted."),
    code("checkpoint(7)", label="7.1"),
    expect("`Checkpoint: start of Part 7`, then `plans: 4 documents`, `rides: 5 documents` and "
           "`users: 10 documents`."),

    step("7.2", "Ask MongoDB how it finds Siti's profile",
         body="Every app starts with a profile read by `userId`. Topic 5 asked MySQL how it runs a query, with "
              "`EXPLAIN`; MongoDB's form is `explain(\"executionStats\")`. It runs the query and returns MongoDB's "
              "report on how it ran it, instead of the documents. The report is long; two lines matter: `\"stage\"` "
              "under `winningPlan`, the plan MongoDB chose, and `totalDocsExamined`, the number of profiles it read.",
         ask="How many profiles will MongoDB read to find Siti's?"),
    code("%%mongodb\n" + FIND_SITI, label="7.2"),
    answer("**All 10.** `\"stage\": \"COLLSCAN\"` is a collection scan: MongoDB reads every profile and keeps the "
           "ones that match, so `totalDocsExamined` is 10 for one result (`\"nReturned\": 1`). The one index the "
           "collection has, on `_id`, does not help a query on `userId`. With 10 profiles this takes no time; with "
           "millions, every app start would read every profile."),

    step("7.3", "Add an index on userId, and ask again",
         body="An index keeps every profile's `userId` in order, each with the place of its profile, like the index "
              "at the back of a book. RideLink's schema document lists this one as the user lookup index "
              "(`resources/ridelink/schema.md`, section 7). `createIndex` builds it, and the cell asks the same "
              "question again."),
    code("%%mongodb\ndb.users.createIndex({\"userId\": 1})\n" + FIND_SITI, label="7.3"),
    expect("`Created index: userId_1`, then a plan with `\"stage\": \"IXSCAN\"`, an index scan, under "
           "`\"stage\": \"FETCH\"`, which reads the profile the index points to: `\"totalKeysExamined\": 1` and "
           "`\"totalDocsExamined\": 1`. One profile read, not 10. To see the scan again, run 7.1, which rebuilds the "
           "database without the index."),
    md(rf'''
**What an index costs.** Every write to `users` now updates the index too, and the index takes space. So index the fields that frequent reads look up by, and that pick out a few documents: `userId` picks out one profile in {len(ALL_USERS)}, where `role: "driver"` would pick out {DRIVERS}. The 06 lab's Part 5 tries both kinds.

### The 06 lab

The 06 lab builds two MongoDB designs for RideLink's profiles and compares them on one workload, in about two hours:

''' + _table(("Lab part", "What you do", "Where it came up today"), LAB) + r'''

Between Parts 4 and 5 are three short notes, not graded: what keeps a snapshot unchanged, the `ChargeRequest` payment from Part 6, and what a schema cannot check. Part 5 asks 7.2 and 7.3's questions on a bigger `users` collection, with an index on two fields.

### What today showed

Today's question: *many teams read the same user profile. How should it be stored, and how do the teams agree on its shape?*

- **Stored:** one document per user, shaped by how the app reads it. A part gets a collection of its own only when a question says so (Parts 1 to 3).
- **Agreed:** a written contract, changed in steps, and checked where each mistake can be caught (Parts 4 to 6).
- **Not everything belongs there:** settlement stays in a relational database, and data whose value is in its relationships goes to a graph (Part 7).

Next: the 06 lab. Then Topic 7: contracts between companies, written in XML.
'''),
])

P7 = "Part 7 · Wrong choices, and what’s next"


def _excerpt(text, wanted):
    """The lines of a long %%mongodb output that a slide shows: for each text in `wanted`, the first
    line after the last one shown that contains it, without its indentation. "..." marks lines left out
    between two shown lines. The lines are the run's own."""
    lines = text.split("\n")
    out, pos = [], 0
    for want in wanted:
        i = next(j for j in range(pos, len(lines)) if want in lines[j])
        if out and i > pos:
            out.append("...")
        out.append(lines[i].strip())
        pos = i + 1
    return "\n".join(out)


@slide_fn
def p7_title(C, O):
    body = '''
<p class="eyebrow">Part 7 · 15 min</p>
<h1>When is a document store the wrong choice?</h1>
<p class="lede">Settlement, and data whose value is in its relationships. Then the boundaries ahead, one index, and the 06 lab.</p>'''
    return slide("p7-title", body=body, cls="opener", footer=False, notes="""
Parts 1 to 6 argued for keeping the profile in a document store. This part names two kinds of RideLink data that do not belong there, shows how the boundaries in Topics 7 and 11 grow from today’s, and runs one index, which the 06 lab’s Part 5 uses.""")


@slide_fn
def p7_settlement(C, O):
    body = f'''
<p class="lede">When Sarah pays for ride {RIDE["rideId"]} (3.5), the money moves in three records:</p>
<div class="schema">
<div class="tbl main"><p class="tname">{FARE:.2f}</p><p class="what">Sarah’s payment for {RIDE["rideId"]}</p></div>
<p class="op">=</p>
<div class="tbl main"><p class="tname">{SHARE:.2f}</p><p class="what">added to Ahmad’s balance: the fare less his {RATE:.2f} commission (3.6)</p></div>
<p class="op">+</p>
<div class="tbl main"><p class="tname">{COMMISSION:.2f}</p><p class="what">RideLink’s commission</p></div>
</div>
<div class="cards two">
<div class="card"><h3>In a relational database</h3><p class="body">The normal case: one transaction changes all three. Foreign keys and checks run on every write (Topic 5).</p></div>
<div class="card"><h3>In MongoDB</h3><p class="body">Three documents, so every settlement needs a multi-document transaction, which costs more (Part 2). And no foreign keys.</p></div>
</div>
<p class="note">The three must agree, so they change together or not at all. Settlement stays relational, as Part 2 said.</p>'''
    return slide("p7-settlement", eyebrow=P7, title="Settlement: three records that must change together",
                 body=body, notes=f"""
Part 2 promised this. The fare is Sarah’s last ride, from 3.5; the {RATE:.2f} is the rate in Ahmad’s snapshot, from 3.6, the rate he agreed to. If the payment were saved and Ahmad’s balance were not, RideLink would owe him money that no record shows. In a relational database a transaction across several rows is the everyday case, and the schema checks across tables: a balance must belong to a real driver. MongoDB can run a multi-document transaction, on a replica set, at a cost; it has no foreign keys, so checks across documents are the app’s job. RideLink’s schema document, section 8, lists referential integrity as lost in the document model. The profile is the opposite case: most changes touch one document. The 06 lab’s verdict question makes the same split: the transactional core is a separate question.""")


@slide_fn
def p7_ring(C, O):
    parts = []
    for i, (name, kind) in enumerate(RING):
        parts.append(_box(name, kind, main=(name == RING[0][0])))
        if i < len(RING_TRANSFERS):
            parts.append(_arrow("arrow-right", RING_TRANSFERS[i][2]))
    chain = "\n".join(parts)
    body = f'''
<p class="lede">Topic 10’s transfer network: three transfers in March 2024 make a ring.</p>
<div class="schema">
{chain}
</div>
<div class="cards">
<div class="card"><h3>One account at a time</h3><p class="body">Each account’s record looks ordinary, and so does each transfer.</p></div>
<div class="card"><h3>The ring is in the links</h3><p class="body">It shows only when you follow the money from account to account. A document store needs a lookup for every hop.</p></div>
<div class="card"><h3>A property graph</h3><p class="body">Stores each transfer as an edge, with its amount and date, and finds every ring with one pattern.</p></div>
</div>
<div class="runrow"><p class="label">Topic 10’s lab</p><p class="mono">{esc(RING_PATTERN)}</p></div>'''
    return slide("p7-ring", eyebrow=P7, title="Data whose value is in its relationships", body=body, notes="""
This is Topic 10’s data: a network of transfers between bank accounts, with one flagged account, Alice Chen’s. Any one of these transfers would pass a check on its own. The ring is the finding, and it lives in the links, not in any document. MongoDB’s $graphLookup can follow links from document to document, but a question about paths, with a filter on every hop and a ring back to the start, is what a graph database is built for. The pattern reads like the picture: from an account, three to six transfers, back to the same account. Topic 10’s lab finds this ring and one more.""")


@slide_fn
def p7_boundaries(C, O):
    body = '''
<div class="cards">
<div class="card"><p class="label">Topic 6 · today</p><h3>Between teams</h3><p class="body">The profile team and the teams that read its data agree a contract, in JSON Schema, and change it in steps.</p></div>
<div class="card"><p class="label">Topic 7</p><h3>Between companies</h3><p class="body">RideLink’s e-invoices must match an XSD that a standards body publishes. RideLink cannot change it, so it checks each invoice before sending.</p></div>
<div class="card"><p class="label">Topic 11</p><h3>Between stores</h3><p class="body">A ride is written to a relational database with its payment, then copied into Sarah’s profile and, at month end, Ahmad’s e-invoice.</p></div>
</div>
<p class="note">Today the teams agree on a contract. In Topic 7, RideLink follows someone else’s. In Topic 11, it translates between its own stores.</p>
<p class="note">Each copy in Topic 11 has a trigger, a delay it can accept, and a plan for when it fails.</p>'''
    return slide("p7-boundaries", eyebrow=P7, title="Boundaries: between teams, companies and stores",
                 body=body, notes="""
The boundary moves outward. Today the profile team and its readers are in one company: they can agree a change and make it in steps, and the readers’ tests run in the owner’s build. In Topic 7 the contract belongs to someone else, so RideLink can only check its own invoices before sending them. Topic 11 is the capstone: it follows one ride through RideLink’s stores. In its design the ride sits in a relational database with its payment, for the settlement slide’s reason; the copy in Sarah’s profile, Part 3’s capped copy, is made a moment later in MongoDB, and is retried if it fails.""")


@slide_fn
def p7_load(C, O):
    body = f'''
<div class="cols">
{panel_code(C["7.1"], lang="py", cls="w-small")}
{panel_out(O["7.1"])}
<div class="grow stack">
<p class="note">users: the 7 from the seed, Daniel (4.6), Grace (5.2) and Siti (6.2).</p>
<p class="note">No validator, and no index except the one on _id that every collection has.</p>
</div>
</div>'''
    return slide("p7-load", eyebrow=P7, tags=[CHECKPOINT, turn("7.1", "7.3"), run("7.1")],
                 title="Back to the end of Part 6", body=body, notes="""
Your turn: 7.1 to 7.3, about four minutes. 7.1 is for anyone who skipped a cell or whose Colab restarted; running it again does no harm. The checkpoint rebuilds the database, so Part 6’s validator is gone.""")


@slide_fn
def p7_index(C, O):
    before = _excerpt(O["7.2"], ['"stage"', '"totalDocsExamined"'])
    after = _excerpt(O["7.3"], ["Created index", '"IXSCAN"', '"totalDocsExamined"'])
    body = f'''
<div class="cols">
{panel_code(C["7.2"], lang="mongo")}
{panel_out(before, cls="fragment", label="7.2 · Lines to read")}
</div>
<div class="cols">
{panel_code(C["7.3"], lang="mongo")}
{panel_out(after, cls="fragment", label="7.3 · Lines to read")}
</div>
<p class="note good fragment">With the index, MongoDB reads 1 profile instead of all 10. The price: every write to users updates the index too.</p>'''
    return slide("p7-index", eyebrow=P7, tags=[run("7.2"), run("7.3"), ASK],
                 title="How many profiles does MongoDB read to find Siti’s?", body=body, notes="""
Topic 5 asked MySQL the same question with EXPLAIN. The full report is long; the notebook shows all of it, and the slide shows the lines to read. Ask how many profiles MongoDB will read, then reveal: all 10, a collection scan, for one result. 7.3 builds an index on userId and asks again: IXSCAN finds the key in the index, and FETCH, the line above it in the report, reads the one profile it points to. With 10 profiles neither takes any time; with millions, the scan would run on every app start. Index the fields that frequent reads look up by, and that pick out a few documents: userId picks out one profile, role would pick out many. This is the user lookup index in RideLink’s schema document, section 7.""")


@slide_fn
def p7_lab(C, O):
    rows = "".join(f"<tr><td>{_plain(a)}</td><td>{_plain(b)}</td><td>{_plain(c)}</td></tr>"
                   for a, b, c in LAB)
    body = f'''
<table class="t">
<tr class="thead"><th style="width:19%">Lab part</th><th style="width:58%">What you do</th><th style="width:23%">Where today</th></tr>
{rows}
</table>
<p class="note">Part 5 asks 7.2 and 7.3’s questions on a bigger users collection, and which index helps most.</p>'''
    return slide("p7-lab", eyebrow=P7, title="The 06 lab: two designs, one workload", body=body, notes="""
About two hours. Parts 1 and 2 build the two designs from Part 3: one document per user, and a collection per concern. Part 4 runs the same four tasks on both, which is the evidence for Part 6’s verdict. Between Parts 4 and 5 are three short notes, not graded: what keeps a snapshot unchanged, the ChargeRequest from Part 6, and what a schema cannot check. Part 5 is 7.2 and 7.3 on a bigger collection, with an index on two fields, and a question about selectivity, as in Topic 5.""")


@slide_fn
def p7_close(C, O):
    body = '''
<p class="lede">Many teams read the same user profile. How should it be stored, and how do the teams agree on its shape?</p>
<div class="cards">
<div class="card"><h3>Stored: one document per user</h3><p class="body">Shaped by how the app reads it. A part gets a collection of its own only when a question says so.</p></div>
<div class="card"><h3>Agreed: a written contract</h3><p class="body">Changed in steps, and checked where each mistake can be caught.</p></div>
<div class="card"><h3>Not everything belongs there</h3><p class="body">Settlement stays relational; data whose value is in its relationships goes to a graph.</p></div>
</div>
<p class="note">Next: the 06 lab. Then Topic 7: contracts between companies, written in XML.</p>'''
    return slide("p7-close", eyebrow=P7, title="Today’s question", body=body, notes="""
Back to the question from the start. Parts 1 to 3 answered how to store the profile, Parts 4 to 6 how the teams agree on its shape, and Part 7 what does not belong in a document store at all.""")
