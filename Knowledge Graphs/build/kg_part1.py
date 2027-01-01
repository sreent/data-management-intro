"""Knowledge Graphs code-along, Part 1 — Facts as triples: one film from the catalogue, then all of it."""
import json

from kit import (CELLS, SECTIONS, slide_fn, md, code, block, step, expect, answer, blank_code, fill_answer,
                 filled, panel_code, panel_answer, panel_out, recap, turn, run, ASK, FILL, slide, esc, _highlight)
from kg_data import TEXT, lines_of, find_line, graph, CATALOGUE, EX
from kg_opening import dune_lines, bullets
from kg_helpers import run_helpers
from kg_draw import Node, draw, alt_text

P1 = "Part 1 · Facts as triples"


def panel_code_at(lines, lang, size, cls=""):
    """A code panel whose text is `size` px, for long lines beside another panel."""
    return panel_code(lines, lang=lang, cls=cls).replace('<p class="mono">', f'<p class="mono" style="font-size:{size}px">', 1)
DUNE_XML = lines_of("films.xml", 3, 8)
assert DUNE_XML[0].strip().startswith('<film id="tt1160419"') and DUNE_XML[-1].strip() == "</film>", DUNE_XML
TTL_HEAD = [l for l in lines_of("dune.ttl") if l.startswith("@prefix")]
CHALAMET = "ex:person_nm3154303"

INTERSTELLAR = '''
%%writefile interstellar.ttl
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix ex:  <http://example.org/movie#> .

ex:film_tt0816692  a ex:Film ;
    ex:hasTitle     "Interstellar" ;
    ex:releaseYear  "2014"^^xsd:integer .

ex:person_nm0634240  a ex:Director ;
    ex:hasName   "Christopher Nolan" ;
    ex:directed  ex:film_tt0816692 .
'''
INTERSTELLAR_PIECES = ["ex:film_tt0816692", '"2014"^^xsd:integer', "ex:film_tt0816692"]
INTERSTELLAR_BLANKS = (INTERSTELLAR.replace("ex:film_tt0816692  a ex:Film", "___  a ex:Film")
                       .replace('"2014"^^xsd:integer', "___")
                       .replace("ex:directed  ex:film_tt0816692", "ex:directed  ___"))
# What films.xml says about Interstellar and its director: the check in 1.4 must agree
for piece in ['id="tt0816692" title="Interstellar" year="2014"', 'id="nm0634240" name="Christopher Nolan"']:
    assert piece in TEXT["films.xml"], piece

CONVERT = '''
# Convert every film in films.xml by the rules of 1.3, with each film's actors too
g = Graph()
g.bind("ex", EX)
for film in etree.parse("films.xml").getroot():
    f = EX["film_" + film.get("id")]
    g.add((f, RDF.type, EX.Film))
    g.add((f, EX.hasTitle, Literal(film.get("title"))))
    g.add((f, EX.releaseYear, Literal(int(film.get("year")))))
    director = film.find("director")
    d = EX["person_" + director.get("id")]
    g.add((d, RDF.type, EX.Director))
    g.add((d, EX.hasName, Literal(director.get("name"))))
    g.add((d, EX.directed, f))
    for actor in film.iter("actor"):
        a = EX["person_" + actor.get("id")]
        g.add((a, RDF.type, EX.Actor))
        g.add((a, EX.hasName, Literal(actor.get("name"))))
        g.add((a, EX.actedIn, f))

g.serialize("converted.ttl", format="turtle")
same = set(g) == set(Graph().parse("catalogue.ttl"))
print(f"converted.ttl: {len(g)} triples, {'the same as' if same else 'NOT the same as'} catalogue.ttl")
print()
triples(g, subject=EX.person_nm3154303)
'''
N_CATALOGUE = len(CATALOGUE)
# A second count, with a comma list: Nolan's entry in catalogue.ttl, as the file writes it
NOLAN_AT = find_line("catalogue.ttl", "ex:person_nm0634240  a ex:Director")
NOLAN_TTL = lines_of("catalogue.ttl", NOLAN_AT, NOLAN_AT + 2)
assert NOLAN_TTL[-1].count(",") == 2 and NOLAN_TTL[-1].endswith("."), NOLAN_TTL
NOLAN_CHECK = 'triples("catalogue.ttl", subject=EX.person_nm0634240)'
assert len(list(CATALOGUE.triples((EX.person_nm0634240, None, None)))) == 5
assert run_helpers(TEXT, NOLAN_CHECK).endswith("5 triples")
N_DUNE = len(graph("dune.ttl"))

