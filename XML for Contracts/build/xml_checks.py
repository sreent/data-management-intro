"""Checkers for the steps whose answers are words, not code: the element contract card (2.3) and
the check each of the first try's errors fails (2.5). CHECKS_SRC goes into the notebook's Helpers
cell as it is; the build runs it here too, to test it against right and wrong answers.
"""

CHECKS_SRC = r'''
# Checkers for the steps where you read the contract (2.3) and the validator's messages (2.5)
def _norm(value):
    return " ".join(str(value).lower().replace("xs:", "").split()).strip("() ")

CARD = [  # field, is the value right?, a hint if it is not
    ("Name", lambda v: _norm(v) == "paymentmethodcode", "the element this card is about"),
    ("Parent", lambda v: _norm(v) in {"paymentmeans", "paymentmeanstype"},
     "which xs:complexType declares it, and which element has that type?"),
    ("Compositor", lambda v: _norm(v) == "sequence",
     "the xs:sequence, xs:choice or xs:all around its declaration"),
    ("Cardinality", lambda v: _norm(v).replace(" ", "").replace("..", ",") == "1,1",
     "minOccurs and maxOccurs on its xs:element: when they are left out, both are 1"),
    ("Type", lambda v: _norm(v) == "paymentmethodcodetype", 'the type="..." on its xs:element'),
    ("Children", lambda v: _norm(v) in {"none", "no", "-", "n/a", ""},
     "its type is a simple type: text, no child elements"),
    ("Restrictions", lambda v: all(code in str(v) for code in ("30", "42", "48")),
     "the values that its type's xs:restriction allows"),
    ("Attributes", lambda v: _norm(v) in {"none", "no", "-", "n/a", ""},
     "does its type declare an xs:attribute?"),
]

def check_card(card):
    right = 0
    for field, ok, hint in CARD:
        value = card.get(field, "")
        if ok(value):
            right += 1
            print(f"✓ {field:<13} {value}")
        else:
            print(f"✗ {field:<13} {value}   ← {hint}")
    print(f"{right} of {len(CARD)} fields match the contract.")

CHECK_WORDS = {"name": "name", "order": "order", "sequence": "order",
               "how many": "how many", "cardinality": "how many", "count": "how many",
               "value": "value", "kind of value": "value", "type": "value", "content": "value"}
FIVE = {  # the line a message names -> the check it fails, and a hint
    4: ("value", "IssueDate is the right element, in the right place. Is its value written as an xs:date, year-month-day?"),
    12: ("how many", "The message names Address, but Address is correct. What is missing just before it?"),
    37: ("order", "Both elements belong in MonetaryTotal. Are they where its xs:sequence puts them?"),
    42: ("value", "The element is right. Is its value one of the codes its type allows?"),
    45: ("name", "Compare the element's name with the one the contract declares."),
}

def check_checks(checks):
    right = 0
    for line, (want, hint) in FIVE.items():
        given = str(checks.get(line, "")).strip().lower()
        if CHECK_WORDS.get(given) == want:
            right += 1
            print(f"✓ line {line:<3} {given}")
        else:
            print(f"✗ line {line:<3} {given or '(blank)'}   ← {hint}")
    print(f"{right} of {len(FIVE)} right.")
'''

CARD_ANSWERS = ["PaymentMeans", "xs:sequence", "(1, 1)", "PaymentMethodCodeType", "enumeration: 30, 42, 48"]
CHECK_ANSWERS = ["value", "how many", "order", "value", "name"]


def _selftest():
    """The checkers accept the answers in 2.3 and 2.5, and catch wrong ones."""
    import contextlib
    import io

    space = {}
    exec(CHECKS_SRC, space)

    def run(fn, arg):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            space[fn](arg)
        return out.getvalue()

    right_card = {"Name": "PaymentMethodCode", "Children": "none", "Attributes": "none",
                  **dict(zip(["Parent", "Compositor", "Cardinality", "Type", "Restrictions"], CARD_ANSWERS))}
    assert run("check_card", right_card).endswith("8 of 8 fields match the contract.\n")
    assert "✗ Cardinality" in run("check_card", {**right_card, "Cardinality": "(0, 1)"})
    assert run("check_card", {**right_card, "Cardinality": "1..1", "Compositor": "sequence"}).endswith(
        "8 of 8 fields match the contract.\n")
    right_checks = dict(zip([4, 12, 37, 42, 45], CHECK_ANSWERS))
    assert run("check_checks", right_checks).endswith("5 of 5 right.\n")
    assert "✗ line 12" in run("check_checks", {**right_checks, 12: "order"})


_selftest()
