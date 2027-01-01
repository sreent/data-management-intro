"""Knowledge Graphs code-along, Part 2 — One graph from two sources, and the vocabulary they share."""
from rdflib import RDFS, OWL, XSD, Graph, BNode

from kit import (CELLS, SECTIONS, slide_fn, md, code, block, step, expect, answer, blank_code, fill_answer,
                 filled, panel_code, panel_answer, panel_out, recap, turn, run, ASK, FILL, slide, esc)
from kg_data import (TEXT, lines_of, EX, CATALOGUE, SOURCE_B, VOCAB, MERGED, FILMS_B, NOT_SCREENED,
                     N_GENRES, N_AWARDS, N_CLASSES, N_PROPERTIES)
from kg_helpers import run_helpers
from kg_draw import Node, draw, alt_text, legend
from kg_opening import bullets

P2 = "Part 2 · One graph from two sources"
N_CAT, N_B, N_MERGED, N_VOCAB = len(CATALOGUE), len(SOURCE_B), len(MERGED), len(VOCAB)
assert N_MERGED == N_CAT + N_B, "no triple is in both files"

MERGE = '''
# Parse both files into one Graph
merged = Graph()
merged.parse("catalogue.ttl")
merged.parse("source_b.ttl")
print(len(merged), "triples")
print()
triples(merged, subject=EX.film_tt1160419)
'''
DARK = 'triples(merged, subject=EX.film_tt0468569)'
CARD = '''
triples("movie_ontology.ttl", subject=EX.hasGenre)
print()
triples("movie_ontology.ttl", subject=EX.Director)
'''
BY_HAND = '''
# rdfs:domain: every subject of the property is
# in the domain's class. What does that add for
# The Dark Knight?
by_hand = (EX.film_tt0468569, RDF.type, EX.Film)
check_by_hand(by_hand, merged)
'''
BY_HAND_PIECES = ["film_tt0468569", "Film"]
BY_HAND_BLANKS = BY_HAND.replace("EX.film_tt0468569", "EX.___").replace("EX.Film", "EX.___")
INFER = "infer(merged)"
MUST = '''
# The rules: movie_ontology.ttl, and one more triple, from OWL
rules = Graph().parse("movie_ontology.ttl")
rules.add((EX.directed, OWL.inverseOf, EX.directedBy))

# The data: one fact
fact = Graph()
fact.add((EX.person_nm0898288, EX.directed, EX.film_tt1160419))

# Which of these MUST be true?
must_be_true(fact, rules, """
ex:person_nm0898288  a  ex:Film .
ex:film_tt1160419  a  ex:Person .
ex:film_tt1160419  a  ex:Film .
ex:film_tt1160419  ex:directedBy  ex:person_nm0898288 .
ex:film_tt1160418  a  ex:Film .
""")
'''
# The five statements as the slide lists them, and the two that MUST be true (iii, iv)
STATEMENTS = ["ex:person_nm0898288 a ex:Film", "ex:film_tt1160419 a ex:Person", "ex:film_tt1160419 a ex:Film",
              "ex:film_tt1160419 ex:directedBy ex:person_nm0898288", "ex:film_tt1160418 a ex:Film"]
assert sum(a != b for a, b in zip("tt1160418", "tt1160419")) == 1, "v's URI is one character off Dune's"
# A fact about three things gets a node of its own, as the past papers' data does: here a blank node (2.6's Answer)
AWARD_NODE = """ex:person_nm0614165  ex:won  [
    ex:award    ex:award_bestactor ;
    ex:forFilm  ex:film_tt15398776
] ."""
ROLE_NODE = 'ex:person_nm3154303  ex:played  [ ex:character "Paul Atreides" ; ex:inFilm ex:film_tt1160419 ] .'
for ttl in (AWARD_NODE, ROLE_NODE):
    _g = Graph().parse(data="@prefix ex: <http://example.org/movie#> .\n" + ttl, format="turtle")
    assert len(_g) == 3 and len({o for o in _g.objects() if isinstance(o, BNode)}) == 1, ttl
assert (EX.person_nm0614165, EX.actedIn, EX.film_tt15398776) in CATALOGUE, "Murphy is in Oppenheimer"
assert '<actor id="nm3154303" name="Timothée Chalamet" role="Paul Atreides"/>' in TEXT["films.xml"]
assert TEXT["films.xml"].split("Paul Atreides")[0].rsplit("<film ", 1)[1].startswith('id="tt1160419"'), \
    "Paul Atreides is Chalamet's role in Dune"
