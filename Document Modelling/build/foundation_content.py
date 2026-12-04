"""JSON and MongoDB code-along: every notebook cell and slide, in order.

Each part lives in its own module and appends its cells, slides and deck section to the
registry in kit.py, as content.py does for the Document Modelling code-along. A numbered
step (e.g. "2.3") is one notebook code cell; its slide takes that cell's code from C["2.3"]
and the output recorded by the last run from O["2.3"].
"""
from kit import CELLS, SLIDES, SECTIONS  # noqa: F401  (the registry build_foundation.py reads)

import foundation_opening  # noqa: F401,E402  title, setup cells, opening slides
import foundation_part1    # noqa: F401,E402  JSON: one order, written as text
import foundation_part2    # noqa: F401,E402  find, beside SQL
import foundation_part3    # noqa: F401,E402  search an array
import foundation_part4    # noqa: F401,E402  correct an element in an array, and other changes
import foundation_part5    # noqa: F401,E402  the aggregation pipeline
import foundation_close    # noqa: F401,E402  what you can do now, and a claim for Topic 6
