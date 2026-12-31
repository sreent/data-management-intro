"""Close — When is a document store the wrong choice? The 06 lab, and what comes next."""
from pathlib import Path

from kit import CELLS, SECTIONS, slide_fn, md, slide, recap
from part4 import _plain, _table
from seed import RIDES, USERS

SECTIONS["close"] = {"description": "Close: when a document store is the wrong choice (settlement, and data whose "
                                    "value is in its relationships), today's question answered, the boundaries in "
                                    "Topics 7 and 11, and the 06 lab, which tests today's answer",
                     "start": "close-title"}

RESOURCES = Path(__file__).resolve().parents[2] / "resources"

# Settlement: Sarah's last ride from Part 3 (R-1005, inserted in 3.4), and the commission rate in
# Ahmad's snapshot (3.5), the rate he agreed to at sign-up. One payment, three records.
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

# Topic 10's fraud ring 1 (resources/financial-transfers/seed-data.md, Sections 2 and 3):
# acct_2049 is Alice Chen's flagged account, acct_3017 Bob Rivera's, acct_7801 David Okonkwo's
RING_TRANSFERS = [("acct_2049", "acct_3017", "$8,000", "2024-03-01", "wire"),
                  ("acct_3017", "acct_7801", "$12,000", "2024-03-05", "wire"),
                  ("acct_7801", "acct_2049", "$7,000", "2024-03-08", "wire")]
_TRANSFERS_MD = (RESOURCES / "financial-transfers" / "seed-data.md").read_text()
assert all(f"| {' | '.join(t)} |" in _TRANSFERS_MD for t in RING_TRANSFERS)
assert all(owner in _TRANSFERS_MD for owner in ("acct_2049 (Alice Chen, flagged)", "acct_3017 (Bob Rivera)",
                                                 "acct_7801 (David Okonkwo)"))
# Topic 10's lab, Q7: the pattern that finds every ring of 3 to 6 transfers
RING_PATTERN = "MATCH p = (a:Account)-[:TRANSFERRED_TO*3..6]->(a)"
_TOPIC10_LAB = (RESOURCES.parent / "Property Graphs" / "10-lab-property-graphs-cypher-traversal.ipynb").read_text()
assert RING_PATTERN in _TOPIC10_LAB

# The boundaries in Topics 6, 7 and 11: the notebook's table, and a line on slide close-question
BOUNDARIES = [
    ("6, today", "A service and the teams that read its data", "JSON Schema, which the teams agree on",
     "The teams together, in steps"),
    ("7", "RideLink and the e-invoicing network", "An XSD that a standards body publishes",
     "Not RideLink: it checks each invoice before sending"),
    ("11", "RideLink's own stores", "Each copy, translated into another data model", "RideLink, on both sides"),
]

# The 06 lab: what each part tests from today. The notebook's table and slide close-lab
LAB = [
    ("What goes where: Design B, beside today's design", "Part 3's three questions"),
    ("A change of your own: a new role, a new type, in steps", "Part 4: safe changes; a rename in three steps"),
    ("Check it: a menu contract, warn then error, a reader's test", "Part 5: the data first, then three places"),
    ("Make the rides team's query fast: an index, and `explain()`", "Part 4's matching query; Topic 5's `EXPLAIN`"),
    ("Your verdict: which design, and how the teams agree on its shape", "Today's question"),
]

