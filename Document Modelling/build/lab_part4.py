"""The 06 lab, Part 4 — Check it: a menu contract, warn then error, a reader's test, and a ChargeRequest."""
import json

from kit import CELLS, md, code, step, expect, answer, blank_code, fill_answer
from lab_setup import AMINAH, MENU_ITEM_SRC, rebuild_check
from lab_part2 import UNDER_6_A

IMPORT = '''db.users.insertMany([
  {"userId": "merchant-0893", "displayName": "Aminah", "role": "merchant",
   "businessName": "Aminah Nasi Lemak", "cuisine": "Malay",
   "menu": [{"itemName": "Nasi Lemak", "price": "4.80", "category": "mains"},
            {"itemName": "Teh Tarik", "price": 1.8}]}
])'''
# the cell inserts lab_setup.AMINAH, field for field and in the same order, so checkpoint(5) can replay it
assert json.dumps(json.loads(IMPORT[len("db.users.insertMany("):-1])) == json.dumps([AMINAH])
CLEAR = 'db.users.deleteMany({"userId": "merchant-0893"})'   # so the import can run again
ARRIVES = "%%mongodb\n" + CLEAR + "\n" + IMPORT + "\n" + UNDER_6_A.strip("\n").split("\n", 1)[1]

AUDIT = MENU_ITEM_SRC + '''
PROFILE_CONTRACT["properties"]["menu"] = {"type": "array", "items": MENU_ITEM}

broken = {"$nor": [{"$jsonSchema": PROFILE_CONTRACT}]}
for profile in db.users.find(broken):
    print(profile["displayName"], "breaks the contract")
'''
REQUIRED = '["itemName", "price", "category"]'
assert AUDIT.count(REQUIRED) == 1 and AUDIT.count('{"type": "number"}') == 1
AUDIT_BLANKS = AUDIT.replace(REQUIRED, "___").replace('{"type": "number"}', '{"type": ___}')

# 4.4: the students write both corrections, each with $, as in 1.4
FIXES = ['{"userId": "merchant-0893", "menu.itemName": "Nasi Lemak"}', '{"$set": {"menu.$.price": 4.8}}',
         '{"userId": "merchant-0893", "menu.itemName": "Teh Tarik"}', '{"$set": {"menu.$.category": "drinks"}}']
FIX = '''
db.users.update_one({0},
                    {1})
db.users.update_one({2},
                    {3})
print("Profiles that break the contract:", db.users.count_documents(broken))
'''.format(*FIXES)
FIX_BLANKS = FIX
for piece in FIXES:
    assert FIX_BLANKS.count(piece) == 1
    FIX_BLANKS = FIX_BLANKS.replace(piece, "___")

WARN = '''
db.command("collMod", "users",
           validator={"$jsonSchema": PROFILE_CONTRACT},
           validationAction="warn")

new_item = {"itemName": "Chicken Soup", "price": "3.00", "category": "sides"}
db.users.update_one({"userId": "merchant-0891", "menu.itemName": {"$ne": "Chicken Soup"}},
                    {"$push": {"menu": new_item}})
print("Saved:", db.users.find_one({"userId": "merchant-0891"})["menu"][-1])

logged = [json.loads(line) for line in client.admin.command("getLog", "global")["log"]
          if "Document would fail validation" in line]
print("Logged:", logged[-1]["msg"], "-", logged[-1]["attr"]["document"]["displayName"])
'''

ERROR = '''
db.users.update_one({"userId": "merchant-0891", "menu.itemName": "Chicken Soup"},
                    {"$set": {"menu.$.price": 3.0}})
print("Profiles that break the contract:", db.users.count_documents(broken))
db.command("collMod", "users", validationAction="error")

next_item = {"itemName": "Herbal Soup", "price": "2.50", "category": "sides"}
try:
    db.users.update_one({"userId": "merchant-0891"}, {"$push": {"menu": next_item}})
    print("Saved")
except WriteError as error:
    print("Rejected:", error.details["errmsg"])
'''

