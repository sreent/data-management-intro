"""Topic 6 lab: every notebook cell, in order.

The lab follows the code-along and tests its answer. Each part lives in its own
module and appends its cells to the registry in kit.py, as content.py's parts
do; build_lab.py builds the notebook from them in a process of its own, so the
lab's step numbers never meet the code-along's.
"""
from kit import CELLS  # noqa: F401  (the registry build_lab.py reads)

import lab_setup  # noqa: F401,E402  title, setup and Helpers
import lab_part1  # noqa: F401,E402  warm-up: find one element in a list, then correct it
import lab_part2  # noqa: F401,E402  what goes where: Design B, beside today's design
import lab_part3  # noqa: F401,E402  a change of your own, in steps
import lab_part4  # noqa: F401,E402  check it: a menu contract, warn then error, a reader's test
import lab_part5  # noqa: F401,E402  make the rides team's query fast
import lab_part6  # noqa: F401,E402  your verdict
