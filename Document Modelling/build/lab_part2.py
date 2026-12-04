"""The 06 lab, Part 2 — What goes where: Design B, beside today's design."""
from kit import CELLS, md, code, step, expect, answer, blank_code, fill_answer
from lab_setup import MOVES_TO_SRC, SPLIT_SRC, rebuild_check

BUILD_B = ("# Design B: each of these fields moves out of the profile, to a collection of its own\n"
           + MOVES_TO_SRC + "\n\n" + SPLIT_SRC + '''

for name in ["users_b", *sorted(set(MOVES_TO.values()))]:
    print(f"{name}: {db[name].count_documents({})} documents, "
          f"{db[name].count_documents({'userId': 'passenger-1001'})} of them Sarah's")''')

_SECOND = '''{"from": "paymentMethods_b", "localField": "userId",
               "foreignField": "userId", "as": "paymentMethods"}'''
HOME = '''
%%mongodb
db.users.findOne({"userId": "passenger-1001"},
                 {"_id": 0, "displayName": 1, "savedPlaces.label": 1, "paymentMethods.type": 1})
db.users_b.aggregate([
  {"$match": {"userId": "passenger-1001"}},
  {"$lookup": {"from": "savedPlaces_b", "localField": "userId",
               "foreignField": "userId", "as": "savedPlaces"}},
  {"$lookup": ''' + _SECOND + '''},
  {"$project": {"_id": 0, "displayName": 1, "savedPlaces.label": 1, "paymentMethods.type": 1}}
])
'''
assert HOME.count(_SECOND) == 1
HOME_BLANKS = HOME.replace(_SECOND, _SECOND.replace('"paymentMethods_b"', '"___"')
                           .replace('"foreignField": "userId"', '"foreignField": "___"'))

DEFAULT = '''
# Design A: one update of one document
db.users.update_one(
    {"userId": "passenger-1001"},
    {"$set": {"paymentMethods.$[card].isDefault": False,
              "paymentMethods.$[wallet].isDefault": True}},
    array_filters=[{"card.type": "card"}, {"wallet.type": "grabpay"}])

# Design B: one update for each payment method's document
db.paymentMethods_b.update_one({"userId": "passenger-1001", "type": "card"},
                               {"$set": {"isDefault": False}})
db.paymentMethods_b.update_one({"userId": "passenger-1001", "type": "grabpay"},
                               {"$set": {"isDefault": True}})

sarah = db.users.find_one({"userId": "passenger-1001"})
print("Design A:", {method["type"]: method["isDefault"] for method in sarah["paymentMethods"]})
print("Design B:", {method["type"]: method["isDefault"]
                    for method in db.paymentMethods_b.find({"userId": "passenger-1001"})})
'''

UNDER_6_A = '''
%%mongodb
db.users.aggregate([
  {"$match": {"role": "merchant"}},
  {"$unwind": "$menu"},
  {"$match": {"menu.price": {"$lt": 6}}},
  {"$project": {"_id": 0, "merchant": "$businessName",
                "itemName": "$menu.itemName", "price": "$menu.price"}},
  {"$sort": {"price": 1, "itemName": 1}}
])
'''

UNDER_6_B = '''
%%mongodb
db.menuItems_b.find({"price": {"$lt": 6}},
                    {"_id": 0, "itemName": 1, "price": 1}).sort({"price": 1, "itemName": 1})
'''
UNDER_6_B_BLANKS = (UNDER_6_B.replace('{"price": {"$lt": 6}}', "___")
                    .replace('.sort({"price": 1, "itemName": 1})', ".sort(___)"))

QUESTIONS = '''
| Part of the profile | Grows without limit? | Shared? | A life of its own? | So it goes... |
|---|---|---|---|---|
| Ah Huat's menu | | | | |
| Ah Huat's promotions | | | | |
| The ratings Sarah gives her drivers | | | | |
| Ahmad's weekly earnings | | | | |
'''

QUESTIONS_ANSWER = '''
| Part of the profile | Grows without limit? | Shared? | A life of its own? | So it goes... |
|---|---|---|---|---|
| Ah Huat's menu | No: RideLink's merchant portal caps it at 100 items | No: Ah Huat's own | No: an order keeps a copy of each item's name and price, a snapshot like Ahmad's plan terms | In Ah Huat's profile. Part 1 corrected it in place |
| Ah Huat's promotions | No, while expired ones are removed, with `$pull` as in 1.6: at most 10 run at a time | No: Ah Huat's own codes | No | In Ah Huat's profile. A promotion that many merchants share would get a collection, like the plan |
| The ratings Sarah gives her drivers | Yes: one for each ride | No | Yes: each belongs to a ride, and the drivers' team reads them without her profile | With each ride, in `rides`. A driver's profile can keep a copy of the average rating, as Sarah's keeps her last three rides |
| Ahmad's weekly earnings | This week's total, no; past weeks, yes | No | Yes: the money comes from settlement, which stays in a relational database (the code-along's close) | His profile keeps a copy of this week's total, for his home screen; the original is in settlement |
'''

