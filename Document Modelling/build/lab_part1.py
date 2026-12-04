"""The 06 lab, Part 1 — Warm-up: find one element in a list, then correct it."""
from kit import CELLS, md, code, step, expect, answer, blank_code, fill_answer
from lab_setup import rebuild_check

GYM_QUERY = '''{"savedPlaces": {"$elemMatch": {"label": "Gym",
                                 "lastUsed": {"$gte": "2025-01-01"}}}}'''

NAIVE = '''
%%mongodb
db.users.find({"savedPlaces.label": "Gym",
               "savedPlaces.lastUsed": {"$gte": "2025-01-01"}},
              {"_id": 0, "displayName": 1,
               "savedPlaces.label": 1, "savedPlaces.lastUsed": 1})
'''

ELEM = '''
%%mongodb
db.users.find(''' + GYM_QUERY.replace("\n", "\n" + " " * 14) + ''',
              {"_id": 0, "displayName": 1})
'''
assert ELEM.count('"$elemMatch"') == 1
ELEM_BLANKS = ELEM.replace('"$elemMatch"', '"___"')

GYM_VISIT = '''
%%mongodb
db.users.updateOne({"userId": "passenger-1001", "savedPlaces.label": "Gym"},
                   {"$set": {"savedPlaces.$.lastUsed": "2025-01-23",
                             "savedPlaces.$.frequency": "weekly"}})
db.users.find(''' + GYM_QUERY.replace("\n", "\n" + " " * 14) + ''',
              {"_id": 0, "displayName": 1})
'''
assert GYM_VISIT.count("savedPlaces.$.") == 2
GYM_VISIT_BLANKS = GYM_VISIT.replace("savedPlaces.$.", "savedPlaces.___.")

MAINS = '''
result = db.users.update_one(
    {"userId": "merchant-0891"},
    {"$inc": {"menu.$[item].price": 0.5}},
    array_filters=[{"item.category": "mains"}])
print("Matched:", result.matched_count, "Modified:", result.modified_count)
for item in db.users.find_one({"userId": "merchant-0891"})["menu"]:
    print(f'{item["itemName"]:22} {item["category"]:8} {item["price"]:.2f}')
'''

PULL = '''
%%mongodb
db.users.updateOne({"userId": "merchant-0891"},
                   {"$pull": {"menu": {"itemName": "Hot Tea"}}})
db.users.findOne({"userId": "merchant-0891"}, {"_id": 0, "menu.itemName": 1})
'''
assert PULL.count('"$pull"') == 1 and PULL.count('"Hot Tea"') == 1
PULL_BLANKS = PULL.replace('"$pull"', '"___"').replace('"Hot Tea"', '"___"')

