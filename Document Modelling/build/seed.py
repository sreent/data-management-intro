"""RideLink's data for the notebook, read from resources/ridelink/seed-data.js.

The notebook's Helpers cell carries this data as JSON text (see helpers_data()),
so Colab needs nothing from the repository. Two changes to the course seed:
each subscriptionSnapshot gets the planId of the plan it was taken from, which
Part 3 joins on; and the Design B collections are left for Part 3 to load.
"""
import json
import re
from pathlib import Path


SEED_JS = Path(__file__).resolve().parents[2] / "resources" / "ridelink" / "seed-data.js"

PLAN_AT_SIGN_UP = {
    "passenger-1002": "plan-premium",
    "driver-5582": "plan-premium",
    "driver-5583": "plan-grabfood-partner",
    "merchant-0891": "plan-grabfood-partner",
    "merchant-0892": "plan-grabfood-standard",
}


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


def _load():
    js = re.sub(r"^\s*//.*$", "", SEED_JS.read_text(), flags=re.M)
    plans = json.loads(_array_after(js, "db.plans.insertMany("))
    users = json.loads(_array_after(js, "db.users.insertMany("))
    for user in users:
        snap = user.get("subscriptionSnapshot")
        if snap is not None:
            user["subscriptionSnapshot"] = {"planId": PLAN_AT_SIGN_UP[user["userId"]], **snap}
    assert set(PLAN_AT_SIGN_UP) == {u["userId"] for u in users if "subscriptionSnapshot" in u}
    return plans, users


PLANS, USERS = _load()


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
    """The Helpers cell's lines that define PLANS and USERS."""
    out = []
    for name, docs in (("PLANS", PLANS), ("USERS", USERS)):
        text = _data_json(docs)
        assert json.loads(text) == docs
        assert "'''" not in text
        out.append(f"{name} = json.loads(r'''\n{text}\n''')")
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
