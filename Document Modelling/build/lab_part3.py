"""The 06 lab, Part 3 — A change of your own: a new value, and a new type, in steps."""
from kit import CELLS, md, code, step, expect, answer, blank_code, fill_answer
from lab_setup import GRACE, rebuild_check

_GRACE_LITERAL = '''{"userId": "admin-2001", "displayName": "Grace Lee",
         "role": "corporate_admin", "companyId": "company-001"}'''
assert eval(_GRACE_LITERAL) == GRACE

SIGN_UP = '''
grace = ''' + _GRACE_LITERAL + '''
try:
    db.users.insert_one(dict(grace))
    print("Saved")
except WriteError as error:
    print("Rejected:", error.details["errmsg"])
'''

NEW_ROLE = '''
PROFILE_CONTRACT["properties"]["role"]["enum"] = ["passenger", "driver", "merchant", "corporate_admin"]
db.command("collMod", "users",
           validator={"$jsonSchema": PROFILE_CONTRACT},
           validationAction="error")
db.users.insert_one(dict(grace))
print(db.users.find_one({"userId": "admin-2001"}, {"_id": 0}))
'''
NEW_ROLE_BLANKS = NEW_ROLE.replace('"merchant", "corporate_admin"]', '"merchant", "___"]')

EXPAND = '''
%%mongodb
db.users.updateMany({"rewardPoints": {"$exists": true}},
                    [{"$set": {"rewards": {"points": "$rewardPoints"}}}])
db.users.find({"role": "passenger"},
              {"_id": 0, "displayName": 1, "rewardPoints": 1, "rewards": 1})
'''
EXPAND_BLANKS = EXPAND.replace('"$rewardPoints"', '"$___"')

SWITCH = '''
%%mongodb
db.users.updateOne({"userId": "passenger-1001"},
                   {"$inc": {"rewardPoints": 30, "rewards.points": 30}})
db.users.find({"rewards.points": {"$gte": 1000}}, {"_id": 0, "displayName": 1})
'''
SWITCH_BLANKS = SWITCH.replace('find({"rewards.points"', 'find({"___"')

CONTRACT = '''
%%mongodb
db.users.updateMany({"rewards": {"$exists": true}},
                    {"$unset": {"rewardPoints": ""}})
db.users.find({"rewardPoints": {"$gte": 1000}}, {"_id": 0, "displayName": 1})
db.users.find({"rewards.points": {"$gte": 1000}}, {"_id": 0, "displayName": 1})
'''

CHANGES = '''
| The change | Which kind? | Which reader could it break? |
|---|---|---|
| Merchants get a `halal` field, true or false | | |
| A new role, `corporate_admin`, for companies that book rides for their staff | | |
| `rewardPoints` becomes an object, `{"points": 2890}`, so that points about to expire can sit beside the balance later | | |
| `ridePreferences.temperature` is renamed `ridePreferences.aircon` | | |
| `loungeAccess` is removed: the plan decides it now | | |
'''

CHANGES_ANSWER = '''
| The change | Which kind? | Which reader could it break? |
|---|---|---|
| Merchants get a `halal` field | Add a field | Only a reader that reads every field, like the code-along's `SELECT *` job in Part 1. Safe for a reader that ignores fields it does not know |
| A new role, `corporate_admin` | Add a value | A reader that expects a fixed list of roles, such as the validator: 3.3 shows it |
| `rewardPoints` becomes an object | Change a type | The home screen and the promotions team, which read it as a number: 3.5 to 3.7 make it in steps |
| `temperature` becomes `aircon` | Rename a field | Every reader of the old name: expand, switch, then remove the old name, as with the code-along's rename |
| `loungeAccess` is removed | Remove a field | Every reader that still reads it: the readers switch to the plan first, then the field goes |
'''