CELLS.extend([
    md(r'''
---

## Part 1 — Facts as triples (~25 min)

Lantern's catalogue is `films.xml`, a tree: each film holds its director and its cast. This part writes the same facts in RDF, where each fact is one **triple**: a subject, a predicate and an object. Dune comes first, by hand; then a short program converts the whole catalogue.

| In RDF | In Turtle | In Dune's facts |
|---|---|---|
| a **URI**: the name of one thing | `ex:film_tt1160419` | the film, its director, its actor, and every property |
| a **literal**: a value | `"Dune"`, `"2021"^^xsd:integer` | the title, the year, the names |
| **`a`**: is a (short for `rdf:type`) | `ex:film_tt1160419 a ex:Film` | what kind of thing each one is |
| **`;`**: the same subject again | `... a ex:Film ; ex:hasTitle "Dune"` | the next fact about the same film |
| **`,`**: the same subject and predicate again | `ex:directed ex:film_A , ex:film_B` | a second film by the same director |
| **`.`**: the end of a subject's facts | `... "2021"^^xsd:integer .` | |

The URIs are built from the IMDb ids in `films.xml`: `ex:film_` and a film's id, `ex:person_` and a person's id. The `@prefix` lines at the top of a file say what `ex:` and `xsd:` stand for.
'''),
    block("1.1", "1.2", "Dune as facts"),
    step("1.1", "Dune in the catalogue, and the same film as triples",
         body="`!head -8` prints the first eight lines of a file: Dune's entry in `films.xml`, the file from XML for "
              "Contracts. `!cat` prints `dune.ttl`: the same film, its director and its actor, as triples in Turtle."),
    code("!head -8 films.xml\n!cat dune.ttl", label="1.1"),
    expect("Dune's `<film>` element, with its `<director>` and its `<cast>`; then `dune.ttl`: two `@prefix` lines, "
           "and the facts about three subjects: the film, Denis Villeneuve and Timothée Chalamet."),
    step("1.2", "How many triples?",
         body="`triples()`, from the Helpers cell, reads a Turtle file and prints its triples, one per line, with the "
              "file's prefixes.",
         ask="How many triples does `dune.ttl` hold? Count them in the file, in 1.1, before you run the cell."),
    code('triples("dune.ttl")', label="1.2"),
    answer("**9: three about each subject.** After a subject, each `;` starts another triple about the same subject, "
           "and the `.` ends its facts. `a` is a predicate too: `a ex:Film` is a triple. The past papers ask for a "
           "count like this in almost every sitting, usually with `,` as well: `ex:directed ex:film_A , ex:film_B` is "
           "two triples.\n\n"
           "**Try it, with commas.** Nolan's entry in `catalogue.ttl` is\n\n```turtle\n" + "\n".join(NOLAN_TTL)
           + "\n```\n\nCount its triples, then check your count: run `" + NOLAN_CHECK + "` in a new cell."),

    block("1.3", "1.4", "Write Interstellar's facts"),
    step("1.3", "Interstellar, written as triples",
         body="The second film in `films.xml` is Interstellar: id `tt0816692`, year 2014, directed by Christopher "
              "Nolan, id `nm0634240`. Write its facts as `dune.ttl` writes Dune's: the film, then its director. The "
              "rules: a film's URI is `ex:film_` followed by its id; a year is an integer, written with its datatype; "
              "and `ex:directed` points from the director to the film.",
         task="the film's URI, its year, and the film that Nolan directed."),
    blank_code(INTERSTELLAR_BLANKS, label="1.3", answers=INTERSTELLAR_PIECES, done=INTERSTELLAR),
    fill_answer("1.3", INTERSTELLAR_BLANKS, "turtle",
                "The film's URI is `ex:film_` and its IMDb id, as Dune's is. The year is a typed literal: the value in "
                "quotes, `^^`, then its datatype; `\"2014\"` alone would be text, not a number. The last blank is the "
                "same URI as the first: that is what joins Nolan's facts to the film's. In `films.xml` the director "
                "sat inside the film; in the graph, a triple points from him to it."),
    expect("`Writing interstellar.ttl`. Then run 1.4 to check it."),
    step("1.4", "Check your triples against films.xml",
         body="`check_film()` compares the triples in your file with what `films.xml` says about the film and its "
              "director, and names any triple that is missing or different."),
    code('check_film("interstellar.ttl", "tt0816692")', label="1.4"),
    expect("`✓ interstellar.ttl: all 6 triples match films.xml`. A ✗ line names a triple to fix: fix it in 1.3, run "
           "1.3 again, then 1.4."),

    block("1.5", "1.6", "The same triples written other ways; the whole catalogue"),
    step("1.5", "Dune's triples in N-Triples and in JSON-LD",
         body="`show_as()` writes a file's triples in another format. **N-Triples** writes one triple per line, with "
              "every URI in full and no prefixes. **JSON-LD** writes them as JSON: one object for each subject, with "
              "its URI under `@id` and its class under `@type`; the `@context` says what `ex:` and `xsd:` stand for."),
    code('show_as("dune.ttl", "nt")\nprint()\nshow_as("dune.ttl", "json-ld")', label="1.5"),
    expect("Nine lines of N-Triples, one for each triple; then the same nine triples as JSON-LD, one object for each "
           "of the three subjects. A program that reads any of the three formats gets the same graph."),
    step("1.6", "Convert the whole catalogue",
         body="This cell converts every film in `films.xml` by the rules you used for Interstellar, and adds each "
              "film's actors with `ex:actedIn`. It writes `converted.ttl`, compares it with `catalogue.ttl`, which "
              "the Setup cell wrote, and prints Timothée Chalamet's triples.",
         ask="Chalamet is in two of the five films, so his name is in `films.xml` twice. How many times is it in "
             "`converted.ttl`?"),
    code(CONVERT, label="1.6"),
    answer("**Once.** The cell adds his name once for each of his films, but a graph is a **set** of triples: adding "
           "a triple that is already there changes nothing. Chalamet is one node, with one name and two `ex:actedIn` "
           "edges, one to each film. In `films.xml` he appears twice, once inside each film. In a graph, each person "
           "is one node, whatever the number of films."),
    md(r'''
### What Part 1 showed

- **A triple is one fact**: a subject, a predicate and an object. A **graph** is a set of triples: the subjects and objects are its nodes, and the predicates its edges.
- **A URI names one thing; a title does not.** Two films are called Dune. Lantern builds its URIs from IMDb ids, as the film data service does, so that the same film has the same URI in both sources (Part 2).
- **A literal is a value**: text, or a number or a date with its datatype, such as `"2021"^^xsd:integer`. A URI can be followed to more facts; a literal cannot.
- **Turtle**: `@prefix` for the start of the URIs, `a` for "is a", `;` for another fact about the same subject, `,` for another object of the same predicate, `.` at the end. To count triples, count the predicate and object pairs.
- **Turtle, N-Triples and JSON-LD** are three ways of writing the same triples.
- **Each person is one node.** A graph stores a triple once, however many times it is added.
'''),
])

