"""The 06 lab: its title, setup and helper cells.

The lab starts where the code-along ended. Its Helpers cell rebuilds that state
(checkpoint(1)), with the contract that the code-along put on `users` as a
validator, and then what each earlier part of the lab changed (checkpoint(n)).
The contract's text is the code-along's own, read from part5.py.
"""
import json
import re
from pathlib import Path

from kit import CELLS, md, code, expect, check
from seed import helpers_data

COLAB_URL = ("https://colab.research.google.com/github/sreent/data-management-intro/"
             "blob/main/Document%20Modelling/06-lab-document-modelling.ipynb")

# The code-along's contract (part5.py, step 5.3), word for word
_PART5 = (Path(__file__).resolve().parent / "part5.py").read_text()
CONTRACT_SRC = re.search(r"^PROFILE_CONTRACT = \{\n.*?^\}\n", _PART5, flags=re.M | re.S).group(0)

# Grace signs up in Part 3, with a role the contract does not have yet
GRACE = {"userId": "admin-2001", "displayName": "Grace Lee", "role": "corporate_admin",
         "companyId": "company-001"}

# Aminah's menu arrives in Part 4 from a bulk import, with a price saved as text and an item
# with no category
AMINAH = {"userId": "merchant-0893", "displayName": "Aminah", "role": "merchant",
          "businessName": "Aminah Nasi Lemak", "cuisine": "Malay",
          "menu": [{"itemName": "Nasi Lemak", "price": "4.80", "category": "mains"},
                   {"itemName": "Teh Tarik", "price": 1.8}]}

# Part 4's menu contract: each item has a name (text), a price (a number) and a category
MENU_ITEM_SRC = '''MENU_ITEM = {
    "required": ["itemName", "price", "category"],
    "properties": {
        "itemName": {"type": "string"},
        "price": {"type": "number"},
    },
}'''

# Part 2's Design B: each of these fields moves out of the profile, to a collection of its own
MOVES_TO_SRC = '''MOVES_TO = {
    "savedPlaces": "savedPlaces_b", "paymentMethods": "paymentMethods_b", "menu": "menuItems_b",
    "ridePreferences": "preferences_b", "preferences": "preferences_b", "operatingHours": "preferences_b",
    "vehicle": "vehicles_b", "bike": "vehicles_b", "license": "vehicles_b", "earnings": "earnings_b",
}'''

# 2.3: the split itself. The Helpers cell runs the same lines in checkpoint(3) and later.
SPLIT_SRC = '''for name in ["users_b", *sorted(set(MOVES_TO.values()))]:
    db[name].drop()

for profile in db.users.find({}, {"_id": 0}):
    user_id = profile["userId"]
    parts = {}   # collection -> this user's document there, for the fields that are objects
    for field, value in profile.items():
        target = MOVES_TO.get(field)
        if target and isinstance(value, list):    # a list: one document per element
            link = "merchantId" if target == "menuItems_b" else "userId"   # as in the seed file
            for element in value:
                db[target].insert_one({link: user_id, **element})
        elif target:                              # an object: one document per user
            parts.setdefault(target, {"userId": user_id})[field] = value
    for target, doc in parts.items():
        db[target].insert_one(doc)
    db.users_b.insert_one({field: value for field, value in profile.items()
                           if field not in MOVES_TO})'''


def _indent(src, n=8):
    return "\n".join((" " * n + line) if line else "" for line in src.split("\n"))


def _data(name, value):
    text = json.dumps(value, ensure_ascii=False)
    assert "'''" not in text
    return f"{name} = json.loads(r'''{text}''')"


