"""Topic 6 code-along: every notebook cell and slide, in order.

Each part lives in its own module and appends its cells, slides and deck
section to the registry in kit.py. A numbered step (e.g. "1.2") is one notebook
code cell; its slide takes that cell's code from C["1.2"] and the output
recorded by the last run from O["1.2"] (and, for a %%sql result, the table
Colab shows from O["1.2#table"]).
"""
from kit import CELLS, SLIDES, SECTIONS  # noqa: F401  (the registry build.py reads)

import opening  # noqa: F401,E402  title, setup cells, opening slides
import part1    # noqa: F401,E402  RideLink in MySQL tables
import part2    # noqa: F401,E402  the profile as one MongoDB document
import part3    # noqa: F401,E402  what stays in the profile, what gets a collection
import part4    # noqa: F401,E402  what the profile's readers rely on: the contract
import part5    # noqa: F401,E402  changing the profile without breaking its readers
import part6    # noqa: F401,E402  where the contract is checked
import part7    # noqa: F401,E402  the wrong choice, one index, the 06 lab, and what comes next