SECTIONS["s1"] = {"description": "Part 1: facts as triples — Dune, written in RDF, then the whole catalogue",
                  "start": "p1-title"}


@slide_fn
def p1_title(C, O):
    body = '''
<p class="eyebrow">Part 1 · 25 min</p>
<h1>Facts as triples</h1>
<p class="lede">One film from Lantern’s catalogue, written in RDF; then the whole catalogue.</p>
''' + recap("In XML for Contracts", "films.xml held five films as a tree, and XPath read them by following the "
                                   "tree from its root.")
    return slide("p1-title", body=body, cls="opener", notes="""
Part 1 writes one film as facts, by hand, then converts the whole catalogue with a short program. Three blocks: about four minutes, six, and six. The rest is talk.""")


@slide_fn
def p1_facts(C, O):
    facts = ["Film tt1160419 is a film.", "Its title is “Dune”.", "It was released in 2021.",
             "Person nm0898288, Denis Villeneuve, directed it.", "Person nm3154303, Timothée Chalamet, acted in it."]
    body = f'''
<div class="cols">
<div class="stack grow">
<p class="label">films.xml · Dune, the first film</p>
{panel_code_at([l[2:] for l in DUNE_XML], "xml", 20)}
</div>
<div class="card" style="width:560px"><p class="label">The same entry, as facts</p>{bullets(esc(f) for f in facts)}</div>
</div>
<p class="note">Each fact has three parts: what it is about, a property, and a value or another thing. RDF writes every fact this way, as a triple.</p>'''
    return slide("p1-facts", eyebrow=P1, title="Dune as facts", body=body, notes="""
The XML says it all at once, as a tree: the film holds its director and its cast. The same entry can be said as separate facts, each about one thing. The people’s names and kinds are facts too; the slide leaves them out to keep it short. The role in the cast list, Paul Atreides, is left out for now: it is a fact about Chalamet in this film, not about Chalamet or about the film alone. Part 2 comes back to it, in 2.6’s Answer: a fact about three things gets a node of its own, a blank node.""")


