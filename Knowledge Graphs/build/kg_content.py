"""Knowledge Graphs code-along: every notebook cell and slide, in order.

Each part lives in its own module and appends its cells, slides and deck section to the registry in
kit.py (Document Modelling/build), as the other code-along decks' content modules do. A numbered step
(e.g. "1.2") is one notebook code cell; its slide takes that cell's code from C["1.2"] and the output
recorded by the last run from O["1.2"].
"""
from kit import CELLS, SLIDES, SECTIONS  # noqa: F401  (the registry build_kg.py reads)

import kg_opening  # noqa: F401,E402  title, setup cells, opening slides
import kg_part1    # noqa: F401,E402  facts as triples: one film, then the catalogue
import kg_part2    # noqa: F401,E402  one graph from two sources, and the vocabulary they share
import kg_part3    # noqa: F401,E402  questions as graph patterns: SPARQL on the merged graph
import kg_part4    # noqa: F401,E402  missing facts and longer paths
import kg_part5    # noqa: F401,E402  facts from Wikidata: Linked Data, and publishing the programme
import kg_close    # noqa: F401,E402  back to the question: a graph, tables or a tree