CELLS.extend([
    md(r'''
---

## Part 1 — Warm-up: find one element in a list, then correct it (~15 min)

In the JSON and MongoDB code-along you found an order by two fields of the same line with `$elemMatch`, and corrected an order's lines in place. RideLink's profiles are full of lists too: saved places, payment methods, a merchant's menu. This warm-up does both on RideLink's lists: it finds one element of a list, then corrects it in place.

### Find one element: 1.1–1.3
'''),
    step("1.1", "Rebuild the database (Part 1 checkpoint)",
         body="`checkpoint(1)` rebuilds RideLink's data as the code-along left it: the 4 plans, Sarah's 5 rides, and "
              "9 users, the 7 from the seed, Daniel and Siti. Every driver's zones are under `serviceAreas`, and the "
              "contract is on `users` as a validator, in error mode. Run it now, and again whenever you want to start "
              "Part 1 over."),
    code("checkpoint(1)", label="1.1"),
    expect("`Checkpoint: start of Part 1`, then `plans: 4 documents`, `rides: 5 documents` and `users: 9 documents`, "
           "and the line about the validator."),

    step("1.2", "Who has used a saved gym since 1 January 2025?",
         body="The promotions team wants the passengers who have used a saved gym since 1 January 2025, to offer them "
              "a discount on rides there. It writes both conditions on `savedPlaces` in dot notation. Sarah saved her "
              "Gym in the code-along (2.5), with only a label and an address: she has never used it. Dates here are "
              "text in year-month-day order, so comparing them as text compares the dates.",
         ask="Will the query find Sarah?"),
    code(NAIVE, label="1.2"),
    answer("**Yes: Sarah and Wei Ming.** A condition on a field inside a list asks whether *any* element matches it, "
           "and each condition can be met by a different element. Sarah's Gym met the label, and her Home, used on "
           "20 January 2025, met the date. Only Wei Ming has a Gym used since 1 January. The promotions team would "
           "send Sarah an offer for a gym she has never been to."),

    step("1.3", "One element that meets both conditions",
         body="`$elemMatch` asks for one element that meets all the conditions inside it, as with an order's lines in the JSON and MongoDB code-along.",
         task="the operator that makes both conditions apply to the same saved place."),
    blank_code(ELEM_BLANKS, label="1.3", answers=["$elemMatch"], done=ELEM),
    fill_answer("1.3", ELEM_BLANKS, "mongo",
                "Inside `$elemMatch`, both conditions must hold for the same element of `savedPlaces`."),
    expect('''`{"displayName": "Wei Ming Lim"}` only: Wei Ming's Gym is the one saved place with the label and '''
           "the date."),

    md("### Correct one element: 1.4–1.6"),
    step("1.4", "Sarah goes to her gym",
         body="On 23 January 2025 Sarah goes to her gym, and the app records it on her Gym place: `lastUsed`, and "
              "`frequency`, which she sets to weekly. The query part finds her profile *and* the element, with "
              "`\"savedPlaces.label\": \"Gym\"`. In the update, `$` stands for the first element that the query "
              "matched. Then the cell runs 1.3's query again.",
         task="the character that stands for the element the query matched, in both paths."),
    blank_code(GYM_VISIT_BLANKS, label="1.4", answers=["$", "$"], done=GYM_VISIT),
    fill_answer("1.4", GYM_VISIT_BLANKS, "mongo",
                "`$` is the position of the element the query matched: Sarah's Gym, the third of her saved places. "
                "Without it, `\"savedPlaces.lastUsed\"` names a field of the list itself, and MongoDB refuses the "
                "update: `Cannot create field 'lastUsed' in element {savedPlaces: [ ... ]}`."),
    expect("`Matched: 1, Modified: 1`, then Sarah and Wei Ming: Sarah's Gym now meets both conditions."),

    step("1.5", "Ah Huat raises the price of every main",
         body="Ah Huat raises the price of every main by 50 cents. `$` would change only the first main that the "
              "query matched. `$[item]` changes every element that its filter matches: here, `item.category` is "
              "`mains`. `%%mongodb` cannot pass the filter, so this cell uses PyMongo's `db`, from the Helpers cell, "
              "as the code-along's 5.5 did. It prints Ah Huat's menu after the update.",
         ask="Which items will change?"),
    code(MAINS, label="1.5"),
    answer("**The three mains:** Roasted Chicken Rice 6.00, Steamed Chicken Rice 5.50 and Char Siew Rice 6.50. The "
           "two drinks keep their prices. One update changed three elements of one document: `Modified` counts "
           "documents, so it says 1."),

    step("1.6", "Ah Huat stops selling Hot Tea",
         body="`$pull` removes from a list every element that matches a condition, written like a query on the "
              "elements. The cell then shows the names on Ah Huat's menu.",
         task="the update operator that removes elements from a list, and the name of the item to remove."),
    blank_code(PULL_BLANKS, label="1.6", answers=["$pull", "Hot Tea"], done=PULL),
    fill_answer("1.6", PULL_BLANKS, "mongo",
                "`$pull` takes a condition on the elements, `{\"itemName\": \"Hot Tea\"}`, and removes every element "
                "that meets it: here, one."),
    expect("`Matched: 1, Modified: 1`, then four items: Roasted Chicken Rice, Steamed Chicken Rice, Char Siew Rice "
           "and Iced Barley."),
    md(r'''
### What Part 1 showed

| To | Write |
|---|---|
| Find documents with one element that meets several conditions | `{"list": {"$elemMatch": {...}}}` |
| Change the element that the query found | `"list.$.field"`, with a condition on the element in the query |
| Change every element that meets a condition | `"list.$[name].field"`, with `array_filters` |
| Remove the elements that meet a condition | `{"$pull": {"list": {...}}}` |

All four reach inside one document. Part 2 builds Design B, where each menu item is a document of its own, and none of them is needed.
'''),
    rebuild_check(2),
])