@slide_fn
def p1_dunes(C, O):
    rows = [("Dune", "1984", "David Lynch", "tt0087182"), ("Dune", "2021", "Denis Villeneuve", "tt1160419")]
    assert 'id="tt1160419" title="Dune" year="2021"' in TEXT["films.xml"]
    trs = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{esc(c)}</td><td>{d}</td></tr>" for a, b, c, d in rows)
    body = ('<table class="t"><tr class="thead"><th style="width:20%">Title</th><th style="width:14%">Year</th>'
            '<th style="width:36%">Director</th><th>IMDb id</th></tr>' + trs + '</table>'
            '<p class="note">A title is a string: this one names two films. Lantern names each film with a URI built from its IMDb id. ex:film_tt1160419 is short for http://example.org/movie#film_tt1160419, and it names one film only.</p>'
            '<p class="note">The film data service builds its URIs the same way, so the same film has the same URI in both files. Part 2 joins the two files on it.</p>')
    return slide("p1-dunes", eyebrow=P1, title="Which Dune?", body=body, notes="""
Two films are called Dune: David Lynch’s of 1984 and Denis Villeneuve’s of 2021. A program that joined two sources on the title would join facts about different films. The textbook calls this “strings versus things”: a string is a name; a thing needs an identifier.

Both ids are IMDb’s. Wikidata records IMDb ids too: the 1984 film is its item Q114819, the 2021 film Q60834962. Part 5 finds Lantern’s directors on Wikidata by their IMDb ids in just this way. example.org is a domain kept for examples, so the URIs here name nothing on the real web; Part 5 looks up URIs that do.""")


@slide_fn
def p1_triple(C, O):
    cards = [("Subject", "a URI, or a blank node (a node with no URI): the thing that the fact is about. Never a literal"),
             ("Predicate", "a URI: the property"),
             ("Object", "a URI: another thing, which has facts of its own; or a literal: a value, such as text, a number or a date")]
    cards_html = "".join(f'<div class="card"><h3>{a}</h3><p class="body">{esc(b)}</p></div>' for a, b in cards)
    examples = ['ex:film_tt1160419    ex:hasTitle  "Dune" .', 'ex:person_nm0898288  ex:directed  ex:film_tt1160419 .']
    for e in examples:   # both are facts of dune.ttl
        s, p, o = e.rstrip(" .").split(None, 2)
        assert any(l.strip().startswith(p) and o in l for l in dune_lines()), e
    nodes = {"p": Node("ex:person_nm0898288", 180, 96), "f": Node("ex:film_tt1160419", 820, 96),
             "d": Node('"Dune"', 1420, 96, kind="literal")}
    edges = [("p", "f", "ex:directed"), ("f", "d", "ex:hasTitle")]
    assert drawn_triples(nodes, edges) <= graph_triples("dune.ttl")
    body = f'''
<div class="cards three">{cards_html}</div>
{draw(nodes, edges, 1664, 130, "The two triples drawn: " + alt_text(edges, nodes))}
<div class="cols">
<p class="note grow">A URI is drawn as an oval, a literal as a box. “Dune” is a literal: the path ends there. A web address in quotes, "http://…", is a literal too: text, not a link.</p>
<p class="note grow">A graph is a set of triples. Each subject and object is a node, and each predicate an edge, drawn as an arrow from subject to object.</p>
</div>'''
    return slide("p1-triple", eyebrow=P1, title="A triple: subject, predicate, object", body=body, notes="""
The difference between the two objects matters all day. A URI as an object is a link: from the director, you can follow it to the film, then to the film’s title and year. A literal is a dead end. If the data service wrote a film’s genre as the text “Science Fiction” instead of a URI, nothing could link to it: no other fact could be about that genre. The past papers ask this: why is a quoted URL a bug? Because "http://…" in quotes is text, not a link (March 2025, question 4(d)). A subject is a URI or a blank node, never a literal: the past papers’ data uses blank nodes, and 2.6’s Answer shows one.""")