MURPHY = '''
# One more triple: Cillian Murphy won the Academy Award for Best Actor
extra = Graph()
extra.add((EX.person_nm0614165, EX.wonAward, EX.award_bestactor))
infer(merged + extra, subject=EX.person_nm0614165)
'''
# How many triples the rules add to the merged graph, from the helpers themselves
N_NEW = int(run_helpers(TEXT, MERGE + "\n" + INFER).split("\n")[-1].split()[0])
# The vocabulary's triples that the slides quote
RULE_TRIPLES = [("ex:Director rdfs:subClassOf ex:Person", (EX.Director, RDFS.subClassOf, EX.Person)),
                ("ex:wonAward rdfs:domain ex:Film", (EX.wonAward, RDFS.domain, EX.Film)),
                ("ex:wonAward rdfs:range ex:Award", (EX.wonAward, RDFS.range, EX.Award)),
                ("ex:hasTitle rdfs:range xsd:string", (EX.hasTitle, RDFS.range, XSD.string))]
assert all(t in VOCAB for _, t in RULE_TRIPLES)

CELLS.extend([
    md(rf'''
---

## Part 2 — One graph from two sources, and the vocabulary they share (~35 min)

The film data service sends Lantern `source_b.ttl`: {N_B} triples, with {N_GENRES} genres, the genres of {len(FILMS_B)} films, and {N_AWARDS} awards. It builds its URIs from IMDb ids, as Lantern's catalogue does. So joining the two files needs no key and no mapping: parse both into one graph, and the same URI is the same node. Then this part reads `movie_ontology.ttl`, the vocabulary that the two files take their classes and properties from, and runs the rules it gives. A vocabulary like this is also called an **ontology**: today the two words mean the same thing.

| In the vocabulary | Written as | It says |
|---|---|---|
| a class | `ex:Film a owl:Class` | a kind of thing |
| a subclass | `ex:Director rdfs:subClassOf ex:Person` | every member of the first class is in the second: every director is a person |
| a property | `ex:directed a owl:ObjectProperty` | a link to a thing; an `owl:DatatypeProperty` is a link to a value |
| its domain | `ex:directed rdfs:domain ex:Person` | the class of the property's subjects: whoever directed a film is a person |
| its range | `ex:directed rdfs:range ex:Film` | the class of its objects, or the datatype of its values: what was directed is a film |

The file declares its classes and properties with words from OWL, the Web Ontology Language (`owl:Class`, `owl:ObjectProperty`). The rules used here are those of RDF Schema (**RDFS**): one for `rdfs:subClassOf`, one for `rdfs:domain` and one for `rdfs:range`.
'''),
    block("2.1", "2.2", "Both files parsed into one graph"),
    step("2.1", "Merge the catalogue and the data service's file",
         body="Parsing a second file into the same `Graph` adds its triples to those already there. The cell prints "
              "how many triples the merged graph holds, then Dune's triples."),
    code(MERGE, label="2.1"),
    expect(f"`{N_MERGED} triples`: {N_CAT} from the catalogue and {N_B} from the data service, as no triple is in "
           "both files. Then Dune's six triples: `a`, `ex:hasTitle` and `ex:releaseYear` from the catalogue, and three "
           "`ex:hasGenre` from the data service, all on one node."),
    step("2.2", "A film that Lantern does not screen",
         body=f"`source_b.ttl` gives genres for {len(FILMS_B)} films. Two of them are not in Lantern's catalogue: "
              "`tt0468569`, The Dark Knight, and `tt4925292`, Lady Bird.",
         ask="What does the merged graph know about The Dark Knight?"),
    code(DARK, label="2.2"),
    answer("**Only its three genres.** It has no title, and no triple says that it is a film: the catalogue does not "
           "have it, and the data service's file gives only its genres. A node is whatever the triples say about it. "
           "A merge brings in everything that each file holds, including films that Lantern does not screen."),

    block("2.3", "2.4", "The vocabulary both files use"),
    step("2.3", "Two entries of the vocabulary",
         body=f"`movie_ontology.ttl` has {N_VOCAB} triples, about {N_CLASSES} classes and {N_PROPERTIES} properties. "
              "`triples()` prints its entry for the property `ex:hasGenre`, and its entry for the class "
              "`ex:Director`."),
    code(CARD, label="2.3"),
    expect("Three triples about `ex:hasGenre`: it is an `owl:ObjectProperty`, its domain is `ex:Film` and its range "
           "is `ex:Genre`. Then two about `ex:Director`: it is an `owl:Class`, and a subclass of `ex:Person`."),
    step("2.4", "The domain rule, by hand",
         body="The rule for `rdfs:domain`: if a property's domain is a class, the subject of every triple with that "
              "property is in that class. Write the triple that this rule adds for The Dark Knight, as a Python "
              "triple like those of 1.6. You need The Dark Knight's genres, from 2.2, and the domain of "
              "`ex:hasGenre`, from 2.3. `check_by_hand()` says whether the rules add your triple.",
         task="the node that the rule gives a class to, and the class."),
    blank_code(BY_HAND_BLANKS, label="2.4", answers=BY_HAND_PIECES, done=BY_HAND),
    fill_answer("2.4", BY_HAND_BLANKS, "py",
                "The Dark Knight, `ex:film_tt0468569`, is the subject of its three `ex:hasGenre` triples, and the "
                "domain of `ex:hasGenre` is `ex:Film`. So the rule adds `ex:film_tt0468569 a ex:Film`. A genre is the "
                "object of those triples: the rule for `rdfs:range` is the one that gives the object a class, "
                "`ex:Genre`."),
    expect("A ✓ line with your triple, and the vocabulary's triple that adds it. A ✗ line says what to change."),

    block("2.5", "2.6", "What the rules add, and what they do not check"),
    step("2.5", "Run the rules on the merged graph",
         body="`infer()` applies the vocabulary's three rules to a graph until they add nothing more, and prints each "
              "new triple with the vocabulary's triple that adds it. It does not change `merged`."),
    code(INFER, label="2.5"),
    expect(f"`{N_NEW} new triples`: two films and six persons. Your triple from 2.4 is one of them."),
    step("2.6", "One more triple: Murphy's award",
         body="At the 2024 Academy Awards, the award for Best Actor went to Cillian Murphy, for Oppenheimer. Suppose "
              "the data service adds this as `ex:person_nm0614165 ex:wonAward ex:award_bestactor`. The cell adds it "
              "to a copy of the merged graph, and prints what the rules then add about Murphy.",
         ask="The domain of `ex:wonAward` is `ex:Film`. What do the rules do with a triple that says a person won "
             "an award?"),
    code(MURPHY, label="2.6"),
    answer("**They make Murphy a film**: `ex:person_nm0614165 a ex:Film`, from the domain of `ex:wonAward`, next to "
           "`a ex:Person`, from the subclass rule. Nothing reports a problem. A domain is a rule for adding facts, not "
           "a check: whatever is the subject of an `ex:wonAward` triple is put in `ex:Film`. RDF assumes an **open "
           "world**: a fact that is not in the graph is not false; it may just be missing. Nothing in the graph says "
           "that a person is not a film, so there is no clash to find. OWL can say it, with "
           "`ex:Person owl:disjointWith ex:Film`, and an OWL reasoner would then report that the graph contradicts "
           "itself. To reject data as it arrives, as the e-invoicing network's XSD rejected Kopi Tech's invoice in XML "
           "for Contracts, RDF has **SHACL**, a standard for checking a graph against shapes: rules that the data "
           "must meet.\n\n"
           "So how would data record that Murphy won Best Actor, for Oppenheimer? That is a fact about three things: "
           "the person, the award and the film. One triple links only two, which is why the data service records its "
           "awards on the film. The usual way is a node for the win itself, often a **blank node**: a node with no "
           "URI, written `[ … ]` in Turtle.\n\n```turtle\n" + AWARD_NODE + "\n```\n\n"
           "That is three triples: the blank node is the object of the first, and the subject of the other two. "
           "`ex:won`, `ex:award` and `ex:forFilm` are not in `movie_ontology.ttl`: a vocabulary would have to add "
           "them. The role that `dune.ttl` left out in 1.1 is the same kind of fact, and takes the same shape: `"
           + ROLE_NODE + "`"),
    block("2.7", "2.7", "What MUST be true"),
    step("2.7", "Which of these MUST be true?",
         body="A question that the past papers ask, on Lantern's data. The rules come from `movie_ontology.ttl`: "
              "there, `ex:directed` has the domain `ex:Person` and the range `ex:Film`. One more rule comes from OWL: "
              "`ex:directed owl:inverseOf ex:directedBy` says that `ex:directedBy` is the same link the other way "
              "round. The data is one fact: Villeneuve directed Dune. `must_be_true()` says, for each statement, "
              "whether the data or a rule makes it true.",
         ask="Which of the five statements in the cell MUST be true?"),
    code(MUST, label="2.7"),
    answer("**iii and iv.** iii: the range of `ex:directed` is `ex:Film`, so the object of the fact, Dune's node, "
           "is a film. iv: `owl:inverseOf` adds the same link the other way round: Dune `ex:directedBy` Villeneuve. "
           "i and ii swap the domain and the range: the domain gives a class to the subject (Villeneuve is an "
           "`ex:Person`), and the range gives a class to the object. v names `ex:film_tt1160418`: one character "
           "differs from Dune's URI, so it is another node, and nothing is said about it. A ✗ does not mean false: "
           "in an open world, the graph just does not say it.\n\n"
           "The April 2021 mock asks this question, question 1(h), with the Music Ontology: `mo:listened` has the "
           "domain `foaf:Agent`, the range `mo:Performance` and the inverse `mo:listener`."),
    md(r'''
### What Part 2 showed

- **A merge is the union of the triples.** Parse two files into one graph, and the same URI is the same node: Dune's facts from both sources meet, with no join written and no shared schema.
- **A merge brings in all that each file holds**, such as two films that Lantern does not screen, known only by their genres.
- **A vocabulary (an ontology) names the classes and properties**, and says how they relate: `rdfs:subClassOf`, `rdfs:domain`, `rdfs:range`.
- **Its rules add facts**: every member of a subclass is in the class above it; the subject of a property is in its domain, and its object in its range.
- **A statement MUST be true** only if the data says it or a rule adds it. The domain gives a class to a triple's subject, the range to its object, and `owl:inverseOf` adds the same link the other way round. A URI with one character changed is another node.
- **They do not check facts.** A person who won an award became a film, and no error was shown. In an open world, a fact that is missing is not false. To reject data, a vocabulary needs OWL's stronger words, such as `owl:disjointWith`, or a check: a SHACL shape, or a query.
'''),
])