CELLS.extend([
    md(r'''
---

## Close — When is a document store the wrong choice? (~10 min)

Parts 1 to 5 kept RideLink's profiles in MongoDB, for the reasons in Part 2: the app reads a profile in one go, in its own shape, and most changes touch one document. Not all of RideLink's data works like that. This close looks at two kinds that belong in other stores, answers today's question, shows how the boundaries in Topics 7 and 11 grow from today's, and ends with the 06 lab, which tests today's answer.

### Settlement: three records that must change together

When Sarah pays for her last ride, R-1005 (3.4), the money moves in three records:

''' + _table(("Record", "What changes"), SETTLEMENT) + rf'''

The {RATE:.2f} is the commission rate in Ahmad's snapshot (3.5), the rate he agreed to at sign-up. The three records must agree, {SHARE:.2f} + {COMMISSION:.2f} = {FARE:.2f}, so they change together or not at all: if the payment were saved and Ahmad's balance were not, RideLink would owe him money that no record shows.

- **In a relational database** this is the normal case. One transaction changes all three records, and foreign keys and checks run on every write: a balance must belong to a real driver, an amount must be positive (Topic 5).
- **In MongoDB** the three records are three documents, so every settlement needs a multi-document transaction, which costs more than a single-document write, and runs only on a replica set or a sharded cluster (Part 2). MongoDB has no foreign keys: a check across documents is the app's job, as RideLink's schema document records (`resources/ridelink/schema.md`, section 8). Nor can the three be one document: Ahmad's balance is shared by all his rides (Part 3's second question), so it cannot sit inside any one of them.

So RideLink keeps settlement in a relational database, as Part 2 said. The 06 lab's verdict question says the same: the transactional core, ride matching and payments, is a separate question with a different answer.

### Data whose value is in its relationships

Topic 10 uses a network of transfers between bank accounts (`resources/financial-transfers/seed-data.md`). Three of its transfers, in March 2024, form a ring: {RING_TRANSFERS[0][2]} from Alice Chen's flagged account, `{RING_TRANSFERS[0][0]}`, to Bob Rivera's, {RING_TRANSFERS[1][2]} on to David Okonkwo's, and {RING_TRANSFERS[2][2]} back to Alice's. Each account, read on its own, looks ordinary, and so does each transfer. The ring shows only when you follow the money from account to account, and see it come back. A document store reads one account per lookup, so the question becomes a lookup for every hop. A **property graph** stores each transfer as an edge, with its amount and date, and finds every ring with one pattern; Topic 10's lab writes it as `{RING_PATTERN}`.

### What today showed

Today's question: *many teams read the same user profile. How should it be stored, and how do the teams agree on its shape?*

- **Stored:** one document per user, shaped by how the app reads it. A part gets a collection of its own only when a question says so (Parts 1 to 3).
- **Agreed:** a written contract, changed in steps (Part 4), and checked where each mistake can be caught (Part 5).
- **Not everything belongs there:** settlement stays in a relational database, and data whose value is in its relationships goes to a graph (Topic 10).

### Boundaries: Topics 6, 7 and 11

''' + _table(("Topic", "The boundary is between", "The contract", "Who can change it"), BOUNDARIES) + r'''

Topic 11 follows one ride through RideLink's stores. In its design, the ride and its payment are written to a relational database together, for the settlement reason above. The copy in Sarah's profile (Part 3) is made a moment later, in MongoDB; at the end of the month, Ahmad's rides go into an e-invoice, in XML (Topic 7). Each copy has a trigger, a translation into the other store's model, a delay it can accept, and a plan for when it fails.

### Next: test today's answer in the 06 lab

Today argued for one design. The 06 lab, about two and a half hours, builds the other one too, compares the two on three tasks, and asks for a verdict that cites the results. It opens with a short warm-up on arrays: finding one element, then correcting it, as last week's code-along did with an order's lines.

''' + _table(("In the lab", "What it tests from today"), LAB) + r'''

To make the rides team's query fast, the lab asks MongoDB how it runs that query, with `explain("executionStats")`, MongoDB's form of Topic 5's `EXPLAIN`. Two lines of its report matter: `"stage"`, where `COLLSCAN` means MongoDB read every document and `IXSCAN` that it used an index, and `totalDocsExamined`, the number of documents it read.

Then Topic 7: contracts between companies, written in XML.
'''),
])

CLOSE = "Close · Wrong choices, and what’s next"


@slide_fn
def close_title(C, O):
    body = '''
<p class="eyebrow">Close · 10 min</p>
<h1>When is a document store the wrong choice?</h1>
<p class="lede">Settlement, whose records must change together. Then today’s question, answered, and the 06 lab, which tests the answer.</p>
''' + recap("Part 5 showed", "Check the data first, then switch the check on. The API says why, the database catches "
                             "every writer, and only the readers’ tests catch the owner’s own changes.")
    return slide("close-title", body=body, cls="opener", notes="""
Parts 4 and 5 in one line: write the contract down, change it in steps, and check it where each mistake can be caught. Parts 1 to 5 argued for keeping the profile in a document store. The close names the RideLink data that does not belong there, answers today’s question with the boundaries in Topics 7 and 11, and ends with the 06 lab, which tests today’s answer.""")


@slide_fn
def close_settlement(C, O):
    body = f'''
<p class="lede">When Sarah pays for ride {RIDE["rideId"]} (3.4), the money moves in three records:</p>
<div class="schema">
<div class="tbl main"><p class="tname">{FARE:.2f}</p><p class="what">Sarah’s payment for {RIDE["rideId"]}</p></div>
<p class="op">=</p>
<div class="tbl main"><p class="tname">{SHARE:.2f}</p><p class="what">added to Ahmad’s balance: the fare less his {RATE:.2f} commission (3.5)</p></div>
<p class="op">+</p>
<div class="tbl main"><p class="tname">{COMMISSION:.2f}</p><p class="what">RideLink’s commission</p></div>
</div>
<div class="cards two">
<div class="card"><h3>In a relational database</h3><p class="body">The normal case: one transaction changes all three. Foreign keys and checks run on every write (Topic 5).</p></div>
<div class="card"><h3>In MongoDB</h3><p class="body">Three documents, so every settlement needs a multi-document transaction, which costs more (Part 2). And no foreign keys.</p></div>
</div>
<p class="note">The three must agree, so they change together or not at all. Settlement stays relational, as Part 2 said.</p>'''
    return slide("close-settlement", eyebrow=CLOSE, title="Settlement: three records that must change together",
                 body=body, notes=f"""
Part 2 promised this. The fare is Sarah’s last ride, from 3.4; the {RATE:.2f} is the rate in Ahmad’s snapshot, from 3.5, the rate he agreed to. If the payment were saved and Ahmad’s balance were not, RideLink would owe him money that no record shows. In a relational database a transaction across several rows is the everyday case, and the schema checks across tables: a balance must belong to a real driver. MongoDB can run a multi-document transaction, on a replica set, at a cost; it has no foreign keys, so checks across documents are the app’s job. RideLink’s schema document, section 8, lists referential integrity as lost in the document model. If someone asks why the three are not one document: Ahmad’s balance is shared by all his rides, Part 3’s second question, so it cannot sit inside any one of them. Whatever the design, a settlement writes at least two documents. The profile is the opposite case: most changes touch one document. The 06 lab’s verdict question makes the same split: the transactional core is a separate question.""")


