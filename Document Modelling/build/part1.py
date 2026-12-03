"""Part 1 — RideLink: one app, many teams. The profile in MySQL tables."""
from kit import (CELLS, SECTIONS, slide_fn, md, code, block, step, expect, answer, lines,
                 panel_code, panel_out, panel_table, affected, turn, run, ASK, slide, _plain)

SECTIONS["s1"] = {"description": "Part 1: RideLink’s profile in MySQL tables, and what it costs every team that reads it",
                  "start": "p1-title"}

HOME_SCREEN = '''
SELECT u.display_name, s.label, p.type
FROM Users u
JOIN SavedPlaces    s ON s.user_id = u.user_id
JOIN PaymentMethods p ON p.user_id = u.user_id
WHERE u.user_id = '{user}'
ORDER BY s.place_id, p.pm_id;
'''

CELLS.extend([
    md(r'''
---

## Part 1 — RideLink: one app, many teams (~15 min)

RideLink is one app for rides, food delivery and payments. Its users are passengers, drivers and merchants, and every user has a **profile**. Four teams read it:

| Team | Reads from the profile |
|---|---|
| Home screen | display name, saved places, payment methods, reward points |
| Ride matching | role, driver type, vehicle, preferred zones, maximum distance |
| Payments | payment methods, the commission rate a driver or merchant signed up at |
| Promotions | tier, loyalty tier, reward points |

In this part the profile is stored the way you stored data in Topics 4 and 5: in MySQL tables, queried with `%%sql`.
'''),
    block("1.1", "1.5", "Sarah's and Rani's profiles in tables"),
    step("1.1", "Store two passengers' profiles in tables",
         body="Sarah has two saved places and two payment methods. Rani has no saved places and one payment method. "
              "A card has its last four digits and a wallet has a balance, so every payment row leaves one of those two columns empty."),
    code(r'''
%%sql
DROP TABLE IF EXISTS PaymentMethods, SavedPlaces, Users;

CREATE TABLE Users (
    user_id       VARCHAR(20) PRIMARY KEY,
    display_name  VARCHAR(100) NOT NULL,
    phone         VARCHAR(20),
    reward_points INT
);
CREATE TABLE SavedPlaces (
    place_id INT PRIMARY KEY,
    user_id  VARCHAR(20) NOT NULL,
    label    VARCHAR(50),
    address  VARCHAR(200),
    FOREIGN KEY (user_id) REFERENCES Users(user_id)
);
CREATE TABLE PaymentMethods (
    pm_id   INT PRIMARY KEY,
    user_id VARCHAR(20) NOT NULL,
    type    VARCHAR(20),
    last4   CHAR(4),
    balance DECIMAL(10,2),
    FOREIGN KEY (user_id) REFERENCES Users(user_id)
);

INSERT INTO Users VALUES
    ('passenger-1001', 'Sarah Tan', '+6591234567', 2840),
    ('passenger-1003', 'Rani Devi', '+6587001234', 450);
INSERT INTO SavedPlaces VALUES
    (1, 'passenger-1001', 'Home',   '123 Clementi Ave 3'),
    (2, 'passenger-1001', 'Office', '1 Raffles Place');
INSERT INTO PaymentMethods VALUES
    (1, 'passenger-1001', 'card',    '4242', NULL),
    (2, 'passenger-1001', 'grabpay', NULL,   45.00),
    (3, 'passenger-1003', 'grabpay', NULL,   120.00);

SELECT 'Users' AS table_name, COUNT(*) AS row_count FROM Users
UNION ALL SELECT 'SavedPlaces', COUNT(*) FROM SavedPlaces
UNION ALL SELECT 'PaymentMethods', COUNT(*) FROM PaymentMethods;
''', label="1.1"),
    expect("A table of row counts: `Users` 2, `SavedPlaces` 2, `PaymentMethods` 3."),

    step("1.2", "Load Sarah's home screen with one query",
         body="The home screen needs Sarah's name, her saved places and her payment methods. One query joins the three tables. "
              "Sarah has 2 saved places and 2 payment methods."),
    code("%%sql" + HOME_SCREEN.format(user="passenger-1001"), label="1.2"),
    expect("**4 rows.** Row multiplication: the join pairs every saved place with every payment method (2 × 2), "
           "so each place appears twice, each payment method appears twice, and Sarah's name appears four times. "
           "The app has to remove the duplicates."),

    step("1.3", "Run the same query for Rani",
         ask="Rani has no saved places and one payment method. What will the query return for her?"),
    code("%%sql" + HOME_SCREEN.format(user="passenger-1003"), label="1.3"),
    answer("**No rows.** An inner join keeps a user only when every joined table has a matching row. "
           "Rani has no saved places, so she disappears, payment method and all, and nothing raises an error. "
           "Her home screen would be blank."),

    step("1.4", "Keep Rani with a LEFT JOIN",
         body="`LEFT JOIN` keeps every user and pads the missing side with `NULL`, which the `%%sql` output shows as `None`."),
    code(r'''
%%sql
SELECT u.display_name, s.label, p.type
FROM Users u
LEFT JOIN SavedPlaces    s ON s.user_id = u.user_id
LEFT JOIN PaymentMethods p ON p.user_id = u.user_id
ORDER BY u.user_id, s.place_id, p.pm_id;
''', label="1.4"),
    expect("5 rows: Sarah's 4, and one for Rani: `Rani Devi`, `None`, `grabpay`."),

    step("1.5", "Rebuild the profile the app needs",
         body="The app does not want rows. It wants one nested object per user, in the shape its screens read. "
              "Every team that reads the profile from these tables needs code like `load_profile`: "
              "it removes the duplicates and nests the rows again. It runs in Python; `engine`, "
              "from the Helpers cell, connects Python to the same MySQL database."),
    code(r'''
from sqlalchemy import text

PROFILE_SQL = text("""
SELECT u.user_id, u.display_name, u.reward_points,
       s.place_id, s.label, s.address,
       p.pm_id, p.type, p.last4, p.balance
FROM Users u
LEFT JOIN SavedPlaces    s ON s.user_id = u.user_id
LEFT JOIN PaymentMethods p ON p.user_id = u.user_id
WHERE u.user_id = :user_id
ORDER BY s.place_id, p.pm_id
""")

def load_profile(user_id):
    with engine.connect() as conn:
        rows = conn.execute(PROFILE_SQL, {"user_id": user_id}).fetchall()
    user_id, name, points = rows[0][:3]
    places, methods = {}, {}
    for row in rows:
        place_id, label, address, pm_id, pm_type, last4, balance = row[3:]
        if place_id is not None:
            places[place_id] = {"label": label, "address": address}
        if pm_id is not None:
            method = {"type": pm_type, "last4": last4, "balance": balance}
            methods[pm_id] = {k: v for k, v in method.items() if v is not None}
    return {"userId": user_id, "displayName": name, "rewardPoints": points,
            "savedPlaces": list(places.values()),
            "paymentMethods": list(methods.values())}

show(load_profile("passenger-1001"))
show(load_profile("passenger-1003"))
''', label="1.5"),
    expect("Sarah's profile with 2 saved places and 2 payment methods, with no duplicates. "
           "Rani's profile with an empty `savedPlaces` list and her wallet."),

    block("1.6", "1.7", "A new feature"),
    step("1.6", "Run the promotions team's nightly job",
         body="The promotions team wrote this job last year. It reads every user's reward points to decide who gets an offer. "
              "Run it now, before anything changes."),
    code(r'''
def promotions_job():
    with engine.connect() as conn:
        rows = conn.execute(text("SELECT * FROM Users")).fetchall()
    for user_id, name, phone, points in rows:
        print(f"{name}: {points} points")

promotions_job()
''', label="1.6"),
    expect("`Sarah Tan: 2840 points` and `Rani Devi: 450 points`."),

    step("1.7", "Add a feature: wheelchair access",
         body="The product team wants to record whether a passenger needs a wheelchair-accessible car. In tables, that means a migration: "
              "a new column in `Users`, or a new table that interested readers join. The profile team adds a column "
              "(`%sql` runs one SQL statement from a Python cell).",
         ask="What happens when the promotions job runs after the migration?"),
    code(r'''
%sql ALTER TABLE Users ADD COLUMN needs_wheelchair BOOLEAN DEFAULT FALSE

try:
    promotions_job()
except ValueError as error:
    print("Promotions job failed:", error)
''', label="1.7"),
    answer("**`Promotions job failed: too many values to unpack (expected 4)`** (the wording varies a little between Python versions). "
           "The job unpacks every row of `SELECT *` into four names, so it depended on `Users` having exactly four columns. "
           "Nothing in the database recorded that dependency, so the profile team could not have known. "
           "(If you run the cell twice, `%sql` also reports that the column already exists.)"),

    md(r'''
### What Part 1 showed

- **Rows, not profiles.** One query over three tables returned 4 rows for one user, with every place and payment method repeated.
- **Quiet gaps.** An inner join dropped Rani, and nothing raised an error.
- **Everyone rebuilds the shape.** `load_profile` exists only to turn rows back into the nested profile the app reads.
- **Changes reach every reader.** One new column broke a job that the profile team did not know depended on the table's shape.

Part 2 keeps each profile as one document, in the shape the app reads it.
'''),
])