SECTIONS["s2"] = {"description": "Part 2: one graph from two sources, and the vocabulary they share",
                  "start": "p2-title"}


@slide_fn
def p2_title(C, O):
    body = '''
<p class="eyebrow">Part 2 · 35 min</p>
<h1>One graph from two sources</h1>
<p class="lede">Lantern’s catalogue and the film data service’s file in one graph; then the vocabulary they share, and what its rules add.</p>
''' + recap("In Part 1", f"Lantern’s catalogue became {N_CAT} triples, and each person one node: Chalamet, in two "
                         "films, has one name and two edges.")
    return slide("p2-title", body=body, cls="opener", notes="""
Part 2 joins the data service’s file to the catalogue, then reads the vocabulary that both files use and runs its rules. Four blocks: about five minutes, six, five and six. The rest is talk.""")


@slide_fn
def p2_service(C, O):
    dune = [l for l in lines_of("source_b.ttl") if l.startswith("ex:film_tt1160419")]
    wins = [l for l in lines_of("source_b.ttl") if "ex:wonAward" in l]
    assert len(dune) == 3 and len(wins) == N_AWARDS, (dune, wins)
    facts = [f"{N_B} triples: {N_GENRES} genres, the genres of {len(FILMS_B)} films, {N_AWARDS} awards, and the "
             "film that won them",
             "the same URIs as Lantern’s catalogue: ex:film_tt1160419 is Dune in both files",
             f"{len(NOT_SCREENED)} of the {len(FILMS_B)} films are not in Lantern’s season",
             "no triple that is also in the catalogue"]
    body = f'''
<div class="cols">
<div class="stack grow">
<p class="label">source_b.ttl · Dune’s genres, and the awards</p>
{panel_code(dune + [""] + wins, lang="turtle")}
</div>
<div class="card" style="width:600px"><p class="label">What the file holds</p>{bullets(esc(f) for f in facts)}</div>
</div>
<p class="note">The catalogue says what each film is and who made it. The data service says its genres and its awards.</p>'''
    return slide("p2-service", eyebrow=P2, title="What the film data service sends", body=body, notes="""
The data service’s file is source_b.ttl, the same file as the lab in the folder “SPARQL for Graph Querying”. It writes one triple per line. It gives genres for seven films: Lantern’s five, and two more, The Dark Knight and Lady Bird. Its three awards are Oppenheimer’s, from the 2024 Academy Awards: Best Picture, Best Director and Best Actor (Wikidata lists all three, checked 2027-01-01). Two of them went to people, Nolan and Murphy, not to the film: step 2.6 comes back to that.

The files share no triple: the catalogue says what each film is and who made it, and the service says its genres and its awards. What they share is the names: ex:film_tt1160419 is Dune in both.""")


