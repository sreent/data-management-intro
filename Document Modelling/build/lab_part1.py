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

# 1.3: the students write the whole filter
GYM_FILTER = GYM_QUERY.replace("\n", "\n" + " " * 14)
ELEM = '''
%%mongodb
db.users.find(''' + GYM_FILTER + ''',
              {"_id": 0, "displayName": 1})
'''
ELEM_BLANKS = ELEM.replace(GYM_FILTER, "___")

# 1.4: the query, which has to match the element, and the update, with $ in each path.
# The cell prints Sarah's places, not 1.3's query, so it does not give 1.3's answer away.
VISIT_QUERY = '{"userId": "passenger-1001", "savedPlaces.label": "Gym"}'
VISIT_UPDATE = '''{"$set": {"savedPlaces.$.lastUsed": "2025-01-23",
                             "savedPlaces.$.frequency": "weekly"}}'''
GYM_VISIT = '''
%%mongodb
db.users.updateOne(''' + VISIT_QUERY + ''',
                   ''' + VISIT_UPDATE + ''')
db.users.findOne({"userId": "passenger-1001"},
                 {"_id": 0, "savedPlaces.label": 1, "savedPlaces.lastUsed": 1,
                  "savedPlaces.frequency": 1})
'''
assert GYM_VISIT.count(VISIT_QUERY) == 1 and GYM_VISIT.count(VISIT_UPDATE) == 1
GYM_VISIT_BLANKS = GYM_VISIT.replace(VISIT_QUERY, "___").replace(VISIT_UPDATE, "___")

# 1.5: the filter that $[item] uses
MAINS_FILTER = '{"item.category": "mains"}'
MAINS = '''
result = db.users.update_one(
    {"userId": "merchant-0891"},
    {"$inc": {"menu.$[item].price": 0.5}},
    array_filters=[''' + MAINS_FILTER + '''])
print("Matched:", result.matched_count, "Modified:", result.modified_count)
for item in db.users.find_one({"userId": "merchant-0891"})["menu"]:
    print(f'{item["itemName"]:22} {item["category"]:8} {item["price"]:.2f}')
'''
MAINS_BLANKS = MAINS.replace(MAINS_FILTER, "___")

# 1.6: the whole update
PULL_UPDATE = '{"$pull": {"menu": {"itemName": "Hot Tea"}}}'
PULL = '''
%%mongodb
db.users.updateOne({"userId": "merchant-0891"},
                   ''' + PULL_UPDATE + ''')
db.users.findOne({"userId": "merchant-0891"}, {"_id": 0, "menu.itemName": 1})
'''
PULL_BLANKS = PULL.replace(PULL_UPDATE, "___")

CELLS.extend([
    md(r'''
---

## Part 1 — Warm-up: find one element in a list, then correct it (~20 min)

RideLink's profiles are full of lists: saved places, payment methods, a merchant's menu. This warm-up reaches inside them: it finds one element of a list, then corrects elements in place, without rewriting the list. Each step gives the rule, and you write the query.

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
         body="1.2 found Sarah because each condition was met by a different saved place. `$elemMatch` asks for one "
              "element of a list that meets all the conditions inside it, together: "
              "`{\"list\": {\"$elemMatch\": {conditions}}}`. Inside it, each condition names a field of the element "
              "itself, without the list's name in front.",
         task="the filter, for the passengers with one saved place whose `label` is `Gym` and whose `lastUsed` is on "
              "or after `2025-01-01`."),
    blank_code(ELEM_BLANKS, label="1.3", answers=[GYM_FILTER], done=ELEM),
    fill_answer("1.3", ELEM_BLANKS, "mongo",
                "`$elemMatch` holds both conditions on the same saved place. Inside it, `label` and `lastUsed` are the "
                "fields of one place: written `\"savedPlaces.label\"` there, they would match no place, and the query "
                "would find nobody."),
    expect('''`{"displayName": "Wei Ming Lim"}` only: Wei Ming's Gym is the one saved place with the label and '''
           "the date."),

    md("### Correct one element: 1.4–1.6"),
    step("1.4", "Sarah goes to her gym",
         body="On 23 January 2025 Sarah goes to her gym, and the app records it on her Gym place: `lastUsed` becomes "
              "`2025-01-23`, and `frequency`, which she sets, becomes `weekly`. In an update, `$` in a path stands "
              "for the element of the list that the query matched: `\"list.$.field\"` is that element's field. So "
              "the query has to match the element, not only the profile. The cell then prints Sarah's saved places.",
         task="the query, which finds Sarah's profile and her Gym; and the update, which sets the Gym's two fields."),
    blank_code(GYM_VISIT_BLANKS, label="1.4", answers=[VISIT_QUERY, VISIT_UPDATE], done=GYM_VISIT),
    fill_answer("1.4", GYM_VISIT_BLANKS, "mongo",
                "The condition `\"savedPlaces.label\": \"Gym\"` matches Sarah's Gym, the third of her saved places, "
                "and `$` stands for it. Without that condition, `$` has no element to stand for, and MongoDB refuses "
                "the update: *The positional operator did not find the match needed from the query.* Without the "
                "`$`, `\"savedPlaces.lastUsed\"` names a field of the list itself: *Cannot create field 'lastUsed' in "
                "element {savedPlaces: [ ... ]}*."),
    expect("`Matched: 1, Modified: 1`, then Sarah's three saved places: the Gym, last, now has `lastUsed` "
           "`2025-01-23` and `frequency` `weekly`, and Home and Office are as they were. Run 1.3 again: it finds "
           "Sarah now too."),

    step("1.5", "Ah Huat raises the price of every main",
         body="Ah Huat raises the price of every main by 50 cents. `$` would change only the first main that the "
              "query matched. `$[item]` in a path stands for every element that matches a filter named `item`, "
              "which `array_filters` gives; in that filter, `item.` comes before each of the element's fields. "
              "`%%mongodb` cannot pass `array_filters`, so this cell uses PyMongo's `db`, from the Helpers cell, as "
              "the code-along's 5.5 did. It prints Ah Huat's menu after the update.",
         task="the filter that `$[item]` uses: the items whose `category` is `mains`."),
    blank_code(MAINS_BLANKS, label="1.5", answers=[MAINS_FILTER], done=MAINS),
    fill_answer("1.5", MAINS_BLANKS, "py",
                "`item` is the name in `$[item]`, so the filter's field is `item.category`. One update changed three "
                "elements of one document: `Modified` counts documents, so it says 1."),
    expect("`Matched: 1 Modified: 1`, then Ah Huat's menu: the three mains cost 50 cents more, Roasted Chicken Rice "
           "6.00, Steamed Chicken Rice 5.50 and Char Siew Rice 6.50, and Iced Barley and Hot Tea keep their prices."),

    step("1.6", "Ah Huat stops selling Hot Tea",
         body="`$pull` removes from a list every element that meets a condition: "
              "`{\"$pull\": {\"list\": condition}}`, with the condition written like a query on one element. The "
              "cell then shows the names on Ah Huat's menu.",
         task="the update that removes Hot Tea from Ah Huat's menu."),
    blank_code(PULL_BLANKS, label="1.6", answers=[PULL_UPDATE], done=PULL),
    fill_answer("1.6", PULL_BLANKS, "mongo",
                "`$pull` takes the list, `menu`, and a condition on its elements, `{\"itemName\": \"Hot Tea\"}`: every "
                "element that meets it goes, here one."),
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