P1 = "Part 1 · RideLink"


@slide_fn
def p1_title(C, O):
    rows = [
        ("Home screen", "display name, saved places, payment methods, reward points"),
        ("Ride matching", "role, driver type, vehicle, preferred zones, maximum distance"),
        ("Payments", "payment methods, the commission rate a driver or merchant signed up at"),
        ("Promotions", "tier, loyalty tier, reward points"),
    ]
    trs = "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in rows)
    body = ('''
<p class="eyebrow">Part 1 · 15 min</p>
<h1>RideLink: one app, many teams</h1>
<p class="lede">One app for rides, food and payments. Passengers such as Sarah Tan, drivers such as Ahmad Ibrahim and merchants such as Ah Huat Chicken Rice each have a profile, with different fields for each role. Four teams read it:</p>
<table class="t"><tr class="thead"><th style="width:22%">Team</th><th style="width:78%">Reads from the profile</th></tr>'''
            + trs + "</table>")
    return slide("p1-title", body=body, cls="opener", footer=False, notes="""
Part 1 uses MySQL only, with the same %%sql cells as Topics 4 and 5. Anyone still waiting for MongoDB to install can catch up in Part 2.

A driver’s profile has a vehicle and a licence; a merchant’s has a menu. Different fields per role matters in Part 2. Ask: if the profile team renamed “saved places”, which team would notice first? Keep this table in mind; Part 4 comes back to it as the contract.""")