@slide_fn
def p2_merge(C, O):
    out = O["2.1"]
    assert out.startswith(f"{N_MERGED} triples\n\n") and out.endswith("6 triples"), out
    assert out.count("ex:hasGenre") == 3, out
    body = f'''
<div class="cols">
{panel_code(C["2.1"].split(chr(10)), lang="py", cls="grow")}
<div class="stack" style="width:860px">
{panel_out(out, label="Output · 2.1")}
</div>
</div>
<p class="note">{N_MERGED} = {N_CAT} + {N_B}: no triple is in both files. Dune’s a, hasTitle and releaseYear come from the catalogue, and its three genres from the data service: one node, and no join written.</p>'''
    return slide("p2-merge", eyebrow=P2, tags=[turn("2.1", "2.2"), run("2.1")],
                 title="Both files parsed into one graph", body=body, notes="""
Your turn: 2.1 and 2.2, about five minutes. Before they run 2.2, ask the question on the next slide.

With tables or XML, joining two sources means writing a join on a key, or mapping one schema to the other. Here the cell parses both files into one Graph and stops. The graph holds the sum of the two, as no triple is in both files, and Dune’s node now has six triples, three from each file. The same URI is the same node, so the facts meet without a join. That is why Part 1 built its URIs from IMDb ids, as the data service does. Had the service used names of its own, the two Dunes would be two nodes, and some triple would have to say that they are the same thing: owl:sameAs is OWL’s word for it.""")


