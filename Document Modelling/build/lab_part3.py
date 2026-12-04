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

# 3.4: the students write the whole new list; the cell then checks the profiles already saved
ROLES = '["passenger", "driver", "merchant", "corporate_admin"]'
NEW_ROLE = '''
PROFILE_CONTRACT["properties"]["role"]["enum"] = ''' + ROLES + '''
db.command("collMod", "users",
           validator={"$jsonSchema": PROFILE_CONTRACT},
           validationAction="error")
print("Profiles that break the new contract:",
      db.users.count_documents({"$nor": [{"$jsonSchema": PROFILE_CONTRACT}]}))
db.users.insert_one(dict(grace))
print(db.users.find_one({"userId": "admin-2001"}, {"_id": 0}))
'''
NEW_ROLE_BLANKS = NEW_ROLE.replace(ROLES, "___")

EXPAND = '''
%%mongodb
db.users.updateMany({"rewardPoints": {"$exists": true}},
                    [{"$set": {"rewards": {"points": "$rewardPoints"}}}])
db.users.find({"role": "passenger"},
              {"_id": 0, "displayName": 1, "rewardPoints": 1, "rewards": 1})
'''
EXPAND_SET = '{"rewards": {"points": "$rewardPoints"}}'
assert EXPAND.count(EXPAND_SET) == 1
EXPAND_BLANKS = EXPAND.replace(EXPAND_SET, "___")

# 3.6: the students write the update that keeps both fields right; the cell shows both
BOTH_POINTS = '{"$inc": {"rewardPoints": 30, "rewards.points": 30}}'
SWITCH = '''
%%mongodb
db.users.updateOne({"userId": "passenger-1001"},
                   ''' + BOTH_POINTS + ''')
db.users.findOne({"userId": "passenger-1001"}, {"_id": 0, "rewardPoints": 1, "rewards": 1})
db.users.find({"rewards.points": {"$gte": 1000}}, {"_id": 0, "displayName": 1})
'''
SWITCH_BLANKS = SWITCH.replace(BOTH_POINTS, "___")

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

## Part 3 — A change of your own, in steps (~30 min)

The code-along sorted five kinds of change into safe and not safe, then made one, the rename of `preferredZones`, in three steps: expand, switch, then remove the old name, a pattern known as *expand and contract*. Here you sort five new changes, then make two of them: a new value, and a new type.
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
         body="So the contract changes first. The profile team gives `PROFILE_CONTRACT` a new list of roles, puts the "
              "new contract on `users`, as the code-along's 5.5 did, checks that every profile already saved keeps "
              "it, with `$nor` as in the code-along's 5.3, and saves Grace's profile again. The readers that expect "
              "a fixed list of roles, such as a home screen that shows each role its own page, are told before the "
              "first corporate admin arrives.",
         task="the contract's new list of roles."),
    blank_code(NEW_ROLE_BLANKS, label="3.4", answers=[ROLES], done=NEW_ROLE),
    fill_answer("3.4", NEW_ROLE_BLANKS, "py",
                "The list keeps the three roles that the profiles already have, and adds the new one. With "
                "`corporate_admin` alone, the count would be 9: every other profile would break the contract, and "
                "the validator would refuse the next write to any of them."),
    expect("`Profiles that break the new contract: 0`, then Grace's profile, with `'role': 'corporate_admin'`. (3.4 "
           "uses `grace` from 3.3: run 3.3 first. If you run 3.4 twice, Grace is saved twice: run 3.1 to start Part "
           "3 again.)"),

    md("### A new type, in three steps: 3.5–3.7"),
    step("3.5", "Step 1, expand: add the new field beside the old one",
         body="The promotions team reads `rewardPoints` as a number: its offer goes to passengers with 1,000 points "
              "or more. The profile team wants the points in an object, `rewards`, so that points about to expire "
              "can sit beside the balance later. A type changed in place would break the promotions team at once, "
              "so the new type gets a new name, and the change goes in three steps.\n\n"
              "Step 1 gives every profile with `rewardPoints` a `rewards.points` with the same value. The update is a "
              "pipeline, in square brackets, as in the code-along's 4.5: in a pipeline, a text value that starts with "
              "`$` stands for the value of the field it names.",
         task="the `$set` stage's document: the new field `rewards`, an object whose `points` is the profile's own "
              "`rewardPoints`."),
    blank_code(EXPAND_BLANKS, label="3.5", answers=[EXPAND_SET], done=EXPAND),
    fill_answer("3.5", EXPAND_BLANKS, "mongo",
                "`\"$rewardPoints\"` stands for each profile's own value, so each passenger's `rewards.points` starts "
                "equal to it; without the `$`, every passenger would get the text `\"rewardPoints\"`. No "
                "`schemaVersion` is needed this time: a profile that has `rewards` has the new type."),
    expect("`Matched: 3, Modified: 3`, then the three passengers, each with both fields: Sarah 2890, Wei Ming 15200 "
           "and Rani 450."),

    step("3.6", "Step 2, the readers switch",
         body="While the readers switch, some read the old field and some the new, so both have to stay right. "
              "Sarah earns 30 points for a ride. The cell then shows her two fields, and runs the promotions team's "
              "query, switched to the new field.",
         task="the update for Sarah's 30 points, while both fields are in use."),
    blank_code(SWITCH_BLANKS, label="3.6", answers=[BOTH_POINTS], done=SWITCH),
    fill_answer("3.6", SWITCH_BLANKS, "mongo",
                "One `$inc` adds 30 to both fields, `rewards.points` in dot notation, so they stay equal. A write that "
                "changed only `rewards.points` would leave every reader of `rewardPoints` with Sarah's old balance."),
    expect("`Matched: 1, Modified: 1`, then Sarah's two fields, both 2920, then Sarah and Wei Ming, found by the new "
           "field."),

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