@slide_fn
def p1_turtle(C, O):
    code_lines = TTL_HEAD + [""] + dune_lines()
    rows = [("@prefix ex: <…>", "ex:Film is short for http://example.org/movie#Film"),
            ("a", "is a: short for rdf:type"),
            (";", "another fact about the same subject"),
            (",", "another object for the same subject and predicate"),
            (".", "the end of this subject’s facts"),
            ('"2021"^^xsd:integer', "a literal, with its datatype")]
    notes_html = "".join(f'<div class="ans"><p class="mono filled" style="width:340px">{esc(a)}</p><p class="why">{esc(b)}</p></div>'
                         for a, b in rows)
    body = f'''
<div class="cols">
{panel_code(code_lines, lang="turtle", cls="grow")}
<div class="out" style="width:760px"><p class="label">Read it like this</p>{notes_html}</div>
</div>'''
    return slide("p1-turtle", eyebrow=P1, tags=[turn("1.1", "1.2"), run("1.1")],
                 title="Dune’s facts in Turtle", body=body, notes="""
Your turn: 1.1 and 1.2, about four minutes. 1.1 prints Dune’s entry in films.xml, then dune.ttl. Before they run 1.2, ask the next slide’s question: how many triples does dune.ttl hold? Take a few answers.

Turtle is the way of writing RDF that people read; the past papers show data in it in almost every sitting. The prefix line is the key to reading it: ex: is only a short way of writing http://example.org/movie#. The exam asks for the full URI of a prefixed name, such as schema:member: write the prefix’s URI, then the rest of the name.""")


@slide_fn
def p1_count(C, O):
    out = O["1.2"]
    assert out.endswith(f"{N_DUNE} triples"), out
    body = f'''
<div class="cols">
{panel_code(TTL_HEAD + [""] + dune_lines(), lang="turtle", cls="grow")}
<div class="stack" style="width:860px">
{panel_out(out, cls="fragment", label="Output · triples(\"dune.ttl\")")}
<p class="note fragment">Three about each subject. After the subject, each <code>;</code> starts another triple, and <code>.</code> ends them. The line <code>a ex:Film</code> is a triple too. A <code>,</code> adds another object: <code>ex:directed ex:film_A , ex:film_B</code> is two triples.</p>
</div>
</div>'''
    return slide("p1-count", eyebrow=P1, tags=[run("1.2"), ASK], title="How many triples does dune.ttl hold?",
                 body=body, notes="""
Ask for a number before you show the output. Common answers are 3 (one per subject) and 6 (forgetting the a lines). The output lists the nine triples, one per line, with the subject written out each time: that is what Turtle’s ; saves you from writing.

The past papers ask this in almost every sitting, often with , as well: ex:directed ex:film_A , ex:film_B is two triples with the same subject and predicate. The 1.2 Answer in the notebook has a second count to try, with commas: Nolan’s entry in catalogue.ttl, five triples.""")


def graph_triples(name):
    """A Turtle file's triples as the drawings write them: prefixed names, a for rdf:type, literals in Turtle."""
    from rdflib import RDF
    g = graph(name)
    g.bind("ex", EX)
    return {tuple("a" if x == RDF.type else x.n3(g.namespace_manager) for x in t) for t in g}


def drawn_triples(nodes, edges):
    return {(nodes[a].text, pred, nodes[b].text) for a, b, pred, *_ in edges}


