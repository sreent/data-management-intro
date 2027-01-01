"""Knowledge Graphs code-along, the close: back to the question; a graph, tables or a tree."""
import re
from pathlib import Path

from rdflib import RDF, RDFS, Graph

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
    ("1 · Write triples",
     "films.xml became 37 triples (Part 1); the data service and Wikidata publish RDF already."),
    ("2 · Shared names",
     "URIs built from IMDb ids, so a film has one URI in both sources and the merge joins them (Part 2). "
     "owl:sameAs joins names that differ (Part 5)."),
    ("3 · Shared vocabulary",
     "An ontology: both files take their terms from it, such as ex:hasName, and its rules add what the facts "
     "imply, such as every director being a person (Part 2)."),
    ("4 · Ask one query",
     "SPARQL matches one pattern across the merged graph: OPTIONAL for facts that may be missing, "
     "a property path for links of any length (Parts 3–5)."),
]
assert len(CATALOGUE) == 37 and (EX.Director, RDFS.subClassOf, EX.Person) in VOCAB
from kg_data import SOURCE_B   # noqa: E402  ex:hasName is the one property that both files use
assert {p for _, p, _ in CATALOGUE} & {p for _, p, _ in SOURCE_B} - {RDF.type} == {EX.hasName}
CHALAMET = EX.person_nm3154303
assert len(list(CATALOGUE.objects(CHALAMET, EX.actedIn))) == 2, "Chalamet: one node, two films"
assert 'actor id="nm3154303"' in (REPO / "resources" / "movie-kg" / "films.xml").read_text(), "films.xml gives actors ids"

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
    ("Actors who have worked with two of our directors",
     "a four-way join: the roles and the films, each used twice",
     "code, or a path that compares the actors’ ids",
     "one pattern, or a property path (Part 4)"),
    ("A fact that breaks the rules",
     "rejected by the table’s constraints",
     "rejected by the schema, an XSD or a JSON Schema, if there is one",
     "accepted: the rules add what it implies; SHACL or OWL can report it (Part 2)"),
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
    nodes = {"from": Node("ex:acct_2049", 112, 55), "t": Node("ex:transfer_1", 600, 55),
             "to": Node("ex:acct_3017", 1068, 55), "amount": Node("8000", 455, 175, kind="literal"),
             "date": Node('"2024-03-01"^^xsd:date', 860, 175, kind="literal")}
    edges = [("t", "from", "ex:fromAccount"), ("t", "to", "ex:toAccount"),
             ("t", "amount", "ex:amount", {"side": "left"}), ("t", "date", "ex:txnDate", {"side": "right"})]
    return draw(nodes, edges, 1180, 210, "One transfer in RDF: " + alt_text(edges, nodes))


def _pg_transfer():
    nodes = {"from": Node("acct_2049", 112, 45), "to": Node("acct_3017", 1068, 45)}
    edges = [("from", "to", ":TRANSFERRED_TO {amount: 8000}")]
    return draw(nodes, edges, 1180, 90, "The same transfer in a property graph: acct_2049, an edge "
                                        "TRANSFERRED_TO with amount 8000, acct_3017")


