"""The 06 lab, Part 2 — What goes where: Design B, beside today's design."""
from kit import CELLS, md, code, step, expect, answer, blank_code, fill_answer
from lab_setup import MOVES_TO_SRC, SPLIT_SRC, rebuild_check

BUILD_B = ("# Design B: each of these fields moves out of the profile, to a collection of its own\n"
           + MOVES_TO_SRC + "\n\n" + SPLIT_SRC + '''

for name in ["users_b", *sorted(set(MOVES_TO.values()))]:
    print(f"{name}: {db[name].count_documents({})} documents, "
          f"{db[name].count_documents({'userId': 'passenger-1001'})} of them Sarah's")''')

# 2.4: the students write both $lookup stages
PLACES_LOOKUP = '''{"from": "savedPlaces_b", "localField": "userId",
               "foreignField": "userId", "as": "savedPlaces"}'''
PAYMENTS_LOOKUP = '''{"from": "paymentMethods_b", "localField": "userId",
               "foreignField": "userId", "as": "paymentMethods"}'''
HOME = '''
%%mongodb
db.users.findOne({"userId": "passenger-1001"},
                 {"_id": 0, "displayName": 1, "savedPlaces.label": 1, "paymentMethods.type": 1})
db.users_b.aggregate([
  {"$match": {"userId": "passenger-1001"}},
  {"$lookup": ''' + PLACES_LOOKUP + '''},
  {"$lookup": ''' + PAYMENTS_LOOKUP + '''},
  {"$project": {"_id": 0, "displayName": 1, "savedPlaces.label": 1, "paymentMethods.type": 1}}
])
'''
HOME_BLANKS = HOME.replace(PLACES_LOOKUP, "___").replace(PAYMENTS_LOOKUP, "___")

DEFAULT = '''
def defaults(methods):
    return {method["type"]: method["isDefault"] for method in methods}

# Sarah's card is her default before the change, in Design B too (so the cell shows the same each time it runs)
db.paymentMethods_b.update_many({"userId": "passenger-1001"},
                                [{"$set": {"isDefault": {"$eq": ["$type", "card"]}}}])

# Design A: one update of one document
db.users.update_one(
    {"userId": "passenger-1001"},
    {"$set": {"paymentMethods.$[card].isDefault": False,
              "paymentMethods.$[wallet].isDefault": True}},
    array_filters=[{"card.type": "card"}, {"wallet.type": "grabpay"}])

# Design B: one update for each payment method's document
db.paymentMethods_b.update_one({"userId": "passenger-1001", "type": "card"},
                               {"$set": {"isDefault": False}})
print("Design B, between its two updates:", defaults(db.paymentMethods_b.find({"userId": "passenger-1001"})))
db.paymentMethods_b.update_one({"userId": "passenger-1001", "type": "grabpay"},
                               {"$set": {"isDefault": True}})

print("Design A, after:", defaults(db.users.find_one({"userId": "passenger-1001"})["paymentMethods"]))
print("Design B, after:", defaults(db.paymentMethods_b.find({"userId": "passenger-1001"})))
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

UNDER_6_A_BLANKS = UNDER_6_A.replace('{"menu.price": {"$lt": 6}}', "___")
assert UNDER_6_A_BLANKS.count("___") == 1

UNDER_6_B = '''
%%mongodb
db.menuItems_b.find({"price": {"$lt": 6}},
                    {"_id": 0, "itemName": 1, "price": 1}).sort({"price": 1, "itemName": 1})
