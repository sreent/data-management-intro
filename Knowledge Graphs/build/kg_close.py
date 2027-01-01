"""Knowledge Graphs code-along, the close: back to the question; a graph, tables or a tree."""
import re
from pathlib import Path

from rdflib import RDFS, Graph

from kit import CELLS, SECTIONS, slide_fn, md, recap, slide, esc
from kg_data import CATALOGUE, VOCAB, EX
from kg_draw import Node, draw, alt_text
from kg_part3 import _rows

CLOSE = "Close"
REPO = Path(__file__).resolve().parents[2]
QUESTION = ("Lantern’s film facts are in three places that do not share a schema. "
            "How does it put them together, and ask one question across all three?")
assert QUESTION in (Path(__file__).parent / "kg_opening.py").read_text(), "the close answers the opening's question"

# The answer, in four steps, each where the lecture showed it
ANSWER = [
    ("1 · Write each source as triples",
     "films.xml became 37 triples (Part 1). The data service and Wikidata publish RDF already."),
    ("2 · Give each thing one name",
     "URIs built from IMDb ids, so a film has one URI in both sources and the merge joins them (Part 2). "
     "owl:sameAs joins names that differ (Part 5)."),
    ("3 · Share a vocabulary",
     "ex:Film and ex:directed mean the same in both files. The vocabulary’s rules add what follows, "
     "such as every director being a person (Part 2)."),
    ("4 · Ask with one pattern",
     "SPARQL matches a pattern across the merged graph: OPTIONAL for facts that may be missing, "
     "a property path for links of any length (Parts 3–5)."),
]
assert len(CATALOGUE) == 37 and (EX.Director, RDFS.subClassOf, EX.Person) in VOCAB
CHALAMET = EX.person_nm3154303
assert len(list(CATALOGUE.objects(CHALAMET, EX.actedIn))) == 2, "Chalamet: one node, two films"

# The same season in three models (the plan slide promises "a graph, tables or a tree")
COMPARE = [
    ("Chalamet, in two films",
     "one row for him, linked to each film in a table of roles",
     "written inside each film, as in films.xml: twice",
     "one node, with an edge to each film (Part 1)"),
    ("Facts from a new source",
     "new tables or columns, agreed before the data goes in",
     "a new element or field, which the schema must allow",
     "more triples, with no schema to change (Part 2)"),
    ("Actors in films by two of our directors",
     "a four-way join: the roles and the films, each used twice",
     "code, or a path that compares the actors’ names as strings",
     "one pattern, or a property path (Part 4)"),
    ("A fact that breaks the rules",
     "rejected by the table’s constraints",
     "rejected by the schema, an XSD or a JSON Schema, if there is one",
     "accepted: the rules add what follows from it; SHACL or OWL can report it (Part 2)"),
]

# The next lecture's first transfer, as its seed writes it and as its lab writes a transfer in RDF
SEED = (REPO / "resources" / "financial-transfers" / "seed-data.cypher").read_text()
assert "CREATE (a1:Account {id: 'acct_2049'" in SEED and "CREATE (a2:Account {id: 'acct_3017'" in SEED
EDGE = "-[:TRANSFERRED_TO {amount: 8000, date: date('2024-03-01'), transfer_type: 'wire'}]->"
assert f"CREATE (a1){EDGE}(a2)" in SEED, "acct_2049 sends acct_3017 $8,000 on 2024-03-01"
LAB = (REPO / "Property Graphs" / "10-lab-property-graphs-cypher-traversal.ipynb").read_text()
assert all(w in LAB for w in ("a ex:Transfer", "ex:fromAccount", "ex:toAccount", "ex:amount", "ex:txnDate",
                              "PREFIX ex: <http://example.org/fraud#>")), "the lab's words for a transfer in RDF"
TRANSFER_TTL = '''@prefix ex:  <http://example.org/fraud#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

ex:transfer_1  a ex:Transfer ;
    ex:fromAccount  ex:acct_2049 ;
    ex:toAccount    ex:acct_3017 ;
    ex:amount       8000 ;
    ex:txnDate      "2024-03-01"^^xsd:date .'''
assert len(Graph().parse(data=TRANSFER_TTL, format="turtle")) == 5, "the transfer is five triples"