READER_TEST = '''
def food_team_test(save_item):
    """The food team's test: an item under $6 must be found by its query."""
    items = client["ridelink_test"]["items"]   # a test database, not RideLink's data
    items.drop()
    save_item(items, "Kaya Toast", 2.8)
    found = items.count_documents({"price": {"$lt": 6}})
    return "pass" if found == 1 else "FAIL: an item under $6 was not found"

def save_today(items, name, price):   # how the profile team's code saves an item today
    items.insert_one({"itemName": name, "price": price})

def save_next(items, name, price):    # its next release: prices as text, with two decimals
    items.insert_one({"itemName": name, "price": f"{price:.2f}"})

print("Today's release:", food_team_test(save_today))
print("Next release:   ", food_team_test(save_next))
'''
assert READER_TEST.count('{"$lt": 6}') == 1 and READER_TEST.count("found == 1") == 1
READER_TEST_BLANKS = READER_TEST.replace('{"price": {"$lt": 6}}', "___").replace("found == 1", "found == ___")

CHARGE = r'''
from jsonschema import validate, ValidationError

CHARGE_REQUEST = {
    "type": "object",
    "required": ["idempotencyKey", "rideId", "amount", "currency", "cardToken"],
    "properties": {
        "idempotencyKey": {"type": "string"},
        "rideId": {"type": "string"},
        "amount": {"type": "string", "pattern": r"^\d+\.\d{2}$"},
        "currency": {"enum": ["SGD", "MYR"]},
        "cardToken": {"type": "string", "pattern": "^tok_"},
    },
    "additionalProperties": False,
}

def send_charge(request):
    """Check a ChargeRequest against the gateway's contract, before sending it."""
    try:
        validate(request, CHARGE_REQUEST)
    except ValidationError as error:
        return "Not sent: " + error.message
    return f"Sent: {request['amount']} {request['currency']} for {request['rideId']}"

charge = {"idempotencyKey": "R-1005-1", "rideId": "R-1005", "amount": "16.50",
          "currency": "SGD", "cardToken": "tok_7Hq2Lw"}
print(send_charge(charge))
print(send_charge({**charge, "amount": 16.5}))
print(send_charge({**charge, "cardNumber": "4242424242424242"}))
'''
assert CHARGE.count('"amount": {"type": "string"') == 1 and CHARGE.count('"additionalProperties": False') == 1
CHARGE_BLANKS = (CHARGE.replace('"amount": {"type": "string"', '"amount": {"type": "___"')
                 .replace('"additionalProperties": False', '"additionalProperties": ___'))

