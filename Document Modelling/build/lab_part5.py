"""The 06 lab, Part 5 — Make the rides team's query fast: an index, and explain()."""
from kit import CELLS, md, code, step, expect, answer, blank_code, fill_answer

DRIVERS = '''
ZONES = ["central", "east", "west", "north", "northeast"]
VEHICLE_TYPES = ["standard", "premium", "xl"]
drivers = [{"userId": f"driver-{7000 + i}", "displayName": f"Driver {7000 + i}",
            "role": "driver", "driverType": "grabcar",
            "vehicle": {"vehicleType": VEHICLE_TYPES[i % 3]},
            "preferences": {"maxDistance": 10 + i % 16,
                            "serviceAreas": [ZONES[i % 5], ZONES[(i + 2) % 5]],
                            "autoAccept": i % 2 == 0},
            "schemaVersion": 2}
           for i in range(1000)]
db.users.delete_many({"userId": {"$in": [driver["userId"] for driver in drivers]}})   # from an earlier run
result = db.users.insert_many(drivers)
print("Inserted:", len(result.inserted_ids), "drivers")
print("users:", db.users.count_documents({}), "documents")
'''

MATCH = '''db.users.find({"vehicle.vehicleType": "standard",
               "preferences.serviceAreas": "central"})'''

BEFORE = "%%mongodb\n" + MATCH + ".count()\n" + MATCH + '.explain("executionStats")'

INDEX = ('%%mongodb\ndb.users.createIndex({"vehicle.vehicleType": 1, "preferences.serviceAreas": 1})\n'
         + MATCH + '.explain("executionStats")')
INDEX_DOC = '{"vehicle.vehicleType": 1, "preferences.serviceAreas": 1}'
assert INDEX.count(INDEX_DOC) == 1
INDEX_BLANKS = INDEX.replace(INDEX_DOC, "___")

ROLE = '''
%%mongodb
db.users.createIndex({"role": 1})
db.users.find({"role": "driver"}).explain("executionStats")
'''

CELLS.extend([
    md(r'''
---

## Part 5 — Make the rides team's query fast (~15 min)

In Topic 5, MySQL's `EXPLAIN` showed how it would run a query, and an index changed the plan. MongoDB's form is `explain("executionStats")`, added to the end of a query. It prints a long report; two lines of it matter here:

- **`"stage"`:** `COLLSCAN` means MongoDB read every document in the collection; `IXSCAN` means it used an index.
- **`"totalDocsExamined"`:** the number of documents it read, beside `"nReturned"`, the number it returned.

The rides team's query from the code-along, the drivers with a standard car in the central zone, runs for every ride request.
'''),
    step("5.1", "Rebuild the database (Part 5 checkpoint)",
         body="`checkpoint(5)` rebuilds the data as it stands at the end of Part 4: Aminah is in, and the menu is "
              "part of the contract. Run it if you skipped a cell or your Colab restarted; if Colab restarted, run "
              "the Setup cells first."),
    code("checkpoint(5)", label="5.1"),
    expect("`Checkpoint: start of Part 5`, then each collection, with 11 documents in `users`."),

    step("5.2", "1,000 more drivers",
         body="RideLink has more than four drivers. The cell makes 1,000 more GrabCar drivers, the same ones every "
              "time: each one's vehicle type and two zones are picked in turn from fixed lists. They keep the "
              "contract, so the validator accepts them. The cell first deletes any it made before, so running it "
              "twice still leaves 1,000."),
    code(DRIVERS, label="5.2"),
    expect("`Inserted: 1000 drivers`, then `users: 1011 documents`."),

    step("5.3", "How does MongoDB run the rides team's query?",
         body="The cell counts the drivers the query finds, then asks MongoDB how it ran the query. In the report, "
              "`\"stage\"` is under `\"winningPlan\"`, near the top, and `\"totalDocsExamined\"` and "
              "`\"nReturned\"` are under `\"executionStats\"`, further down.",
         ask="There is no index on these two fields yet. How many documents will MongoDB read to find the matching "
             "drivers?"),
    code(BEFORE, label="5.3"),
    answer("**All 1,011.** The query finds 137 drivers: `\"stage\": \"COLLSCAN\"`, `\"nReturned\": 137` and "
           "`\"totalDocsExamined\": 1011`. Without an index, MongoDB reads every profile in the collection, as MySQL "
           "did without an index in Topic 5."),

    step("5.4", "Add an index, and run it again",
         body="An index on the two fields the query names lets MongoDB go straight to the matching drivers. The "
              "index on `preferences.serviceAreas` has an entry for each zone in each driver's list, so a driver is "
              "found from each zone in the list.",
         task="the index's document: the fields the rides team's query filters on, in the same order, each with "
              "`1`, as `sort` writes them."),
    blank_code(INDEX_BLANKS, label="5.4", answers=[INDEX_DOC], done=INDEX),
    fill_answer("5.4", INDEX_BLANKS, "mongo",
                "The index names the fields the query filters on, in dot notation, as the query does; `1` keeps each "
                "in ascending order. An index on only one of the two would still leave MongoDB reading every driver "
                "it finds to check the other."),
    expect("`Created index: vehicle.vehicleType_1_preferences.serviceAreas_1`, then a plan with `\"stage\": "
           "\"IXSCAN\"`, under a `FETCH` stage that reads each document the index found, and `\"totalDocsExamined\": "
           "137`, the 137 drivers it returns."),

    step("5.5", "An index on `role`",
         body="Now an index on `role`, and a query for every driver.",
         ask="Nearly every profile is a driver now. How many documents will the query read, with the index?"),
    code(ROLE, label="5.5"),
    answer("**1,004: every driver.** The plan uses the index, `IXSCAN`, but the index narrows the search only from "
           "1,011 documents to 1,004. An index pays when the value it looks up is rare. On a value that most "
           "documents share, it saves little, and every write still has to update it."),
    md(r'''
### What Part 5 showed

| Query | Index | `stage` | `totalDocsExamined` | `nReturned` |
|---|---|---|---|---|
| The rides team's (5.3) | None | `COLLSCAN` | 1011 | 137 |
| The rides team's (5.4) | `vehicle.vehicleType`, `preferences.serviceAreas` | `IXSCAN` | 137 | 137 |
| Every driver (5.5) | `role` | `IXSCAN` | 1004 | 1004 |

In Design A the rides team's query reads one collection, so one index serves it. In Design B, vehicles and zones are in two collections, `vehicles_b` and `preferences_b`, so the same question needs a `$lookup` from one to the other before it can filter on both.
'''),
])
