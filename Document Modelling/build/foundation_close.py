"""JSON and MongoDB code-along, close — what you can do now, and a claim for next week."""
from kit import CELLS, SECTIONS, slide_fn, md, slide, esc

CLOSE = "Close"
CLAIM = "Not-so-great support for joins (or complex queries) or transactions"

CAN = [  # (part, what you can do, with what); `code` in backticks, for the notebook's table
    ("1", "Read and write JSON, and tell its types apart", "`json.loads`; `dict`, `list`, `str`, `int`, `float`"),
    ("2", "Find documents, as `SELECT ... WHERE` did", '`find(filter, projection)`, `$gt`, `sort`, `"payment.method"`'),
    ("3", "Search the array inside a document", '`"lines.name"`, `$elemMatch`, `"lines.$"`'),
    ("4", "Add documents, and change them, down to one element",
     '`insertOne`, `"lines.$.quantity"`, `$[line]`, `$push`, `$pull`, `$set`'),
    ("5", "Add documents up, and join", "`aggregate`: `$match`, `$unwind`, `$group`, `$lookup`"),
]

CELLS.extend([
    md(r'''
---

## Close (~5 min)

### What you can do now

| Part | You can | With |
|---|---|---|
''' + "\n".join(f"| {p} | {a} | {b} |" for p, a, b in CAN) + r'''

### A claim for next week

You will often read this about MongoDB:

> *"''' + CLAIM + r'''"*

Next week's code-along puts it to the test, on an app whose many teams read the same user profile.
'''),
])

SECTIONS["s6"] = {"description": "Close: what you can do now, and a claim for next week", "start": "close-can"}


@slide_fn
def close_can(C, O):
    plain = lambda s: s.replace("`", "")
    trs = "".join(f'<tr><td>{p}</td><td>{esc(plain(a))}</td><td><p class="mono">{esc(plain(b))}</p></td></tr>'
                  for p, a, b in CAN)
    body = f'''
<table class="t"><tr class="thead"><th style="width:8%">Part</th><th style="width:40%">You can</th><th style="width:52%">With</th></tr>{trs}</table>
<p class="note">Every query today had its SQL beside it: the shop is the same, kept as documents.</p>'''
    return slide("close-can", eyebrow=f"{CLOSE} · 5 min", title="What you can do now", body=body, notes="""
One row per part. The notebook keeps every cell, with its Answer; it is the reference for the lab work to come. If there is time, ask which row felt least like SQL: usually Part 3, where two conditions can be met by two different lines.""")


@slide_fn
def close_claim(C, O):
    body = f'''
<div class="cols">
<div class="grow stack">
<p class="eyebrow">Today</p>
<p class="lede">The shop’s orders as documents: found, searched, corrected and added up, each query beside its SQL.</p>
</div>
<div class="card quote">
<p class="label">A claim you will often read</p>
<p class="quote-text">“{esc(CLAIM)}”</p>
</div>
</div>
<p class="eyebrow">Next week</p>
<h2 class="statement">Many teams read the same user profile. How should it be stored, and does the claim hold?</h2>'''
    return slide("close-claim", body=body, cls="opener", notes="""
Leave the claim open; do not settle it today. Today they ran a join, $lookup, and a pipeline that added up each product’s sales, as Topic 5’s view did. Next week’s code-along starts from this slide, on an app whose many teams read the same user profile, and comes back to the claim with evidence.""")