CELLS.extend([
    md(f'<a href="{COLAB_URL}" target="_parent"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open In Colab"/></a>'),
    md(r'''
# Topic 6 Lab — Document Modelling: Test Today's Answer

This lab follows the Topic 6 code-along. The code-along argued for one design: each user's profile in one document, shaped by how the app reads it, with a part moved out only when one of three questions says so; and a contract, written down, changed in steps, and checked. This lab tests that answer. It builds the other extreme, **Design B**, runs the same tasks on both designs, and ends with your verdict, which cites your own results.

It starts where the code-along ended: the same RideLink data, every driver's zones under `serviceAreas`, and the contract on the `users` collection as a validator, in error mode. Each part takes a part of the code-along a step further:

| Part | What it tests from the code-along |
|---|---|
| 1 · Warm-up: find one element in a list, then correct it (~20 min) | Part 2's updates, inside a list: `$elemMatch`, `$`, `$[item]` and `$pull` |
| 2 · What goes where: Design B, beside today's design (~35 min) | Part 3's three questions |
| 3 · A change of your own: a new value, a new type, in steps (~30 min) | Part 4: safe changes; a rename in three steps |
| 4 · Check it: a menu contract, warn then error, a reader's test (~30 min) | Part 5: the data first, then three places |
| 5 · Make the rides team's query fast: an index, and `explain()` (~15 min) | Part 4's matching query; Topic 5's `EXPLAIN` |
| 6 · Your verdict: which design for RideLink, and how its teams agree on the shape (~15 min) | Today's question |

**How the lab works**

- As in the code-along, each step has a number, such as **▶ 2.3**, and one cell.
- Some steps ask a question under **Before you run**. Write your answer down, then run the cell.
- Cells with blanks, `___`, ask you to write the part of the query that the step is about: **Fill in the blanks** says what it must do, and the step's text gives the rule, not the code. Work it out, run the cell, and compare with the **Expected** line. While a blank is left, the cell only prints a reminder. Stuck? The collapsed **Answer** under the cell has the completed code, and why.
- Under each cell, an **Expected** line or a collapsed **Answer** says what you should see.
- Keep a note of what each task shows. Part 6 asks for your verdict, and for the step numbers of the results it rests on.

**If you get stuck, or Colab restarts:** each part starts with a checkpoint cell that rebuilds the database as it stands at the start of that part. If Colab restarted, run the Setup cells first.

**Time budget:** Setup ~5 min | Part 1 ~20 | Part 2 ~35 | Part 3 ~30 | Part 4 ~30 | Part 5 ~15 | Part 6 ~15 | **Total about 2 hours 30 minutes**, and 2.8 if you have time

**Tools required:** Google Colab with MongoDB (`%%mongodb` magic via `cellspell`, and PyMongo, as in the code-along)

---

## Setup

Run these two cells first. Installing MongoDB takes a minute or two.

**Cell 1 — Install MongoDB and connect `%%mongodb`:**
'''),
    code(r'''
# Topic 6 — Document Modelling: Lab
!wget -q http://archive.ubuntu.com/ubuntu/pool/main/o/openssl/libssl1.1_1.1.1f-1ubuntu2_amd64.deb
!dpkg -i libssl1.1_1.1.1f-1ubuntu2_amd64.deb > /dev/null 2>&1
!wget -qO - https://www.mongodb.org/static/pgp/server-4.4.asc | apt-key add - > /dev/null 2>&1
!echo "deb [ arch=amd64,arm64 ] http://repo.mongodb.org/apt/ubuntu bionic/mongodb-org/4.4 multiverse" | tee /etc/apt/sources.list.d/mongodb-org-4.4.list > /dev/null
!apt-get update -qq > /dev/null
!apt-get install -y -qq mongodb-org > /dev/null
!mkdir -p /data/db
!mongod --fork --logpath /var/log/mongodb.log --dbpath /data/db
!mongo --quiet --eval 'print("MongoDB ready!")'

!pip install "cellspell[mongodb] @ git+https://github.com/sreent/jupyter-query-magics.git" -q
%load_ext cellspell.mongodb
%mongodb mongodb://localhost:27017/ridelink
''', label="setup-1", test=r'''
print("MongoDB ready! (local test server)")
%load_ext cellspell.mongodb
%mongodb mongodb://localhost:27017/ridelink
'''),
    md("**Cell 2 — Helpers** (run it once; you don't need to read it):"),
    code(r'''
#@title Cell 2 — Helpers (run once; no need to read)
import copy
import json
from pymongo import MongoClient
from pymongo.errors import WriteError

# Python's own connection to the MongoDB database that %%mongodb uses
client = MongoClient("mongodb://localhost:27017")
db = client["ridelink"]

# The contract from the code-along (5.3), which 5.5 put on the users collection as a validator.
# checkpoint() resets PROFILE_CONTRACT to the contract at the start of each part of this lab.
''' + CONTRACT_SRC.replace("PROFILE_CONTRACT = ", "CODE_ALONG_CONTRACT = ", 1) + r'''PROFILE_CONTRACT = copy.deepcopy(CODE_ALONG_CONTRACT)

# The menu's part of the contract (4.3), and the fields that Design B moves out of the profile (2.3)
''' + MENU_ITEM_SRC.replace("MENU_ITEM = ", "_MENU_ITEM = ", 1) + "\n" + MOVES_TO_SRC.replace("MOVES_TO = ", "_MOVES_TO = ", 1) + r'''

def _design_b():
    """2.3: Design B, built from the profiles in users."""
    MOVES_TO = _MOVES_TO
''' + _indent(SPLIT_SRC, 4) + r'''

def checkpoint(part):
    """Rebuild the ridelink database as it stands at the start of Part `part` of this lab."""
    client.drop_database("ridelink")
    PROFILE_CONTRACT.clear()
    PROFILE_CONTRACT.update(copy.deepcopy(CODE_ALONG_CONTRACT))
    users = db.users
    # The code-along. Part 2: Rani's accessibility; Sarah's Gym, and 50 points
    db.plans.insert_many(copy.deepcopy(PLANS))
    users.insert_many(copy.deepcopy(USERS))
    users.update_one({"userId": "passenger-1003"}, {"$set": {"accessibility": {"wheelchair": True}}})
    users.update_one({"userId": "passenger-1001"},
                     {"$push": {"savedPlaces": {"label": "Gym", "address": "10 Bayfront Ave"}},
                      "$inc": {"rewardPoints": 50}})
    # Part 3: Sarah's rides, with a copy of the last three in her profile; the plan's new rate
    names = {user["userId"]: user["displayName"] for user in USERS}
    summaries = [{"rideId": ride["rideId"], "fare": ride["fare"], "date": ride["date"],
                  "driver": names[ride["driverId"]]} for ride in RIDES]
    db.rides.insert_many(copy.deepcopy(RIDES))
    users.update_one({"userId": "passenger-1001"},
                     {"$push": {"recentRides": {"$each": summaries, "$slice": -3}}})
    db.plans.update_one({"planId": "plan-premium"}, {"$set": {"commissionRate": 0.18}})
    # Part 4: Daniel signs up; preferredZones becomes serviceAreas in three steps
    users.insert_one(copy.deepcopy(DANIEL))
    users.update_many({"preferences.preferredZones": {"$exists": True}},
                      [{"$set": {"preferences.serviceAreas": "$preferences.preferredZones",
                                 "schemaVersion": 2}}])
    users.update_many({"preferences.serviceAreas": {"$exists": True},
                       "preferences.preferredZones": {"$exists": False}},
                      [{"$set": {"preferences.preferredZones": "$preferences.serviceAreas",
                                 "schemaVersion": 2}}])
    users.update_many({"schemaVersion": 2}, {"$unset": {"preferences.preferredZones": ""}})
    # Part 5: Siti signs up with an old version of the app, and her profile is fixed
    users.insert_one(copy.deepcopy(SITI))
    users.update_one({"userId": "driver-5585"},
                     {"$rename": {"preferences.preferredZones": "preferences.serviceAreas"},
                      "$set": {"schemaVersion": 2}})
    if part > 1:  # this lab's Part 1: Sarah's gym; Ah Huat's mains; no more Hot Tea
        users.update_one({"userId": "passenger-1001", "savedPlaces.label": "Gym"},
                         {"$set": {"savedPlaces.$.lastUsed": "2025-01-23",
                                   "savedPlaces.$.frequency": "weekly"}})
        users.update_one({"userId": "merchant-0891"}, {"$inc": {"menu.$[item].price": 0.5}},
                         array_filters=[{"item.category": "mains"}])
        users.update_one({"userId": "merchant-0891"}, {"$pull": {"menu": {"itemName": "Hot Tea"}}})
    if part > 2:  # Part 2: Design B; GrabPay becomes Sarah's default, in both designs
        _design_b()
        users.update_one({"userId": "passenger-1001"},
                         {"$set": {"paymentMethods.$[card].isDefault": False,
                                   "paymentMethods.$[wallet].isDefault": True}},
                         array_filters=[{"card.type": "card"}, {"wallet.type": "grabpay"}])
        db.paymentMethods_b.update_one({"userId": "passenger-1001", "type": "card"},
                                       {"$set": {"isDefault": False}})
        db.paymentMethods_b.update_one({"userId": "passenger-1001", "type": "grabpay"},
                                       {"$set": {"isDefault": True}})
    if part > 3:  # Part 3: a new role, and Grace; rewardPoints becomes rewards.points in three steps
        PROFILE_CONTRACT["properties"]["role"]["enum"] = ["passenger", "driver", "merchant", "corporate_admin"]
        users.insert_one(copy.deepcopy(GRACE))
        users.update_many({"rewardPoints": {"$exists": True}},
                          [{"$set": {"rewards": {"points": "$rewardPoints"}}}])
        users.update_one({"userId": "passenger-1001"}, {"$inc": {"rewardPoints": 30, "rewards.points": 30}})
        users.update_many({"rewards": {"$exists": True}}, {"$unset": {"rewardPoints": ""}})
    if part > 4:  # Part 4: the menu joins the contract; Aminah's and Ah Huat's menus are fixed
        PROFILE_CONTRACT["properties"]["menu"] = {"type": "array", "items": copy.deepcopy(_MENU_ITEM)}
        users.insert_one(copy.deepcopy(AMINAH))
        users.update_one({"userId": "merchant-0893", "menu.itemName": "Nasi Lemak"},
                         {"$set": {"menu.$.price": 4.8}})
        users.update_one({"userId": "merchant-0893", "menu.itemName": "Teh Tarik"},
                         {"$set": {"menu.$.category": "drinks"}})
        users.update_one({"userId": "merchant-0891"},
                         {"$push": {"menu": {"itemName": "Chicken Soup", "price": "3.00", "category": "sides"}}})
        users.update_one({"userId": "merchant-0891", "menu.itemName": "Chicken Soup"},
                         {"$set": {"menu.$.price": 3.0}})
    # The contract on users, as a validator in error mode (the code-along's 5.5)
    db.command("collMod", "users", validator={"$jsonSchema": PROFILE_CONTRACT}, validationAction="error")
    print(f"Checkpoint: start of Part {part}")
    for name in sorted(db.list_collection_names()):
        print(f"  {name}: {db[name].count_documents({})} documents")
    print("  The contract is on users as a validator, in error mode.")

# RideLink's data, from resources/ridelink/seed-data.js in the course repository, and the
# code-along's: RIDES are Sarah's rides (Part 3), DANIEL signed up in Part 4, SITI in Part 5.
# GRACE signs up in this lab's Part 3, and AMINAH's menu arrives in Part 4.
''' + helpers_data() + "\n\n" + _data("GRACE", GRACE) + "\n" + _data("AMINAH", AMINAH) + r'''

# A cell that still has blanks (three underscores) prints a reminder instead of running
BLANK = "_" * 3

def _blanks_first(lines):
    if any(BLANK in line for line in lines):
        return [f"print('This cell still has blanks ({BLANK}). Fill them in, then run it again.')\n"]
    return lines

_shell = get_ipython()
_shell.input_transformers_cleanup[:] = [t for t in _shell.input_transformers_cleanup
                                        if getattr(t, "__name__", "") != "_blanks_first"]
_shell.input_transformers_cleanup.append(_blanks_first)

print("Helpers ready.")
''', label="setup-2", form=True),
    expect("`Helpers ready.`"),
])


def rebuild_check(part):
    """A test-only cell, run at the end of Part `part` - 1: checkpoint(part) must rebuild the
    database, the validator and PROFILE_CONTRACT exactly as the steps left them."""
    return check(rf'''
def _state():
    names = sorted(db.list_collection_names())
    options = db.command("listCollections", filter={{"name": "users"}})["cursor"]["firstBatch"][0]["options"]
    return repr({{name: list(db[name].find({{}}, {{"_id": 0}})) for name in names}}), repr(options), repr(PROFILE_CONTRACT)
_built = _state()
checkpoint({part})
_rebuilt = _state()
print("checkpoint({part}) rebuilds the end of Part {part - 1}:", _built == _rebuilt,
      [what for what, a, b in zip(["documents", "validator", "PROFILE_CONTRACT"], _built, _rebuilt) if a != b])
''', label=f"check-{part}")
