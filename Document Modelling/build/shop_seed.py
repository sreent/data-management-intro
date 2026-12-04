"""The shop's documents for the JSON and MongoDB code-along, read from
resources/orders-payments/seed-documents.js.

seed-documents.js holds the rows of seed-data.sql as documents: 5 customers,
6 products, and 7 orders, each with its lines and its payment. The notebook's
Helpers cell carries them as JSON text (see helpers_data()), so Colab needs
nothing from the repository.
"""
import json
import re
from pathlib import Path

from seed import _array_after, _data_json

SEED_JS = Path(__file__).resolve().parents[2] / "resources" / "orders-payments" / "seed-documents.js"


def _load():
    js = re.sub(r"^\s*//.*$", "", SEED_JS.read_text(), flags=re.M)
    found = [json.loads(_array_after(js, f"db.{name}.insertMany("))
             for name in ("customers", "products", "orders")]
    customers, products, orders = found
    names = {p["_id"]: p["name"] for p in products}
    for order in orders:
        assert all(line["name"] == names[line["product_id"]] for line in order["lines"]), order["_id"]
        assert round(sum(l["quantity"] * l["unit_price"] for l in order["lines"]), 2) == order["order_total"]
    return found


CUSTOMERS, PRODUCTS, ORDERS = _load()


def order(order_id):
    return next(o for o in ORDERS if o["_id"] == order_id)


def helpers_data():
    """The Helpers cell's lines that define CUSTOMERS, PRODUCTS and ORDERS."""
    out = []
    for name, docs in (("CUSTOMERS", CUSTOMERS), ("PRODUCTS", PRODUCTS), ("ORDERS", ORDERS)):
        text = _data_json(docs)
        assert json.loads(text) == docs
        assert "'''" not in text
        out.append(f"{name} = json.loads(r'''\n{text}\n''')")
    return "\n\n".join(out)