CELLS.extend([
    md(r'''
---

## Part 2 — What goes where: Design B, beside today's design (~30 min)

The code-along asked three questions of each part of the profile, and moved a part out only when one of them said so: Sarah's rides, and the plan. **Design B** is the other extreme: every part of the profile in a collection of its own, as Part 1 of the code-along split it into tables. This part asks the three questions of four more parts, builds Design B from the same data, and runs the same tasks on both designs.
'''),
    step("2.1", "Rebuild the database (Part 2 checkpoint)",
         body="`checkpoint(2)` rebuilds the data as it stands at the end of Part 1. Run it if you skipped a cell or "
              "your Colab restarted; if Colab restarted, run the Setup cells first."),
    code("checkpoint(2)", label="2.1"),
    expect("`Checkpoint: start of Part 2`, then `plans: 4 documents`, `rides: 5 documents` and `users: 9 documents`."),

    step("2.2", "The three questions, for four more parts",
         body="For each part below, answer the code-along's three questions: does it grow without limit, is it "
              "shared, does it have a life of its own? Then decide where it goes. Write your answers down, or in a "
              "text cell, then open the Answer. RideLink's limits are in [`resources/ridelink/schema.md`](https://github.com/sreent/data-management-intro/blob/main/resources/ridelink/schema.md).\n"
              + QUESTIONS),
    answer(QUESTIONS_ANSWER),

    md("### Design B, beside Design A: 2.3–2.5"),
    step("2.3", "Build Design B",
         body="Design B keeps each user's identity in `users_b` and moves the other parts out, to the collections "
              "that RideLink's seed file uses for Design B: saved places, payment methods, menu items, preferences, "
              "vehicles and earnings. Each document carries its user's id: `userId`, or `merchantId` for a menu item, "
              "as in the seed file. A list becomes one document per element. The cell builds Design B from the profiles as they are now, so both designs hold the same "
              "data. Read it before you run it.",
         ask="Sarah's profile is one document in Design A. How many documents will it be in Design B, and in how "
             "many collections?"),
    code(BUILD_B, label="2.3"),
    answer("**7 documents in 4 collections:** 1 in `users_b`, 3 saved places, 2 payment methods, and her ride "
           "preferences. The fields that do not move, such as `rewardPoints` and `recentRides`, stay with her "
           "identity in `users_b`."),

    step("2.4", "Sarah's home screen, from each design",
         body="The home screen shows Sarah's name, her saved places and her payment methods. In Design A that is one "
              "`findOne`. In Design B, a pipeline starts from her `users_b` document and brings in each part with a "
              "`$lookup`, as the code-along's 3.6 brought in the plan.",
         task="the collection that holds payment methods in Design B, and the field in it that links each payment "
              "method to its user."),
    blank_code(HOME_BLANKS, label="2.4", answers=["paymentMethods_b", "userId"], done=HOME),
    fill_answer("2.4", HOME_BLANKS, "mongo",
                "Saved places and payment methods carry their user's `userId`, so each `$lookup` matches it with the "
                "`userId` of Sarah's `users_b` document."),
    expect("The same name, places and payment methods twice. Design A returns one document; Design B's pipeline "
           "builds the same answer from 6 documents in 3 collections: her identity, 3 places and 2 payment methods."),

    step("2.5", "GrabPay becomes Sarah's default",
         body="Sarah makes her GrabPay wallet her default payment method: her card stops being the default, and the "
              "wallet becomes it. In Design A both are elements of one document, so one update changes both, with a "
              "filter for each, as in 1.5. In Design B they are two documents, so it takes two updates.",
         ask="If the app crashed between Design B's two updates, what would Sarah's payment methods say?"),
    code(DEFAULT, label="2.5"),
    answer("**That she has no default payment method:** the first update has taken the default off her card, and "
           "the second has not yet given it to her wallet. Design A's change is one update of one document, which "
           "MongoDB applies completely or not at all, as in the code-along's 2.5. Design B's two updates are "
           "separate: making them all or nothing takes a multi-document transaction, which costs more and runs only "
           "on a replica set or a sharded cluster. Both designs print `{'card': False, 'grabpay': True}`."),

    md("### A question across many users: 2.6–2.7"),
    step("2.6", "Every item under $6, in Design A",
         body="The food team wants every menu item under $6, across all merchants, cheapest first. In Design A the "
              "items are inside the merchants' profiles, so the pipeline unwinds each menu into one document per "
              "item, then filters and sorts them. Items with the same price are sorted by name."),
    code(UNDER_6_A, label="2.6"),
    expect("4 items: Iced Barley, Oolong Tea Latte, Steamed Chicken Rice and Tiger Black Sugar. Roasted Chicken Rice "
           "costs $6.00 since 1.5, so it is not under $6."),

    step("2.7", "The same question, in Design B",
         body="In Design B each menu item is a document of its own, in `menuItems_b`, so the question is one `find`.",
         task="the filter, the items whose `price` is under 6, and the sort: by `price`, then by `itemName`, as in "
              "2.6's `$sort`."),
    blank_code(UNDER_6_B_BLANKS, label="2.7",
               answers=['{"price": {"$lt": 6}}', '{"price": 1, "itemName": 1}'], done=UNDER_6_B),
    fill_answer("2.7", UNDER_6_B_BLANKS, "mongo",
                "Each item is a document of its own, so a plain filter and sort do it, with no `$unwind`. Correcting "
                "one item's price would be as plain: an `updateOne` on its document, with no `$` or `$[item]`."),
    expect("The same 4 items as 2.6, without the merchants' names. A menu item in Design B carries its "
           "`merchantId`, and the merchant's name is in its `users_b` document, so naming the merchants takes a "
           "`$lookup`, as 2.4 took for Sarah's places and payment methods."),
    md(r'''
### What Part 2 showed

| Task | Design A, today's design | Design B |
|---|---|---|
| Sarah's home screen (2.4) | One document | 6 documents from 3 collections, which a pipeline puts back together |
| Two of Sarah's payment methods change together (2.5) | One update, all or nothing | Two updates; all or nothing needs a transaction |
| Every item under $6, across merchants (2.6, 2.7) | A five-stage pipeline that unwinds every menu | One `find`; naming the merchants takes a `$lookup` |

Design A is shaped for the reads and writes that concern one user, which is most of what the app does. Design B is simpler for questions across many users' parts. Part 6 asks you to weigh the two.
'''),
    rebuild_check(3),
])