CELLS.extend([
    md(r'''
---

## Close — Back to the question: a graph, tables or a tree (~10 min)

### Today's question

*''' + QUESTION.replace("’", "'") + r'''*

1. **Write triples.** `films.xml` became 37 triples (Part 1); the data service and Wikidata publish RDF already.
2. **Shared names.** Lantern builds its URIs from IMDb ids, so a film has one URI in both sources, and merging the files joins them (Part 2). `owl:sameAs` joins names that differ, such as Lantern's and Wikidata's for the same director (Part 5).
3. **Shared vocabulary.** An ontology: both files take their terms from it, such as `ex:hasName`, and its rules add what the facts imply, such as every director being a person (Part 2).
4. **Ask one query.** SPARQL matches one pattern across the merged graph: `OPTIONAL` for facts that may be missing (Part 4), a property path for links of any length (Parts 4 and 5).

5.6 asked across all three sources at once: four files, 122 triples, seven rows. Two limits stay. The vocabulary adds facts but rejects none (Part 2), and a fact that no source holds is unknown, not false (Part 4).

### A graph, tables or a tree?

The same season in three models:

| | Tables | A tree: XML or JSON | A graph |
|---|---|---|---|
''' + "\n".join("| " + " | ".join(row).replace("’", "'") + " |" for row in COMPARE) + r'''

Lantern's season suits a graph: its facts come from three sources, and its questions follow links. Sometimes every record must pass the same rules first, like the invoice in XML for Contracts. Then tables, or a tree with a schema, suit better.

### From a graph to tables

The past papers also ask for the tables that would hold a graph's data (March 2025, question 4(j): a relational schema that mirrors the RDF). The usual rules, on Lantern's vocabulary:

| In the graph | In tables | In Lantern's data |
|---|---|---|
| a class | a table, with a row for each node and its URI or id as the key | `Film`, `Person`, `Genre` |
| a property whose object is a value | a column | `ex:hasTitle`: `Film.title` |
| a link that each node has once | a foreign key | `ex:directed`, one director for each film: `Film.director`, pointing to `Person` |
| a link with many at both ends | a table of pairs | `ex:hasGenre`: `FilmGenre(film, genre)` |
| a link with facts of its own | a table of its own, with a column for each fact | a role: `ActedIn(person, film, role)` |

`ActedIn` is where the `role` in `films.xml`, left out of the graph in 1.1, would go: in RDF it needs a node of its own, as 2.6's Answer shows.

### The next lecture: Property Graphs

A bank's compliance team, who check for money laundering, follows money from a flagged account, `acct_2049`, through transfers of more than \$5,000. A property path follows links, but it cannot test each link that it follows, and in RDF a transfer's amount needs a node for the transfer. This is one transfer written that way, with the words that the Property Graphs lab uses:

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
                                    "and the next lecture, Property Graphs",
                     "start": "close-title"}


@slide_fn
def close_title(C, O):
    body = '''
<p class="eyebrow">Close · 10 min</p>
<h1>Back to the question: a graph, tables or a tree</h1>
<p class="lede">Today’s question, answered. Then when a graph suits the data, and what comes next.</p>
''' + recap("In Part 5", "Wikidata gave the directors’ places of birth. One link for each director joined it to "
                         "Lantern’s graph, and one query asked across all three sources. CONSTRUCT wrote the "
                         "programme in schema.org’s terms.")
    return slide("close-title", body=body, cls="opener", notes="""
Ten minutes: about four for today’s question, four for choosing a model, and two for the next lecture.""")


@slide_fn
def close_question(C, O):
    out = O["5.6"]
    assert "122 triples in the merged graph" in out and len(_rows(out)) == 7, out
    cards = "".join(f'<div class="card"><h3>{esc(a)}</h3><p class="body">{esc(b)}</p></div>' for a, b in ANSWER)
    body = f'''
<p class="lede">{esc(QUESTION)}</p>
<div class="cards four">{cards}</div>
<p class="note">Two limits stay: the rules add facts but reject none (Part 2), and a fact that no source holds is unknown, not false (Part 4).</p>'''
    return slide("close-question", eyebrow=CLOSE, title="Today’s question", body=body, notes="""
Back to the question from the start. Ask the class first: what did Lantern have to do before one query could cross all three sources? Take a few answers, then show the four steps.

The second step does most of the work. Because Lantern built its URIs from IMDb ids, as the film data service does, merging the two files joined their facts with no code at all; Wikidata uses other names, so it took one owl:sameAs link for each director. Both files take their terms from the vocabulary (ex:hasName is in both), and its rules add the facts that the data implies. SPARQL then asks with one pattern, across whatever the graph holds: 5.6 asked across all three sources at once, four files, 122 triples, seven rows.

The two limits are what the students should remember when they choose a model. The rules add facts and never reject one, so Murphy became a film in Part 2. And a missing fact is unknown: Wikidata lists Academy Awards for three of the four films that have none in our graph (Part 4).""")


@slide_fn
def close_choose(C, O):
    trs = "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td><td>{esc(c)}</td><td>{esc(d)}</td></tr>"
                  for a, b, c, d in COMPARE)
    body = f'''
<table class="t"><tr class="thead"><th style="width:22%"></th><th style="width:26%">Tables</th>
<th style="width:26%">A tree: XML or JSON</th><th style="width:26%">A graph</th></tr>{trs}</table>
<p class="note">Lantern’s season suits a graph: its facts come from three sources, and its questions follow links. Sometimes every record must pass the same rules first, like the invoice in XML for Contracts. Then tables, or a tree with a schema, suit better.</p>'''
    return slide("close-choose", eyebrow=CLOSE, title="A graph, tables or a tree?", body=body, notes="""
Ask first: if Lantern had only its own catalogue, would it need a graph? Let a few students answer before you show the table.

Read it by row. Tables store Chalamet once, in a table of people, and link him to his films through a table of roles; a tree, such as films.xml or a JSON document per film, writes him inside each film. A new source means new tables or columns, or a schema that allows new elements, before any data goes in; in a graph it means more triples. The question that follows links is a four-way join in tables, and one pattern in a graph. The last row is the price: tables and schemas reject a bad record, and the graph accepts it.

Past papers ask for this judgement for many marks: the March 2023 paper’s question 4(e) asks for a relational model to be assessed and compared with one other model, a Linked Data graph among them; the March 2024 paper’s question 2(c) weighs live Linked Open Data against copying the data into a relational database. Ask students to give the reason, not only the choice.

For the tables column, the past papers also ask for the schema itself (March 2025, question 4(j), 10 marks): each class a table, each value a column, a link that each node has once a foreign key, a link with many at both ends a table of pairs, and a link with facts of its own, such as a role, a table of its own. The notebook’s close has the table for Lantern.""")


@slide_fn
def close_next(C, O):
    body = f'''
<div class="cols">
<div class="stack grow">
<p class="label">One transfer in RDF, with the Property Graphs lab’s words</p>
{_rdf_transfer()}
<p class="label" style="margin-top:44px">The same transfer in a property graph</p>
{_pg_transfer()}
</div>
<p class="note" style="width:400px">A bank checks for money laundering: it follows money from acct_2049 through transfers of more than $5,000. A property path cannot test each link it follows, and in RDF the amount needs a node for the transfer. A property graph puts it on the edge.</p>
</div>'''
    return slide("close-next", eyebrow=CLOSE, title="The next lecture: Property Graphs", body=body, notes="""
Property Graphs starts from a question that regulators ask: from a flagged account, follow the transfers of more than $5,000, up to three steps. Today’s property paths follow links of any length, such as wdt:P19/wdt:P131*, but a path cannot test anything about the links it follows. And in RDF an edge is only a predicate: to give a transfer an amount and a date, the transfer must become a node of its own, as the top drawing shows with the Property Graphs lab’s words (its ex: is http://example.org/fraud#, not today’s). Every arrow in that drawing leaves the transfer, because the transfer is the subject of each triple. The transfer is a node because it is a fact about several things, the two accounts, the amount and the date, as Murphy’s award in 2.6’s Answer and Chalamet’s role in Dune were. The ovals in the bottom drawing are property-graph nodes, not URIs: a property graph puts the amount on the edge, and its query language, Cypher, can test it at every step. The values are the next lecture’s own: acct_2049 sent acct_3017 $8,000 on 1 March 2024.""")