def _rdf_transfer():
    nodes = {"from": Node("ex:acct_2049", 125, 55), "t": Node("ex:transfer_1", 565, 55),
             "to": Node("ex:acct_3017", 1000, 55), "amount": Node("8000", 420, 175, kind="literal"),
             "date": Node('"2024-03-01"^^xsd:date', 820, 175, kind="literal")}
    edges = [("t", "from", "ex:fromAccount"), ("t", "to", "ex:toAccount"),
             ("t", "amount", "ex:amount", {"side": "left"}), ("t", "date", "ex:txnDate", {"side": "right"})]
    return draw(nodes, edges, 1120, 210, "One transfer in RDF: " + alt_text(edges, nodes))


def _pg_transfer():
    nodes = {"from": Node("acct_2049", 125, 45), "to": Node("acct_3017", 1000, 45)}
    edges = [("from", "to", ":TRANSFERRED_TO {amount: 8000}")]
    return draw(nodes, edges, 1120, 90, "The same transfer in a property graph: acct_2049, an edge "
                                        "TRANSFERRED_TO with amount 8000, acct_3017")


CELLS.extend([
    md(r'''
---

## Close — Back to the question: a graph, tables or a tree (~15 min)

### Today's question

*''' + QUESTION.replace("’", "'") + r'''*

1. **Write each source as triples.** `films.xml` became 37 triples (Part 1). The data service and Wikidata publish RDF already.
2. **Give each thing one name.** Lantern builds its URIs from IMDb ids, so a film has one URI in both sources, and merging the files joins them (Part 2). `owl:sameAs` joins names that differ, such as Lantern's and Wikidata's for the same director (Part 5).
3. **Share a vocabulary.** `ex:Film` and `ex:directed` mean the same in both files. The vocabulary's rules add what follows, such as every director being a person (Part 2).
4. **Ask with one pattern.** SPARQL matches a pattern across the merged graph: `OPTIONAL` for facts that may be missing (Part 4), a property path for links of any length (Parts 4 and 5).

5.6 asked across all three sources at once: four files, 122 triples, seven rows. Two limits stay. The vocabulary adds facts but rejects none (Part 2), and a fact that no source holds is unknown, not false (Part 4).

### A graph, tables or a tree?

The same season in three models:

| | Tables | A tree: XML or JSON | A graph |
|---|---|---|---|
''' + "\n".join("| " + " | ".join(row).replace("’", "'") + " |" for row in COMPARE) + r'''

Lantern's season suits a graph: its facts come from three sources, and its questions follow links. Where every record must pass the same rules before it is stored or sent, as with the invoice in XML for Contracts, tables or a tree with a schema suit better.

### After the lecture, and the next lecture

After the lecture: about an hour and a half of practice, in the style of the past papers.

**Next: Property Graphs.** A compliance team follows money from a flagged account, `acct_2049`, through transfers of more than \$5,000. A property path follows links, but it cannot test each link that it follows, and in RDF a transfer's amount needs a node for the transfer. This is one transfer written that way, with the words that the Property Graphs lab uses:

```turtle
''' + TRANSFER_TTL + r'''
```

A property graph puts the amount and the date on the edge itself, and Cypher tests them at every step. In the next lecture's data, the same transfer is one edge:

```
(:Account {id: 'acct_2049'})''' + EDGE + r'''(:Account {id: 'acct_3017'})
```
'''),
])

SECTIONS["close"] = {"description": "Close: today's question answered, a graph, tables or a tree, "
                                    "and what comes after the lecture: practice, then Property Graphs",
                     "start": "close-title"}


@slide_fn
def close_title(C, O):
    body = '''
<p class="eyebrow">Close · 15 min</p>
<h1>Back to the question: a graph, tables or a tree</h1>
<p class="lede">Today’s question, answered. Then when a graph suits the data, and what comes after the lecture.</p>
''' + recap("In Part 5", "Wikidata gave the directors’ places of birth. One link for each director joined it to "
                         "Lantern’s graph, and one query asked across all three sources. CONSTRUCT wrote the "
                         "programme in schema.org’s words.")
    return slide("close-title", body=body, cls="opener", notes="""
Fifteen minutes: about five for today’s question, five for choosing a model, and three for what comes after the lecture.""")