DUNE_NODES = {
    "director": Node("ex:Director", 250, 40), "film_class": Node("ex:Film", 832, 40), "actor": Node("ex:Actor", 1414, 40),
    "v": Node("ex:person_nm0898288", 250, 265), "f": Node("ex:film_tt1160419", 832, 265),
    "c": Node("ex:person_nm3154303", 1414, 265),
    "vn": Node('"Denis Villeneuve"', 250, 490, kind="literal"), "t": Node('"Dune"', 640, 490, kind="literal"),
    "y": Node('"2021"^^xsd:integer', 1024, 490, kind="literal"),
    "cn": Node('"Timothée Chalamet"', 1414, 490, kind="literal"),
}
DUNE_EDGES = [("v", "director", "a"), ("v", "f", "ex:directed"), ("v", "vn", "ex:hasName"),
              ("f", "film_class", "a"), ("f", "t", "ex:hasTitle", {"side": "left", "t": 0.55}),
              ("f", "y", "ex:releaseYear", {"side": "right", "t": 0.55}),
              ("c", "actor", "a"), ("c", "f", "ex:actedIn"), ("c", "cn", "ex:hasName")]


@slide_fn
def p1_graph(C, O):
    assert drawn_triples(DUNE_NODES, DUNE_EDGES) == graph_triples("dune.ttl"), "the drawing is not dune.ttl"
    body = f'''
{draw(DUNE_NODES, DUNE_EDGES, 1664, 530, "Dune’s nine triples drawn as a graph: " + alt_text(DUNE_EDGES, DUNE_NODES))}
<p class="note">Three subjects, nine edges. The film is one node, and both people point to it. a is an edge too: it points to a class, which is a node.</p>'''
    return slide("p1-graph", eyebrow=P1, title="Dune’s nine triples, drawn as a graph", body=body, notes="""
The same nine triples as dune.ttl, drawn: each subject and object is a node, each triple an arrow from its subject to its object, labelled with the predicate. Ovals are URIs, grey boxes are literals. The film is one node in the middle; the director and the actor each have an arrow to it. The three classes at the top are nodes too: a, short for rdf:type, is an edge like any other.

Point out what the tree of films.xml could not show: the arrows go from the people to the film, not from the film down to its cast. A second film by Villeneuve would be one more node with one more arrow from the same person.""")


@slide_fn
def p1_write(C, O):
    assert all(p in filled(C, "1.3") for p in INTERSTELLAR_PIECES)
    body = f'''
<div class="cols">
{panel_code(C["1.3"].split(chr(10)), lang="turtle", cls="grow")}
<div class="stack" style="width:780px">
{panel_answer([("ex:film_tt0816692", "ex:film_ and the film’s IMDb id, as for Dune"),
               ('"2014"^^xsd:integer', "a year is an integer: the value, then its datatype"),
               ("ex:film_tt0816692", "the same URI again: it joins Nolan’s facts to the film’s")], cls="fragment")}
{panel_out(O["1.4"], cls="fragment", label="Output · 1.4")}
</div>
</div>'''
    return slide("p1-write", eyebrow=P1, tags=[turn("1.3", "1.4"), FILL], title="Write Interstellar’s facts",
                 body=body, notes="""
Your turn: 1.3 and 1.4, about six minutes. The step gives Interstellar’s ids and year, and the rules; the blanks are the film’s URI, the year, and the film that Nolan directed. 1.4 checks the file against films.xml and names any triple that is missing or different.

The common mistake is the year written "2014", without its datatype: 1.4 reports it as a triple that is not in films.xml, because text and a number are different values. The last blank is the point of the step: the same URI as the first, which is what joins the director to the film.""")


def _json_node(text, node_id):
    """The lines of one node in the JSON-LD that 1.5 printed: from its { to its }, dedented."""
    lines = text.split("\n")
    at = next(i for i, l in enumerate(lines) if f'"@id": "{node_id}"' in l)
    start = max(i for i in range(at) if lines[i].strip() == "{")
    indent = len(lines[start]) - len(lines[start].lstrip())
    end = next(i for i in range(at, len(lines)) if lines[i].strip().startswith("}") and
               len(lines[i]) - len(lines[i].lstrip()) == indent)
    node = [l[indent:] for l in lines[start:end + 1]]
    return node[:-1] + [node[-1].rstrip(",")]       # the node alone: without the comma that follows it in the list