CELLS.extend([
    md(r'''
---

## Part 4 — Check it (~30 min)

The code-along checked the contract in three places, and checked the data first. Here you write a new part of the contract, for the menu, check the data against it, switch the check on in warn mode and then in error mode, write one reader's test, and check a message that goes to another company.
'''),
    step("4.1", "Rebuild the database (Part 4 checkpoint)",
         body="`checkpoint(4)` rebuilds the data as it stands at the end of Part 3: Grace is in, and the passengers' "
              "points are in `rewards.points`. Run it if you skipped a cell or your Colab restarted; if Colab "
              "restarted, run the Setup cells first."),
    code("checkpoint(4)", label="4.1"),
    expect("`Checkpoint: start of Part 4`, then each collection, with 10 documents in `users`."),

    md("### A menu contract, and the data first: 4.2–4.4"),
    step("4.2", "A new merchant's menu arrives from an import",
         body="A new merchant, Aminah Nasi Lemak, joins RideLink. Its menu was not typed into the app: a script "
              "imported it from a spreadsheet and wrote it straight to MongoDB, so the profile team's API never saw "
              "it. The validator checks only what the contract says, and the contract says nothing about menus. The "
              "import first deletes any profile of Aminah's that it saved before, so that it can run again; then it "
              "saves the profile, with `insertMany` and a list of one, as the code-along's 3.4 did. The cell then runs "
              "the food team's query from 2.6."),
    code(ARRIVES, label="4.2"),
    expect("`Deleted 0 document(s)` (1 if you run the cell again), then `Inserted 1 document(s)`, then 5 items "
           "under $6, with Aminah's Teh Tarik but without the Nasi Lemak, at "
           "$4.80. The import saved its price as text, `\"4.80\"`, and MongoDB compares a number only with numbers. "
           "Nothing failed."),

    step("4.3", "Write the menu's contract, and check the data first",
         body="The food team reads each item's name, price and category, and compares prices with numbers. The "
              "profile team writes that down as JSON Schema, as the code-along's contract is written: `required` "
              "lists the fields every item must have, and `properties` gives a field's type. It adds the menu to "
              "`PROFILE_CONTRACT`, then finds the profiles that break the contract, with `$nor`, as in 3.4.",
         task="the fields every item must have, and the type of `price`."),
    blank_code(AUDIT_BLANKS, label="4.3", answers=[REQUIRED, '"number"'], done=AUDIT),
    fill_answer("4.3", AUDIT_BLANKS, "py",
                "The three fields the food team reads are required, and `price` is a `number`, which in MongoDB "
                "matches integers and decimals alike. A field that `properties` gives a type but `required` leaves "
                "out may be missing; when it is there, it must have that type. Aminah's menu breaks both rules: the "
                "Nasi Lemak's price is text, and the Teh Tarik has no `category`."),
    expect("`Aminah breaks the contract`, and nobody else."),

    step("4.4", "Fix the data, then check again",
         body="The profile team asks Aminah for the right values: the Nasi Lemak costs 4.8, as a number, and the Teh "
              "Tarik is a drink, in the category `drinks`. It corrects each item in place, as in 1.4, then checks "
              "again. (4.4 to 4.6 use `broken` from 4.3. If 4.3 still prints the reminder about blanks, fill them in "
              "from its Answer and run it first.)",
         task="the two updates: each finds Aminah's profile, `merchant-0893`, and the item, and sets the one field."),
    blank_code(FIX_BLANKS, label="4.4", answers=FIXES, done=FIX),
    fill_answer("4.4", FIX_BLANKS, "py",
                "Each query names the item, `\"menu.itemName\"`, so that `$` stands for it, as in 1.4. The price goes "
                "in as a number, `4.8`: as text, `\"4.80\"`, it would still break the contract."),
    expect("`Profiles that break the contract: 0`."),

    md("### Warn, then error: 4.5–4.6"),
    step("4.5", "Switch the check on, in warn mode",
         body="Many versions of the merchant app write to `users`, so the profile team switches the new contract on "
              "in **warn** mode first: MongoDB saves every write, and logs each one that breaks the contract, so the "
              "team can find the apps that still send the old shape. Then Ah Huat adds a soup from an old version of "
              "the merchant app, which sends prices as text. The app adds an item only if the menu has none of that "
              "name yet, so running the cell twice adds the soup once. The cell then reads MongoDB's log, which "
              "PyMongo reaches through the `admin` database.",
         ask="Will MongoDB save Ah Huat's new item?"),
    code(WARN, label="4.5"),
    answer("**Yes: in warn mode MongoDB saves it,** and logs `Document would fail validation`, with the whole "
           "document. The cell prints the last such line: it names Ah Huat, so the team can ask Ah Huat to "
           "update the app before any write is rejected."),

    step("4.6", "Then error mode",
         body="Ah Huat updates the app, and the team corrects the soup's price. No profile breaks the contract now, "
              "so the team switches to error mode. Then a phone that still runs the old app adds another soup."),
    code(ERROR, label="4.6"),
    expect("`Profiles that break the contract: 0`, then `Rejected: Document failed validation`. Warn, fix, then "
           "error: the same care as the code-along's rename, which removed the old name only after every reader had switched."),

    md("### A reader's test, and a message to another company: 4.7–4.8"),
    step("4.7", "The food team's test",
         body="The validator checks the contract as the profile team writes it, so it cannot stop the profile team "
              "itself. Suppose the team decides to save prices as text, `\"5.50\"`, to keep the cents exact as "
              "payment messages do (4.8); MongoDB's `Decimal128` type would keep them exact as numbers. It would "
              "change `MENU_ITEM` to match, and the validator would agree.\n\n"
              "Only the food team knows that its query compares `price` with a number. Its test writes that down: it "
              "saves one item the way the profile team's code saves it, into a test database, then counts the items "
              "that the food team's own condition finds. The profile team runs every reader's test in its build, "
              "before each release.",
         task="the food team's condition, as its query in 2.7 has it, and how many items the test should find."),
    blank_code(READER_TEST_BLANKS, label="4.7", answers=['{"price": {"$lt": 6}}', "1"], done=READER_TEST),
    fill_answer("4.7", READER_TEST_BLANKS, "py",
                "The test saves one item, Kaya Toast at $2.80, and runs the food team's condition, items under $6, so "
                "it should find exactly 1. Saved as text, `\"2.80\"`, the item is not found: `$lt` compares a number "
                "only with numbers."),
    expect("`Today's release: pass`, then `Next release:    FAIL: an item under $6 was not found`. The test fails in "
           "the profile team's build, before the release ships: the team keeps prices as numbers, or changes them "
           "in steps, with the food team, as in Part 3."),

    step("4.8", "Check a ChargeRequest before sending it",
         body="To charge Sarah for her last ride, R-1005, RideLink's payments team sends a `ChargeRequest` to a "
              "payment gateway, which is another company: the code-along's Part 5 ends with it. The gateway publishes "
              "its contract in JSON Schema, and RideLink checks each request against it before sending, so a mistake "
              "is caught before any money moves. Three of its rules are about money:\n\n"
              "- **The amount is text with exactly two decimals,** `\"16.50\"`: most programs read a JSON number as "
              "a binary fraction, and in Python `0.1 + 0.2` is `0.30000000000000004`.\n"
              "- **The currency comes from a fixed list.**\n"
              "- **Nothing goes that the contract does not name,** so a card number can never travel in place of the "
              "card's token.\n\n"
              "The cell checks three requests: a correct one, one with the amount as a number, and one with a card "
              "number added. It is Python, so JSON Schema's `true` and `false` are written `True` and `False`.",
         task="the type of `amount`, and the value of `additionalProperties` that refuses any field the contract "
              "does not name."),
    blank_code(CHARGE_BLANKS, label="4.8", answers=["string", "False"], done=CHARGE),
    fill_answer("4.8", CHARGE_BLANKS, "py",
                "`amount` is a `string`, which the `pattern` holds to two decimals; `additionalProperties: False` "
                "refuses any field that `properties` does not name. The `idempotencyKey` lets the gateway spot a "
                "request that arrives twice, so a retry never charges Sarah twice."),
    expect("`Sent: 16.50 SGD for R-1005`, then two requests that are not sent: `16.5 is not of type 'string'`, and "
           "`Additional properties are not allowed ('cardNumber' was unexpected)`."),
    md(r'''
### What Part 4 showed

- **Check the data first.** `$nor` found Aminah's menu, which the import had saved past a contract that said nothing about menus.
- **Warn, fix, then error.** Warn mode saved Ah Huat's text price and logged it; error mode refused the next one.
- **A reader's test catches what the contract allows.** The validator would have accepted prices as text once the contract said so; the food team's test failed first.
- **Across companies, check before sending.** RideLink checks each `ChargeRequest` against the gateway's contract, which the gateway checks again on arrival.
'''),
    rebuild_check(5),
])
