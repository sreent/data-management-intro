"""XML for Contracts code-along: every notebook cell and slide, in order.

Each part lives in its own module and appends its cells, slides and deck section to the registry
in kit.py (Document Modelling/build), as the Topic 6 decks' content modules do. A numbered step
(e.g. "2.3") is one notebook code cell; its slide takes that cell's code from C["2.3"] and the
output recorded by the last run from O["2.3"].
"""
from kit import CELLS, SLIDES, SECTIONS  # noqa: F401  (the registry build_xml.py reads)

import xml_opening  # noqa: F401,E402  title, setup cells, opening slides
import xml_part1    # noqa: F401,E402  parse: one invoice, written as XML
import xml_part2    # noqa: F401,E402  validate: the XSD, the five errors, a DTD
import xml_part3    # noqa: F401,E402  extract: XPath, the business rules, exam traps
import xml_part4    # noqa: F401,E402  the real format: UBL namespaces, TEI, RelaxNG
import xml_close    # noqa: F401,E402  close: today's question, XML or JSON, practice