@slide_fn
def p1_formats(C, O):
    out = O["1.5"]
    nt, jsonld = out.split("\n\n", 1)
    nt_film = [l for l in nt.split("\n") if l.startswith("<http://example.org/movie#film_tt1160419>")]
    assert len(nt_film) == 3 and len(nt.split("\n")) == N_DUNE, nt
    node = _json_node(jsonld, "ex:film_tt1160419")
    json.loads("\n".join(node).rstrip(","))
    nt_html = "<br>".join(esc(l) for l in nt_film)
    body = f'''
<div class="cols">
<div class="stack grow"><p class="label">Turtle · dune.ttl</p>{panel_code(dune_lines()[:3], lang="turtle")}</div>
<div class="stack grow"><p class="label">JSON-LD · 1.5</p>{panel_code(node, lang="json")}</div>
</div>
<div class="out"><p class="label">N-Triples · 1.5 · the film’s three lines of nine</p><p class="mono" style="font-size:20px">{nt_html}</p></div>
<p class="note">The film’s three triples, written three ways. A program reads any of them into the same graph.</p>'''
    return slide("p1-formats", eyebrow=P1, tags=[turn("1.5", "1.6"), run("1.5")],
                 title="The same triples, written three ways", body=body, notes="""
Your turn: 1.5 and 1.6, about six minutes. Before 1.6, ask the question on the next slide.

N-Triples is the plainest: one triple per line, every URI in full between < and >, a . at the end; it is easy for programs to write and to split. JSON-LD is JSON: each subject is an object, with its URI under @id and its class under @type, and the @context says what ex: stands for. Web pages carry RDF this way; Part 5 writes Lantern’s programme as JSON-LD. A third format, RDF/XML, writes triples as XML; the past papers ask for another serialisation than the one shown, and any of these is an answer.""")


CHALAMET_NODES = {"n": Node('"Timothée Chalamet"', 170, 75, kind="literal"), "c": Node(CHALAMET, 700, 75),
                  "d": Node("ex:film_tt1160419", 1400, 30), "i": Node("ex:film_tt0816692", 1400, 120)}
CHALAMET_EDGES = [("c", "n", "ex:hasName"), ("c", "d", "ex:actedIn", {"side": "above"}),
                  ("c", "i", "ex:actedIn", {"side": "below"})]


@slide_fn
def p1_catalogue(C, O):
    loop = [l[4:] for l in C["1.6"].split("\n") if "for actor in" in l or l.startswith("        ")]
    assert len(loop) == 5 and loop[0].startswith("for actor in"), loop
    out = O["1.6"]
    assert out.startswith(f"converted.ttl: {N_CATALOGUE} triples, the same as catalogue.ttl"), out
    assert drawn_triples(CHALAMET_NODES, CHALAMET_EDGES) <= graph_triples("catalogue.ttl"), "the drawing is not in catalogue.ttl"
    assert out.count("ex:hasName") == 1 and out.count("ex:actedIn") == 2, out
    body = f'''
<div class="cols">
<div class="stack grow">
<p class="label">1.6 · the loop over each film’s actors</p>
{panel_code(loop, lang="py")}
</div>
<div class="stack" style="width:760px">
{panel_out(out, cls="fragment", label="Output · 1.6")}
<p class="note fragment">Once: adding a triple that is already there changes nothing. Chalamet is one node, with two edges.</p>
</div>
</div>
{draw(CHALAMET_NODES, CHALAMET_EDGES, 1664, 150, "Chalamet’s node: " + alt_text(CHALAMET_EDGES, CHALAMET_NODES), cls="fragment")}'''
    return slide("p1-catalogue", eyebrow=P1, tags=[run("1.6"), ASK],
                 title="Chalamet is in two films. How many times is his name stored?", body=body, notes=f"""
Ask first: for each of his two films, the loop adds Chalamet’s name again. Most say twice, as in films.xml, where he appears inside each of his two films. The graph stores his name once: a graph is a set, so the second copy of the same triple changes nothing. Chalamet is one node, with one name and two ex:actedIn edges. This is what XML for Contracts promised: in a graph, each person is one node, whatever the number of films.

The cell also checks its work: converted.ttl has the same {N_CATALOGUE} triples as catalogue.ttl, the file that Part 2 reads. 1.3’s rules, run on all five films, give the catalogue.""")