'''
UNDER_6_B_BLANKS = (UNDER_6_B.replace('{"price": {"$lt": 6}}', "___")
                    .replace('.sort({"price": 1, "itemName": 1})', ".sort(___)"))

# 2.8 (optional): the merchants' names, in Design B, with the same output as 2.6
MERCHANT_LOOKUP = '''{"from": "users_b", "localField": "merchantId",
               "foreignField": "userId", "as": "merchant"}'''
NAMED_B = '''
%%mongodb
db.menuItems_b.aggregate([
  {"$match": {"price": {"$lt": 6}}},
  {"$lookup": ''' + MERCHANT_LOOKUP + '''},
  {"$unwind": "$merchant"},
  {"$project": {"_id": 0, "merchant": "$merchant.businessName",
                "itemName": "$itemName", "price": "$price"}},
  {"$sort": {"price": 1, "itemName": 1}}
])
'''
NAMED_B_BLANKS = NAMED_B.replace('{"$match": {"price": {"$lt": 6}}}', '{"$match": ___}').replace(MERCHANT_LOOKUP, "___")
assert NAMED_B_BLANKS.count("___") == 2   # 2.7's condition is not shown under 2.7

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

## Part 2 — What goes where: Design B, beside today's design (~35 min)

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
              "as in the seed file. A list becomes one document per element. The cell builds Design B from the "
              "profiles as they are now, so both designs hold the same data. You need not follow every line: it moves each field named in "
              "`MOVES_TO` to the collection beside it, and keeps the rest of each profile in `users_b`.",
         ask="Sarah's profile is one document in Design A. How many documents will it be in Design B, and in how "
             "many collections?"),
    code(BUILD_B, label="2.3"),
    answer("**7 documents in 4 collections:** 1 in `users_b`, 3 saved places, 2 payment methods, and her ride "
           "preferences. The fields that do not move, such as `rewardPoints` and `recentRides`, stay with her "
           "identity in `users_b`."),

    step("2.4", "Sarah's home screen, from each design",
         body="The home screen shows Sarah's name, her saved places and her payment methods. In Design A that is one "
              "`findOne`. In Design B, a pipeline starts from her `users_b` document and brings in each part with a "
              "`$lookup`, as the code-along's 3.6 brought in the plan. A `$lookup` reads another collection, `from`, "
              "and adds the documents whose `foreignField` equals this document's `localField`, as a list named by "
              "`as`. 2.3 says which collection holds each part, and which field links each document to its user.",
         task="the two `$lookup` stages: the first brings in her saved places as `savedPlaces`, the second her "
              "payment methods as `paymentMethods`, the names that `$project` uses."),
    blank_code(HOME_BLANKS, label="2.4", answers=[PLACES_LOOKUP, PAYMENTS_LOOKUP], done=HOME),
    fill_answer("2.4", HOME_BLANKS, "mongo",
                "Each part's documents carry their user's `userId`, as 2.3 built them, so each `$lookup` matches it "
                "with the `userId` of Sarah's `users_b` document. The `as` names must be the ones `$project` uses: "
                "with any other name, the answer has no places or payment methods."),
    expect("The same name, places and payment methods twice. Design A returns one document; Design B's pipeline "
           "builds the same answer from 6 documents in 3 collections: her identity, 3 places and 2 payment methods."),

    step("2.5", "GrabPay becomes Sarah's default",
         body="Sarah makes her GrabPay wallet her default payment method: her card stops being the default, and the "
              "wallet becomes it. In Design A both are elements of one document, so one update changes both, with a "
              "filter for each, as in 1.5. In Design B they are two documents, so it takes two updates. The cell "
              "prints Design B's payment methods between its two updates: what another app would read at that "
              "moment, and what a crash there would leave.",
         ask="If the app crashed between Design B's two updates, what would Sarah's payment methods say?"),
    code(DEFAULT, label="2.5"),
    answer("**That she has no default payment method:** `{'card': False, 'grabpay': False}`, as the line between "
           "Design B's two updates shows. The first update has taken the default off her card, and the second has "
           "not yet given it to her wallet. Design A's change is one update of one document, which "
           "MongoDB applies completely or not at all, as in the code-along's 2.5. Design B's two updates are "
           "separate: making them all or nothing takes a multi-document transaction, which costs more and runs only "
           "on a replica set or a sharded cluster. Both designs end with `{'card': False, 'grabpay': True}`."),

    md("### A question across many users: 2.6–2.8"),
    step("2.6", "Every item under $6, in Design A",
         body="The food team wants every menu item under $6, across all merchants, cheapest first. In Design A the "
              "items are inside the merchants' profiles. The pipeline keeps the merchants, then `$unwind` makes one "
              "document for each item on a menu: a copy of the merchant's profile with that one item in `menu`, in "
              "place of the list. Then it keeps the items under $6, and sorts them by price, then by name.",
         task="the condition that keeps the items under $6, written for the documents that `$unwind` passes on."),
    blank_code(UNDER_6_A_BLANKS, label="2.6", answers=['{"menu.price": {"$lt": 6}}'], done=UNDER_6_A),
    fill_answer("2.6", UNDER_6_A_BLANKS, "mongo",
                "After `$unwind`, `menu` holds one item, so `\"menu.price\"` is that item's price. Before `$unwind`, "
                "the same condition would keep each merchant with any item under $6, and the whole menu with it."),
    expect("4 items: Iced Barley, Oolong Tea Latte, Steamed Chicken Rice and Tiger Black Sugar. Roasted Chicken Rice "
           "costs $6.00 since 1.5, so it is not under $6."),

    step("2.7", "The same question, in Design B",
         body="In Design B each menu item is a document of its own, in `menuItems_b`, so the question is one `find`.",
         task="the filter for the items under $6, and the same sort as 2.6's."),
    blank_code(UNDER_6_B_BLANKS, label="2.7",
               answers=['{"price": {"$lt": 6}}', '{"price": 1, "itemName": 1}'], done=UNDER_6_B),
    fill_answer("2.7", UNDER_6_B_BLANKS, "mongo",
                "Each item is a document of its own, so the condition is on its `price`, with no `$unwind`: in 2.6, "
                "after `$unwind`, it was on `menu.price`. Correcting one item's price would be as plain: an "
                "`updateOne` on its document, with no `$` or `$[item]`."),
    expect("The same 4 items as 2.6, without the merchants' names: a menu item in Design B carries only its "
           "`merchantId`. 2.8 brings the names in, if you have time."),

    step("2.8", "Optional: the merchants' names, in Design B",
         body="If you have time. The merchant's name is in its `users_b` document, which a `$lookup` can bring in, as "
              "2.4 did; here the pipeline starts from the items, and brings in each item's merchant. The `$lookup` "
              "gives a list of one merchant, and `$unwind` turns that list into the merchant itself, so that "
              "`$project` can take its `businessName`.",
         task="the condition from 2.7; and the `$lookup`, which finds each item's merchant in `users_b`, and names "
              "it `merchant`."),
    blank_code(NAMED_B_BLANKS, label="2.8", answers=['{"price": {"$lt": 6}}', MERCHANT_LOOKUP], done=NAMED_B),
    fill_answer("2.8", NAMED_B_BLANKS, "mongo",
                "An item's `merchantId` is its merchant's `userId` in `users_b`, so `localField` is `merchantId` and "
                "`foreignField` is `userId`. In 2.4 the pipeline started from the profile and brought in its parts; "
                "here it starts from the parts and brings in the profile."),
    expect("The same 4 items as 2.6, field for field: merchant, item and price. With the names, Design B's answer "
           "is a five-stage pipeline too: it brings each merchant in, where Design A unwinds each menu."),
    md(r'''
### What Part 2 showed

| Task | Design A, today's design | Design B |
|---|---|---|
| Sarah's home screen (2.4) | One document | 6 documents from 3 collections, which a pipeline puts back together |
| Two of Sarah's payment methods change together (2.5) | One update, all or nothing | Two updates; all or nothing needs a transaction |
| Every item under $6, across merchants (2.6 to 2.8) | A five-stage pipeline that unwinds every menu | One `find`, without the merchants' names; with them, a five-stage pipeline with a `$lookup` (2.8) |

Design A is shaped for the reads and writes that concern one user, which is most of what the app does. Design B is simpler for a question about one part across many users, until the answer needs the rest of the profile. Part 6 asks you to weigh the two.
'''),
    rebuild_check(3),
])