@slide_fn
def close_question(C, O):
    body = '''
<p class="lede">Many teams read the same user profile. How should it be stored, and how do the teams agree on its shape?</p>
<div class="cards">
<div class="card"><h3>Stored: one document per user</h3><p class="body">Shaped by how the app reads it. A part gets a collection of its own only when a question says so.</p></div>
<div class="card"><h3>Agreed: a written contract</h3><p class="body">Changed in steps, and checked where each mistake can be caught.</p></div>
<div class="card"><h3>Not everything belongs there</h3><p class="body">Settlement stays relational. Data whose value is in its relationships goes to a graph: in Topic 10, a ring of transfers shows only when you follow the money.</p></div>
</div>
<p class="note">Today the teams agree on a contract. In Topic 7, a company must follow a contract that it cannot change. In Topic 11, RideLink translates between its own stores.</p>'''
    return slide("close-question", eyebrow=CLOSE, title="Today’s question", body=body, notes="""
Back to the question from the start. Parts 1 to 3 answered how to store the profile, Parts 4 and 5 how the teams agree on its shape, and the close what does not belong in a document store at all.

Topic 10’s data is a network of transfers between bank accounts. Three transfers in March 2024 form a ring, from Alice Chen’s flagged account and back. Each account and each transfer looks ordinary on its own; the ring shows only when you follow the money from account to account, which a graph database does with one pattern. The notebook has the details.

The boundary moves outward. Today the profile team and its readers are in one company: they can agree a change and make it in steps, and the readers’ tests run in the owner’s build. In Topic 7 the contract is an XSD that a standards body publishes, so a company that sends e-invoices can only check its own invoices before it sends them. Topic 11 is the capstone: it follows one ride through RideLink’s stores. In its design the ride sits in a relational database with its payment, for the settlement slide’s reason; the copy in Sarah’s profile, Part 3’s capped copy, is made a moment later in MongoDB, and at month end Ahmad’s rides go into an e-invoice. Each copy has a trigger, a delay it can accept, and a plan for when it fails. The notebook has the boundaries as a table.""")


@slide_fn
def close_lab(C, O):
    rows = "".join(f"<tr><td>{_plain(a)}</td><td>{_plain(b)}</td></tr>" for a, b in LAB)
    body = f'''
<p class="lede">Today argued for one design. The lab builds the other one too, compares the two on three tasks, and your verdict cites the results.</p>
<table class="t">
<tr class="thead"><th style="width:58%">In the lab</th><th style="width:42%">What it tests from today</th></tr>
{rows}
</table>
<p class="note">Then Topic 7: contracts between companies, written in XML.</p>'''
    return slide("close-lab", eyebrow=CLOSE, title="Next: test today’s answer in the 06 lab", body=body, notes="""
About two and a half hours, and it follows today’s parts in order. It opens with a short warm-up on arrays: finding one element, then correcting it, as last week’s code-along did with an order’s lines. Design B is the other extreme from Part 3: every part of the profile in a collection of its own. The lab’s Part 2 runs three tasks on both designs: Sarah’s home screen, a change to two of her payment methods, and a question across every merchant’s menu. Those results, with the index part on today’s design, are the evidence for the verdict’s choice of design. The change of their own repeats Part 4’s steps with a new role and a new type; the checks repeat Part 5 on new data, including the ChargeRequest from the end of Part 5 in the notebook. They are the evidence for its last question: how the teams agree on the shape.

The index part is Topic 5’s EXPLAIN in MongoDB’s form, explain("executionStats"), on the rides team’s matching query. Two lines to read: the stage, COLLSCAN for a scan of every document or IXSCAN for an index, and totalDocsExamined, the number of documents read.

Then Topic 7: the boundary moves to contracts between companies, written in XML.""")