@slide_fn
def close_question(C, O):
    out = O["5.6"]
    assert "122 triples in the merged graph" in out and len(_rows(out)) == 7, out
    cards = "".join(f'<div class="card"><h3>{esc(a)}</h3><p class="body">{esc(b)}</p></div>' for a, b in ANSWER)
    body = f'''
<p class="lede">{esc(QUESTION)}</p>
<div class="cards four">{cards}</div>
<p class="note">5.6 asked across all three sources at once: four files, 122 triples, seven rows. Two limits stay: the vocabulary adds facts but rejects none (Part 2), and a fact that no source holds is unknown, not false (Part 4).</p>'''
    return slide("close-question", eyebrow=CLOSE, title="Today’s question", body=body, notes="""
Back to the question from the start. Ask the class first: what did Lantern have to do before one query could cross all three sources? Take a few answers, then show the four steps.

The second step does most of the work. Because Lantern built its URIs from IMDb ids, as the film data service does, merging the two files joined their facts with no code at all; Wikidata uses other names, so it took one owl:sameAs link for each director. The vocabulary makes the two files mean the same by ex:directed, and its rules add facts that follow from the data. SPARQL then asks with one pattern, across whatever the graph holds.

The two limits are what the students should remember when they choose a model. The rules add facts and never reject one, so Murphy became a film in Part 2. And a missing fact is unknown: Wikidata lists Academy Awards for three of the four films that have none in our graph (Part 4).""")


@slide_fn
def close_choose(C, O):
    trs = "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td><td>{esc(c)}</td><td>{esc(d)}</td></tr>"
                  for a, b, c, d in COMPARE)
    body = f'''
<table class="t"><tr class="thead"><th style="width:22%"></th><th style="width:26%">Tables</th>
<th style="width:26%">A tree: XML or JSON</th><th style="width:26%">A graph</th></tr>{trs}</table>
<p class="note">Lantern’s season suits a graph: its facts come from three sources, and its questions follow links. Where every record must pass the same rules before it is stored or sent, as with the invoice in XML for Contracts, tables or a tree with a schema suit better.</p>'''
    return slide("close-choose", eyebrow=CLOSE, title="A graph, tables or a tree?", body=body, notes="""
Ask first: if Lantern had only its own catalogue, would it need a graph? Let a few students answer before you show the table.

Read it by row. Tables store Chalamet once, in a table of people, and link him to his films through a table of roles; a tree, such as films.xml or a JSON document per film, writes him inside each film. A new source means new tables or columns, or a schema that allows new elements, before any data goes in; in a graph it means more triples. The question that follows links is a four-way join in tables, and one pattern in a graph. The last row is the price: tables and schemas reject a bad record, and the graph accepts it.

Past papers ask for this judgement for many marks: the March 2023 paper’s question 4(e) asks for a relational model to be assessed and compared with one other model, a Linked Data graph among them; the March 2024 paper’s question 2(c) weighs live Linked Open Data against copying the data into a relational database. Ask students to give the reason, not only the choice.""")


@slide_fn
def close_next(C, O):
    body = f'''
<p class="lede">After the lecture: about an hour and a half of practice in the notebook, in the style of the past papers.</p>
<div class="cols">
<div class="stack grow">
<p class="label">One transfer in RDF, with the Property Graphs lab’s words</p>
{_rdf_transfer()}
<p class="label">The same transfer in a property graph</p>
{_pg_transfer()}
</div>
<p class="note" style="width:440px">Next, Property Graphs: a compliance team follows money from acct_2049 through transfers of more than $5,000. A property path cannot test each link it follows, and in RDF the amount needs a node for the transfer. A property graph puts it on the edge.</p>
</div>'''
    return slide("close-next", eyebrow=CLOSE, title="After the lecture, and the next lecture", body=body, notes="""
The practice after the lecture is about an hour and a half, in the notebook, in the style of the past papers.

Property Graphs starts from a question that regulators ask: from a flagged account, follow the transfers of more than $5,000, up to three steps. Today’s property paths follow links of any length, such as wdt:P19/wdt:P131*, but a path cannot test anything about the links it follows. And in RDF an edge is only a predicate: to give a transfer an amount and a date, the transfer must become a node of its own, as the top drawing shows with the Property Graphs lab’s words (its ex: is http://example.org/fraud#, not today’s). Every arrow in that drawing leaves the transfer, because the transfer is the subject of each triple. The ovals in the bottom drawing are property-graph nodes, not URIs: a property graph puts the amount on the edge, and its query language, Cypher, can test it at every step. The values are the next lecture’s own: acct_2049 sent acct_3017 $8,000 on 1 March 2024.""")
