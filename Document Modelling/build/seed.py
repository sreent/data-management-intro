"""RideLink's data for the notebook, read from resources/ridelink/seed-data.js.

The notebook's Helpers cell carries this data as JSON text (see helpers_data()),
so Colab needs nothing from the repository. RIDES are not in the seed: Part 3
inserts them (seed-data.md, Walkthrough 5), and the Helpers cell keeps a copy so
that a checkpoint can replay Part 3. A ride's copy in recentRides has the shape
the Topic 11 capstone uses: {rideId, fare, date, driver}.
"""
import json
import re
from pathlib import Path


SEED_JS = Path(__file__).resolve().parents[2] / "resources" / "ridelink" / "seed-data.js"
FILMS_LAB = Path(__file__).resolve().parents[1] / "MongoDB Hand-On Lab.ipynb"


def _array_after(js, marker):
    """The JSON array that starts right after `marker` in the script."""
    start = js.index(marker) + len(marker)
    depth, in_str, escaped = 0, False, False
    for i in range(start, len(js)):
        ch = js[i]
        if in_str:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_str = False
        elif ch == '"':
            in_str = True
        elif ch in "[{":
            depth += 1
        elif ch in "]}":
            depth -= 1
            if depth == 0:
                return js[start:i + 1]
    raise ValueError(f"no array after {marker}")


DESIGN_B_COLLECTIONS = ["users_b", "savedPlaces_b", "preferences_b", "vehicles_b",
                        "earnings_b", "paymentMethods_b", "menuItems_b"]


def _load():
    js = re.sub(r"^\s*//.*$", "", SEED_JS.read_text(), flags=re.M)
    plans = json.loads(_array_after(js, "db.plans.insertMany("))
    users = json.loads(_array_after(js, "db.users.insertMany("))
    design_b = {name: json.loads(_array_after(js, f"db.{name}.insertMany("))
                for name in DESIGN_B_COLLECTIONS}
    plan_ids = {p["planId"] for p in plans}
    assert all(u["subscriptionSnapshot"]["planId"] in plan_ids
               for u in users if "subscriptionSnapshot" in u)
    return plans, users, design_b


PLANS, USERS, DESIGN_B = _load()

# Part 3: Sarah's rides, all with Ahmad (the only GrabCar driver in the seed).
# 3.3 inserts the first four and 3.5 the fifth (seed-data.md, Walkthrough 5).
RIDES = [
    {"rideId": f"R-100{i}", "passengerId": "passenger-1001", "driverId": "driver-5582",
     "fare": fare, "date": date}
    for i, (fare, date) in enumerate([(14.5, "2025-01-13"), (18.5, "2025-01-15"), (12.5, "2025-01-17"),
                                      (21.5, "2025-01-20"), (16.5, "2025-01-22")], start=1)
]
NAMES = {u["userId"]: u["displayName"] for u in USERS}

# Part 4: Daniel signs up through the profile team's new sign-up screen, which saves
# "serviceAreas" where the other drivers have "preferredZones" (seed-data.md, Walkthrough 6).
DANIEL = {"userId": "driver-5584", "displayName": "Daniel Koh", "role": "driver", "driverType": "grabcar",
          "vehicle": {"make": "Honda", "model": "Jazz", "year": 2021,
                      "plateNumber": "SKA4321B", "vehicleType": "standard"},
          "preferences": {"maxDistance": 15, "serviceAreas": ["central", "north"], "autoAccept": True}}

# Part 5: RideLink starts selling rides to companies. A company's admin books rides for its
# staff, so the profile gets a new role (seed-data.md, Walkthrough 7).
ADMIN = {"userId": "admin-0001", "displayName": "Grace Lim", "role": "corporate_admin",
         "company": "Example Logistics Pte Ltd"}

# Part 6: Siti signs up with an old version of the driver app, from before the rename, which
# still saves "preferredZones" (seed-data.md, Walkthrough 8).
SITI = {"userId": "driver-5585", "displayName": "Siti Rahman", "role": "driver", "driverType": "grabcar",
        "vehicle": {"make": "Toyota", "model": "Vios", "year": 2019,
                    "plateNumber": "SLA5678C", "vehicleType": "standard"},
        "preferences": {"maxDistance": 10, "preferredZones": ["central", "west"], "autoAccept": False}}


def _films_from_lab():
    """The four films that last week's lab inserts, read from its insertOne cells.
    Dates stay as extended JSON ({"$date": ...}), which the Helpers cell reads with json_util."""
    films = []
    for cell in json.loads(FILMS_LAB.read_text())["cells"]:
        src = "".join(cell["source"])
        if cell["cell_type"] == "code" and "db.films.insertOne(" in src:
            obj = _array_after(src, "db.films.insertOne(")
            obj = re.sub(r'ISODate\("(\d{4}-\d{2}-\d{2})"\)', r'{"$date": "\1T00:00:00Z"}', obj)
            obj = re.sub(r",(\s*[\]}])", r"\1", obj)  # the lab's trailing commas
            films.append(json.loads(obj))
    assert [f["title"] for f in films] == ["Star Trek Into Darkness", "Iron Man 3",
                                            "This Means War", "The Amazing Spider - Man 2"]
    return films


FILMS = _films_from_lab()


def ride_summary(ride):
    """A ride's copy in the passenger's recentRides: what the home screen shows."""
    return {"rideId": ride["rideId"], "fare": ride["fare"], "date": ride["date"],
            "driver": NAMES[ride["driverId"]]}


def _data_json(value, width=140, indent=0, lead=0):
    """Like fmt_json, but a list of objects always has one object per line."""
    one = json.dumps(value, ensure_ascii=False)
    pad = " " * (indent + 2)
    if isinstance(value, list) and value and all(isinstance(v, dict) for v in value):
        items = [pad + _data_json(v, width, indent + 2, len(pad)) for v in value]
        return "[\n" + ",\n".join(items) + "\n" + " " * indent + "]"
    if not isinstance(value, dict) or not value or lead + len(one) <= width:
        return one
    parts = []
    for k, v in value.items():
        key = json.dumps(k, ensure_ascii=False) + ": "
        parts.append(pad + key + _data_json(v, width, indent + 2, len(pad) + len(key)))
    return "{\n" + ",\n".join(parts) + "\n" + " " * indent + "}"


def helpers_data():
    """The Helpers cell's lines that define PLANS, USERS, RIDES, DESIGN_B, DANIEL, ADMIN, SITI and FILMS."""
    out = []
    for name, docs, loader in (("PLANS", PLANS, "json"), ("USERS", USERS, "json"), ("RIDES", RIDES, "json"),
                               ("DESIGN_B", DESIGN_B, "json"), ("DANIEL", DANIEL, "json"),
                               ("ADMIN", ADMIN, "json"), ("SITI", SITI, "json"),
                               ("FILMS", FILMS, "json_util")):
        text = _data_json(docs)
        assert json.loads(text) == docs
        assert "'''" not in text
        out.append(f"{name} = {loader}.loads(r'''\n{text}\n''')")
    return "\n\n".join(out)


def role_table():
    """(role, users, fields that only users of this role have), in seed order."""
    roles = {}
    for u in USERS:
        roles.setdefault(u["role"], []).append(u)
    table = []
    for role, users in roles.items():
        others = {k for u in USERS if u["role"] != role for k in u}
        own = []
        for u in users:
            own += [k for k in u if k not in others and k not in own]
        table.append((role, [u["displayName"] for u in users], own))
    return table