def _triples_of(g):
    """A graph's triples as the drawings write them: prefixed names, a for rdf:type, literals in Turtle."""
    from rdflib import RDF
    g.bind("ex", EX)
    return {tuple("a" if x == RDF.type else x.n3(g.namespace_manager) for x in t) for t in g}


MERGE_NODES = {"f": Node("ex:film_tt1160419", 832, 220),
               "cls": Node("ex:Film", 250, 40), "t": Node('"Dune"', 250, 220, kind="literal"),
               "y": Node('"2021"^^xsd:integer', 250, 400, kind="literal"),
               "g1": Node("ex:genre_action", 1414, 40), "g2": Node("ex:genre_drama", 1414, 220),
               "g3": Node("ex:genre_scifi", 1414, 400)}
MERGE_EDGES = [("f", "cls", "a"), ("f", "t", "ex:hasTitle"), ("f", "y", "ex:releaseYear", {"side": "below"}),
               ("f", "g1", "ex:hasGenre", {"style": "b"}), ("f", "g2", "ex:hasGenre", {"style": "b"}),
               ("f", "g3", "ex:hasGenre", {"style": "b", "side": "below"})]


@slide_fn
def p2_graph(C, O):
    drawn = {(MERGE_NODES[a].text, p, MERGE_NODES[b].text) for a, b, p, *_ in MERGE_EDGES}
    assert drawn == {t for t in _triples_of(MERGED) if t[0] == "ex:film_tt1160419"}, drawn
    assert {t for t in drawn if t[1] == "ex:hasGenre"} <= _triples_of(SOURCE_B)
    body = f'''
{draw(MERGE_NODES, MERGE_EDGES, 1664, 440, "Dune’s node in the merged graph: " + alt_text(MERGE_EDGES, MERGE_NODES))}
{legend([("", "from catalogue.ttl"), ("b", "from source_b.ttl")])}
<p class="note">One node: the catalogue’s three edges on the left, the data service’s three on the right. The same URI in both files made them one node.</p>'''
    return slide("p2-graph", eyebrow=P2, title="Dune’s node, with edges from both files", body=body, notes="""
If you are behind, skip this slide: 2.1’s output, on the slide before, says the same.

The six triples that 2.1 printed about Dune, drawn: on the left the three from Lantern’s catalogue, on the right the three from the data service. Nobody wrote a join: parsing both files into one graph put the six edges on one node, because both files name the film ex:film_tt1160419.

Had the data service named the film with a URI of its own, this would be two nodes, one with each set of edges, and nothing in the graph would say they are the same film.""")


@slide_fn
def p2_darkknight(C, O):
    out = O["2.2"]
    assert out.count("ex:hasGenre") == 3 and out.endswith("3 triples"), out
    assert "ex:hasTitle" not in out and "ex:Film" not in out, out
    body = f'''
<div class="cols">
<div class="stack grow">
{panel_code(C["2.2"].split(chr(10)), lang="py")}
<p class="note">tt0468569 is The Dark Knight: one of the seven films in source_b.ttl, and not in Lantern’s catalogue.</p>
</div>
<div class="stack" style="width:780px">
{panel_out(out, cls="fragment", label="Output · 2.2")}
<p class="note fragment">Only its genres. No title, and no triple says that it is a film: a node is whatever the triples say about it.</p>
</div>
</div>'''
    return slide("p2-darkknight", eyebrow=P2, tags=[run("2.2"), ASK],
                 title="What does the merged graph know about The Dark Knight?", body=body, notes="""
Ask first. Many say that it knows the film’s title, or at least that it is a film. It knows neither: only its three genres, because the catalogue does not have the film, and the data service’s file gives only its genres. A node is whatever the triples say about it.

tt0468569 is The Dark Knight (2008), directed by Christopher Nolan, and tt4925292 is Lady Bird (2017), directed by Greta Gerwig; the merged graph knows neither fact. The next block asks what the vocabulary can add.""")