CELLS.extend([
    md(r'''
---

## Part 3 — A change of your own, in steps (~25 min)

The code-along sorted five kinds of change into safe and not safe, then made one, the rename of `preferredZones`, in three steps. Here you sort five new changes, then make two of them: a new value, and a new type.
'''),
    step("3.1", "Rebuild the database (Part 3 checkpoint)",
         body="`checkpoint(3)` rebuilds the data as it stands at the end of Part 2, Design B included. Run it if you "
              "skipped a cell or your Colab restarted; if Colab restarted, run the Setup cells first."),
    code("checkpoint(3)", label="3.1"),
    expect("`Checkpoint: start of Part 3`, then each collection: the 7 of Design B, which end in `_b`, and `plans`, "
           "`rides` and `users`, with 9 documents in `users`."),

    step("3.2", "Sort five changes",
         body="The RideLink teams have asked for these five changes. For each, decide which kind of change it is: "
              "add a field, add a value, rename a field, change a type, or remove a field, as in the code-along's "
              "table. Then name a reader it could break. Write your answers down, then open the Answer.\n" + CHANGES),
    answer(CHANGES_ANSWER),

    md("### A new value: 3.3–3.4"),
    step("3.3", "Grace signs up as a corporate admin",
         body="RideLink for Business signs up its first company admin, Grace Lee, who books rides for a client "
              "company's staff. Grace's profile has a new role, `corporate_admin`. The cell saves it with PyMongo, as the "
              "code-along's 5.5 did, so that it can catch a refused write and print MongoDB's message.",
         ask="The `users` collection has the code-along's validator on it, in error mode. What will happen?"),
    code(SIGN_UP, label="3.3"),
    answer("**`Rejected: Document failed validation`.** The contract's list of roles, from 5.3 of the code-along, "
           "has three values, and `corporate_admin` is not one of them. A new value is safe only for readers that "
           "do not expect a fixed list, and the validator expects one."),

    step("3.4", "Change the contract first, then sign Grace up",
         body="So the contract changes first. The profile team adds the role to `PROFILE_CONTRACT`'s list, puts the "
              "new contract on `users`, as the code-along's 5.5 did, and saves Grace's profile again. The readers "
              "that expect a fixed list of roles, such as a home screen that shows each role its own page, are told "
              "before the first corporate admin arrives.",
         task="the new role, in the contract's list."),
    blank_code(NEW_ROLE_BLANKS, label="3.4", answers=["corporate_admin"], done=NEW_ROLE),
    fill_answer("3.4", NEW_ROLE_BLANKS, "py",
                "With `corporate_admin` in the list, Grace's profile keeps the contract, and the validator accepts it."),
    expect("Grace's profile, with `'role': 'corporate_admin'`. (3.4 uses `grace` from 3.3: run 3.3 first. If you "
           "run 3.4 twice, Grace is saved twice: run 3.1 to start Part 3 again.)"),

    md("### A new type, in three steps: 3.5–3.7"),
    step("3.5", "Step 1, expand: add the new field beside the old one",
         body="The promotions team reads `rewardPoints` as a number: its offer goes to passengers with 1,000 points "
              "or more. The profile team wants the points in an object, `rewards`, so that points about to expire "
              "can sit beside the balance later. Changing the type in place would break the promotions team at once, "
              "so the new type gets a new name, and the change goes in the code-along's three steps. Step 1: every "
              "profile with `rewardPoints` also gets `rewards.points`, with the same value. As in the code-along's "
              "4.5, the update is a pipeline, in square brackets, so that `\"$rewardPoints\"` means the value of "
              "that field. No `schemaVersion` is needed this time: a profile that has `rewards` has the new type.",
         task="the field whose value `rewards.points` copies."),
    blank_code(EXPAND_BLANKS, label="3.5", answers=["rewardPoints"], done=EXPAND),
    fill_answer("3.5", EXPAND_BLANKS, "mongo",
                "`\"$rewardPoints\"` is the value of each profile's own `rewardPoints`, so each passenger's "
                "`rewards.points` starts equal to it."),
    expect("`Matched: 3, Modified: 3`, then the three passengers, each with both fields: Sarah 2890, Wei Ming 15200 "
           "and Rani 450."),

    step("3.6", "Step 2, the readers switch",
         body="While the readers switch, every write keeps both fields: when Sarah earns 30 points for a ride, the "
              "app adds 30 to each. The promotions team switches its query to the new field.",
         task="the new field, in dot notation, in the promotions team's query."),
    blank_code(SWITCH_BLANKS, label="3.6", answers=["rewards.points"], done=SWITCH),
    fill_answer("3.6", SWITCH_BLANKS, "mongo",
                "`rewards.points` is `points` inside `rewards`, in dot notation, as in the code-along's 4.2."),
    expect("`Matched: 1, Modified: 1`, then Sarah and Wei Ming."),

    step("3.7", "Step 3: remove the old field",
         body="Every reader has switched, so the old field goes. Then the cell runs the promotions team's old query, "
              "as a team that never switched would, and its new one.",
         ask="What will the old query, on `rewardPoints`, find now?"),
    code(CONTRACT, label="3.7"),
    answer("**Nobody: `(no results)`, and no error.** A condition on a field that no document has matches no "
           "document, as Daniel's profile showed in the code-along's 4.3 and 4.4. A reader that never switched would lose "
           "every passenger without a sound. That is why the last step comes only after every reader has "
           "switched, and why Part 4's readers' tests matter. The new query still finds Sarah and Wei Ming."),
    md(r'''
### What Part 3 showed

- **A new value is a change to the contract.** The validator's list of roles refused Grace until the list grew. Readers that expect a fixed list are told first.
- **A new type is a new name.** Changing a type in place breaks every reader at once. With a new name, the change goes in the same steps as a rename: expand, switch, remove the old name.
- **The last step is silent if a reader was missed.** The old query found nobody, with no error.
'''),
    rebuild_check(4),
])