@slide_fn
def p1_tables(C, O):
    def tbl(name, cols, extra=""):
        rows = "<br>".join(_plain(c) for c in cols)
        return f'<div class="tbl {extra}"><p class="tname">{name}</p><p class="mono">{rows}</p></div>'

    def link(kind):
        return f'<div class="link"><x-shape kind="{kind}" class="arrow"></x-shape><p class="linklabel">user_id</p></div>'

    body = f'''
<div class="schema">
{tbl("SavedPlaces", ["place_id  PK", "user_id   FK", "label", "address"])}
{link("arrow-right")}
{tbl("Users", ["user_id        PK", "display_name", "phone", "reward_points"], "main")}
{link("arrow-left")}
{tbl("PaymentMethods", ["pm_id    PK", "user_id  FK", "type", "last4", "balance"])}
</div>
<div class="runrow">
<p class="lede grow">Create the three tables in MySQL and load Sarah’s and Rani’s rows.</p>
{panel_table(O["1.1#table"], cls="w-out", status=affected(O["1.1"]))}
</div>'''
    return slide("p1-tables", eyebrow=P1, tags=[turn("1.1", "1.5"), run("1.1")],
                 title="In tables, the profile is spread over three tables", body=body, notes="""
Your turn: 1.1 to 1.5, about six minutes in all. Run 1.1 together, then 1.2, and stop at 1.3’s question. Point out the payment table: a card has last4 and no balance, a wallet the reverse, so every row has an empty column.""")


@slide_fn
def p1_join(C, O):
    table = O.get("1.3#table")
    rani = (panel_table(table, cls="fragment", label="1.3 · Rani, the same query", status=affected(O["1.3"])) if table
            else panel_out(affected(O["1.3"]) or O["1.3"], cls="fragment", label="1.3 · Rani, the same query"))
    body = f'''
<p class="lede">Sarah has 2 saved places and 2 payment methods. Rani has none, and one payment method.</p>
<div class="cols">
<div class="grow stack">
{panel_code(C["1.2"], lang="sql")}
{rani}
</div>
{panel_table(O["1.2#table"], label="1.2 · Sarah", status=affected(O["1.2"]))}
</div>
<p class="note bad fragment">No rows, and no error: an inner join drops a user who is missing from any joined table.</p>'''
    return slide("p1-join", eyebrow=P1, tags=[run("1.2"), run("1.3"), ASK],
                 title="4 rows for Sarah. What will Rani get?", body=body, notes="""
Sarah’s 4 rows are row multiplication, from Topic 4: the join pairs each saved place with each payment method (2 × 2), so her name comes back four times and the app has to remove the duplicates.

Then ask for answers before anyone runs 1.3. Most people expect one row, for her payment method. Rani’s home screen would be blank, and no error says why: the first quiet failure of the day. Then 1.4 and 1.5.""")