@slide_fn
def p2_vocab(C, O):
    why = {"ex:Director rdfs:subClassOf ex:Person": "every director is a person: Nolan, a director, is a person",
           "ex:wonAward rdfs:domain ex:Film": "the subject of every ex:wonAward triple is a film",
           "ex:wonAward rdfs:range ex:Award": "the object of every ex:wonAward triple is an award",
           "ex:hasTitle rdfs:range xsd:string": "for a value, the range is its datatype: a title is a string"}
    width = max(len(a) for a, _ in RULE_TRIPLES) * 14.4 + 8
    rows = "".join(f'<div class="ans"><p class="mono filled" style="width:{width:.0f}px">{esc(a)}</p>'
                   f'<p class="why">{esc(why[a])}</p></div>' for a, _ in RULE_TRIPLES)
    body = f'''
<p class="note">movie_ontology.ttl is an ontology, or vocabulary: in {N_VOCAB} triples, it names {N_CLASSES} classes and {N_PROPERTIES} properties, and says how they relate. Each file uses some of them. Three kinds of triple in it carry rules:</p>
<div class="out"><p class="label">A triple of the vocabulary · what a program may add from it</p>{rows}</div>
<p class="note">A program that knows the rules can add facts that no file states. The file declares its classes and properties with terms from OWL, the Web Ontology Language (owl:Class, owl:ObjectProperty); the three rules are RDF Schema’s (RDFS).</p>'''
    return slide("p2-vocab", eyebrow=P2, title="An ontology: the vocabulary both files use", body=body, notes="""
An ontology names the classes and properties of a domain, and says how they relate; today “vocabulary” means the same. movie_ontology.ttl is the ontology that both files take their terms from: the textbook’s, for its movie graph, in Chapter 8. Each file uses some of its terms: the catalogue its films, people and their links, the data service its genres and awards; ex:hasName is in both, and two properties, ex:runtime and ex:sequelOf, are in neither. Most of it declares the classes and the properties. Three kinds of its triples carry rules. A subclass: every director is a person. A domain: whatever has the property is in the domain’s class. A range: whatever the property points to is in the range’s class; for a value, the range names its datatype.

The file declares things with OWL’s words: owl:Class, owl:ObjectProperty for a link to a thing, owl:DatatypeProperty for a link to a value. The rules are RDF Schema’s. The past papers ask what an ontology is for (September 2023, question 1(d): the role of an ontology extract) and what can be inferred from a few triples (the April 2021 mock’s question 1(h), which 2.7 asks on Lantern’s data). The topic analysis finds ontologies in 6 of the 10 sittings, with FOAF, Dublin Core, schema.org and OWL.""")


@slide_fn
def p2_card(C, O):
    out = O["2.3"]
    for piece in ("ex:hasGenre  rdfs:domain  ex:Film", "ex:hasGenre  rdfs:range   ex:Genre",
                  "ex:Director  rdfs:subClassOf  ex:Person"):
        assert piece in out, (piece, out)
    body = f'''
<div class="cols">
{panel_code(C["2.3"].split(chr(10)), lang="py", cls="grow")}
<div class="stack" style="width:740px">
{panel_out(out, label="Output · 2.3")}
</div>
</div>
<div class="cols">
<p class="note grow">owl:ObjectProperty: a link to a thing, which has a URI. ex:hasTitle, a link to a value, is an owl:DatatypeProperty.</p>
<p class="note grow">rdfs:domain is the class of the property’s subjects; rdfs:range is the class of its objects.</p>
</div>'''
    return slide("p2-card", eyebrow=P2, tags=[turn("2.3", "2.4"), run("2.3")],
                 title="Two entries of the vocabulary", body=body, notes="""
Your turn: 2.3 and 2.4, about six minutes. 2.3 prints two entries of the vocabulary. 2.4 is a fill-in: the triple that the domain of ex:hasGenre adds for The Dark Knight. The common mistakes are to give the class to the genre, which is the object, or to give the film the range, ex:Genre; check_by_hand says what each would need.""")


@slide_fn
def p2_byhand(C, O):
    out = O["2.4"]
    assert out.startswith("✓ ex:film_tt0468569  a  ex:Film") and "ex:hasGenre rdfs:domain ex:Film" in out, out
    assert "EX.film_tt0468569, RDF.type, EX.Film" in filled(C, "2.4")
    body = f'''
<div class="cols">
{panel_code(C["2.4"].split(chr(10)), lang="py", cls="grow")}
<div class="stack" style="width:780px">
{panel_answer([("film_tt0468569", "The Dark Knight: the subject of its ex:hasGenre triples"),
               ("Film", "the domain of ex:hasGenre. Its range, ex:Genre, is the class for the object")], cls="fragment")}
{panel_out(out, cls="fragment", label="Output · 2.4")}
</div>
</div>'''
    return slide("p2-byhand", eyebrow=P2, tags=[run("2.4"), FILL], title="The domain rule, by hand",
                 body=body, notes="""
The blanks are the node and the class. The Dark Knight is the subject of its ex:hasGenre triples, and the domain of ex:hasGenre is ex:Film: so the film is a film. It sounds obvious, but no file said it. The range rule works on the object: each genre is an ex:Genre, which source_b.ttl says already.""")


@slide_fn
def p2_infer(C, O):
    out = O["2.5"]
    assert out.endswith(f"{N_NEW} new triples"), out
    assert out.count("a  ex:Film") == len(NOT_SCREENED) and out.count("a  ex:Person") == N_NEW - len(NOT_SCREENED), out
    body = f'''
<div class="cols">
{panel_code(C["2.5"].split(chr(10)), lang="py")}
<p class="note grow">The three rules, run on the merged graph until they add nothing more. Each line: a new triple, then the vocabulary’s triple that adds it.</p>
</div>
{panel_out(out, label="Output · 2.5")}
<p class="note">Two films, The Dark Knight and Lady Bird, and six persons: everyone in the catalogue. <code>infer()</code> prints what the rules would add; the graph <code>merged</code> and the files stay as they were.</p>'''
    return slide("p2-infer", eyebrow=P2, tags=[turn("2.5", "2.6"), run("2.5")],
                 title="What the rules add to the merged graph", body=body, notes=f"""
Your turn: 2.5 and 2.6, about five minutes. Before they run 2.6, ask the question on the next slide.

2.5 runs the three rules on the merged graph. {N_NEW} new triples: The Dark Knight and Lady Bird are films, from the domain of ex:hasGenre; the six people of the catalogue are persons, from the two subclass triples (the domains of ex:directed and ex:actedIn, ex:Person, give the same). The rules only add: no triple changed, and merged itself is as it was. Adding the facts that a vocabulary’s rules imply is called inference.""")


@slide_fn
def p2_murphy(C, O):
    out = O["2.6"]
    assert out.split("\n")[0].startswith("ex:person_nm0614165  a  ex:Film    from  ex:wonAward rdfs:domain ex:Film"), out
    assert out.endswith("2 new triples"), out
    body = f'''
{panel_code(C["2.6"].split(chr(10)), lang="py")}
{panel_out(out, cls="fragment", label="Output · 2.6")}
<p class="note fragment">Murphy is now a film, as well as a person, and no error is shown. A domain gives a class to the subject of every triple with the property: it does not check.</p>'''
    return slide("p2-murphy", eyebrow=P2, tags=[run("2.6"), ASK], title="Murphy won Best Actor. What do the rules add?",
                 body=body, notes="""
Ask first. Many expect an error, or expect the triple to be ignored. The rules make Murphy a film: the domain of ex:wonAward is ex:Film, and the domain rule puts the subject of every ex:wonAward triple in it, whatever the subject is. Murphy is now a film and a person, and no error is shown.

Real data does say that a person won this award: Wikidata records the Best Actor award on Murphy, and on the film too (property P166, award received; checked 2027-01-01). The data service’s vocabulary gives ex:wonAward the domain ex:Film, perhaps meaning that only films win awards; RDFS reads it as a rule that makes every winner a film.""")