@slide_fn
def p1_left_join(C, O):
    body = f'''
<div class="cols">
{panel_code(C["1.4"], lang="sql", cls="grow")}
{panel_table(O["1.4#table"], status=affected(O["1.4"]))}
</div>
<p class="note">Rani is back, as one row padded with NULL, which %%sql shows as None. The app now has to handle duplicates for Sarah and NULLs for Rani.</p>'''
    return slide("p1-left-join", eyebrow=P1, tags=[run("1.4")],
                 title="A LEFT JOIN keeps Rani, padded with NULL", body=body, notes="""
NULL padding, from Topic 4. The fix is easy once you know it is needed. The point is what the app now receives: duplicates for one user, NULLs for another. Next: the code that turns this back into a profile.""")


def _between(src, first_marker, last_marker):
    src_lines = src.split("\n")
    a = next(i for i, l in enumerate(src_lines) if first_marker in l)
    b = next(i for i, l in enumerate(src_lines) if last_marker in l and i >= a)
    return src_lines[a:b + 1]


@slide_fn
def p1_rebuild(C, O):
    body = f'''
{panel_code(_between(C["1.5"], "def load_profile", '"paymentMethods": list'), lang="py")}'''
    return slide("p1-rebuild", eyebrow=P1, tags=[run("1.5")],
                 title="Every reader rebuilds the profile from rows", body=body, notes="""
Every team that reads the profile from tables needs code like this. Walk through it quickly: the query is the LEFT JOIN from 1.4; dictionaries keyed by id remove the duplicates, and NULLs are dropped. None of this is about the business. It is the cost of the storage shape not matching the app’s shape.""")


@slide_fn
def p1_rebuilt(C, O):
    out = O["1.5"].split("\n")
    end = out.index("}")
    sarah, rani = "\n".join(out[:end + 1]), "\n".join(out[end + 1:])
    body = f'''
<div class="cols">
{panel_out(sarah, cls="w-sarah", label="Sarah, passenger-1001")}
{panel_out(rani, cls="grow", label="Rani, passenger-1003")}
</div>
<p class="note">Part 2 stores each profile as one nested document like these.</p>'''
    return slide("p1-rebuilt", eyebrow=P1, tags=[run("1.5")],
                 title="The profile the app needs", body=body, notes="""
Point at Rani’s empty list: in a nested profile, having no saved places is just an empty array, not a row that a join can lose.""")


@slide_fn
def p1_job(C, O):
    body = f'''
<p class="lede">The promotions team wrote this nightly job last year. It reads every user’s points to decide who gets an offer.</p>
<div class="cols">
{panel_code(lines(C["1.6"], 1, 5), lang="py")}
{panel_out(O["1.6"], cls="grow")}
</div>
<p class="note good">It works today.</p>'''
    return slide("p1-job", eyebrow=P1, tags=[turn("1.6", "1.7"), run("1.6")],
                 title="The promotions team’s nightly job", body=body, notes="""
Your turn: 1.6 and 1.7, about three minutes. Nothing special about this code: it reads the table as it is today. Ask whether anyone spots a risk before moving on.""")


@slide_fn
def p1_migration(C, O):
    body = f'''
<p class="lede">The product team wants wheelchair access recorded, so the profile team adds a column to Users.</p>
{panel_code(C["1.7"], lang="py")}
{panel_out(O["1.7"], cls="fragment")}
<p class="note bad fragment">The job depended on Users having exactly four columns, and nothing recorded that.</p>'''
    return slide("p1-migration", eyebrow=P1, tags=[run("1.7"), ASK],
                 title="The profile team adds a column. What happens to the job?", body=body, notes="""
Ask who has to be told before the change ships, then ask for answers before running. The job unpacked every row of SELECT * into four names. The profile team had no way to know: nothing in the database records who reads a table, or how.

The other option, a new table, would have spared this job, but every reader that needs the feature adds another join. Either way, every team that reads these tables has to check its code.

What Part 1 showed is in the notebook: rows, not profiles; quiet gaps; everyone rebuilds; changes reach every reader. Part 2’s title slide recaps it.""")