@slide_fn
def p2_rule(C, O):
    cards = [("An open world", "A fact that is not in the graph is not false: it may just be missing. Nothing says "
                               "that a person is not a film, so the two classes do not clash."),
             ("Rules that add", "A domain gives a class to a triple’s subject, and a range gives one to its "
                                "object. Neither rejects a triple, as an XSD rejected the invoice in XML for "
                                "Contracts."),
             ("To reject data", "OWL can say that no person is a film: ex:Person owl:disjointWith ex:Film. A "
                                "reasoner, a program that applies the rules, then reports the clash. SHACL checks "
                                "data against rules, called shapes.")]
    cards_html = "".join(f'<div class="card"><h3>{a}</h3><p class="body">{esc(b)}</p></div>' for a, b in cards)
    nodes = {"m": Node("ex:person_nm0614165", 560, 115), "actor": Node("ex:Actor", 110, 115),
             "award": Node("ex:award_bestactor", 1370, 30), "film": Node("ex:Film", 1370, 115),
             "person": Node("ex:Person", 1370, 200)}
    edges = [("m", "actor", "a"), ("m", "award", "ex:wonAward", {"side": "above"}),
             ("m", "film", "a", {"style": "new", "t": 0.88}),
             ("m", "person", "a", {"style": "new", "side": "below", "t": 0.88})]
    body = (f'<div class="cards three">{cards_html}</div>'
            + draw(nodes, edges, 1664, 230, "Murphy’s node after the rules: " + alt_text(edges, nodes))
            + legend([("", "in the data"), ("new", "added by the rules: the domain of ex:wonAward, and the subclass rule")]))
    return slide("p2-rule", eyebrow=P2, title="Why no rule rejected Murphy’s award", body=body, notes="""
Three points. First, the open world: RDF takes a missing fact as unknown, not as false, so nothing in the graph says that a person is not a film, and the two classes do not clash. Second, the domain and range rules add; they never reject a triple. In XML for Contracts, an XSD rejected the invoice; an RDFS vocabulary is not that kind of schema. Third, to reject data: OWL can say that no person is a film, with owl:disjointWith, and an OWL reasoner, a program that applies a vocabulary’s rules, then reports that the graph contradicts itself. SHACL checks a graph against shapes, rules that each node must meet, as an XSD checks a document; it is a standard of the W3C, the World Wide Web Consortium, which writes the web’s standards, since 2017.

Who won the award, and for which film, is a fact about three things: Murphy, the award and Oppenheimer. One triple links only two. The past papers give such a fact a node of its own, as MusicBrainz does for a member of a band (March 2023, March 2025). 2.6’s Answer in the notebook shows it as a blank node, written [ … ]: Murphy ex:won [ ex:award ex:award_bestactor ; ex:forFilm Oppenheimer ], three triples. The role that dune.ttl left out in Part 1, Chalamet as Paul Atreides in Dune, takes the same shape.""")



@slide_fn
def p2_must(C, O):
    out = O["2.7"]
    marks = [l.split("  ")[-1].split()[0] for l in out.splitlines()]
    assert marks == ["✗", "✗", "✓", "✓", "✗"], out
    assert (EX.directed, RDFS.domain, EX.Person) in VOCAB and (EX.directed, RDFS.range, EX.Film) in VOCAB
    assert not list(VOCAB.objects(EX.directed, OWL.inverseOf)), "owl:inverseOf is the cell's own triple"
    rules = ["ex:directed  rdfs:domain    ex:Person ;", "             rdfs:range     ex:Film ;",
             "             owl:inverseOf  ex:directedBy .",
             "ex:person_nm0898288 ex:directed ex:film_tt1160419 ."]
    shown = "\n".join(f"{n:<5}{t}" for n, t in zip(["i.", "ii.", "iii.", "iv.", "v."], STATEMENTS))
    body = f'''
<div class="cols">
<div class="stack grow"><p class="label">The rules, one from OWL, and the fact</p>{panel_code(rules, lang="turtle")}</div>
<div class="stack" style="width:820px">{panel_out(shown, label="Which MUST be true?")}</div>
</div>
{panel_out(out, cls="fragment", label="Output · 2.7")}
<p class="note fragment">iii and iv. i and ii swap the domain and the range; v is another URI: one character differs.</p>'''
    return slide("p2-must", eyebrow=P2, tags=[turn("2.7", "2.7"), run("2.7"), ASK],
                 title="Which of these MUST be true?", body=body, notes="""
Your turn: 2.7, about six minutes. Ask first, with a show of hands for each statement.

The two that must be true: iii, because the range of ex:directed is ex:Film, so whatever it points to is a film; and iv, because owl:inverseOf says that ex:directedBy is the same link the other way round, so the rule adds Dune ex:directedBy Villeneuve. i and ii swap the domain and the range: the domain gives a class to the subject, so Villeneuve is an ex:Person, and the range to the object. v is the trap: ex:film_tt1160418 differs from Dune’s URI, ex:film_tt1160419, by one character, so it is another node, and nothing at all is said about it. And a ✗ is not “false”: in an open world, the graph just does not say it.

This is the April 2021 mock’s question 1(h), on Lantern’s data. The mock uses the Music Ontology: mo:listened has the domain foaf:Agent, the range mo:Performance and owl:inverseOf mo:listener. foaf: is FOAF, a shared vocabulary for people; Part 5 comes back to shared vocabularies. owl:inverseOf is not in movie_ontology.ttl: the cell adds it to a copy of the rules.""")