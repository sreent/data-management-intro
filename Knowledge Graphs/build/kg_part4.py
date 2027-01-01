"""Knowledge Graphs code-along, Part 4 — Missing facts and longer paths."""
from kit import (CELLS, SECTIONS, slide_fn, md, code, block, step, expect, answer, blank_code, fill_answer,
                 fill, filled, panel_code, panel_answer, panel_out, recap, turn, run, ASK, FILL, slide, esc)
from kg_data import CATALOGUE, SOURCE_B, VOCAB, MERGED
from kg_part3 import _out_lines, _rows
from kg_draw import Node, draw, alt_text, legend
from kg_part1 import graph_triples
from kg_opening import bullets

P4 = "Part 4 · Missing facts and longer paths"
N_CAT, N_B, N_VOCAB, N_MERGED = len(CATALOGUE), len(SOURCE_B), len(VOCAB), len(MERGED)
PREFIX = "PREFIX ex: <http://example.org/movie#>"
BOTH = "%%sparql --files catalogue.ttl,source_b.ttl"
ALL3 = "%%sparql --files catalogue.ttl,source_b.ttl,movie_ontology.ttl"
# What Wikidata records (property P166, award received), checked on 2027-01-01, for the four films that the
# merged graph has no award for
WIKIDATA_AWARDS = [("Inception", 4, "83rd"), ("Dune", 2, "94th"), ("Interstellar", 1, "87th")]
# Dune won six at the 94th Academy Awards (Cinematography, Film Editing, Original Score, Production Design, Sound
# and Visual Effects); Wikidata's item for the film, Q60834962, lists two of them, Cinematography and Original Score
DUNE_WON = 6

OPTIONAL_Q = f'''
{BOTH}
{PREFIX}

SELECT ?title ?award WHERE {{
  ?film  ex:hasTitle  ?title .
  OPTIONAL {{
    ?film  ex:wonAward  ?a .
    ?a     ex:hasName   ?award .
  }}
}}
ORDER BY ?title ?award
'''
NO_AWARD = f'''
{BOTH}
{PREFIX}

SELECT ?title WHERE {{
  ?film  ex:hasTitle  ?title .
  FILTER NOT EXISTS {{ ?film ex:wonAward ?a }}
}}
ORDER BY ?title
'''
TWO_DIRECTORS = f'''
%%sparql --file catalogue.ttl
{PREFIX}

SELECT DISTINCT ?actor WHERE {{
  ?a   ex:hasName   ?actor ;
       ex:actedIn   ?f1 , ?f2 .
  ?d1  ex:directed  ?f1 .
  ?d2  ex:directed  ?f2 .
  FILTER (?d1 != ?d2)
}}
ORDER BY ?actor
'''
PATH_BLANKS = f'''
%%sparql --file catalogue.ttl
{PREFIX}

SELECT DISTINCT ?actor WHERE {{
  ?a  ex:hasName  ?actor ;
      ___  ?d1 , ?d2 .
  FILTER (?d1 != ?d2)
}}
ORDER BY ?actor
'''
PATH_PIECES = ["ex:actedIn/^ex:directed"]
PATH = fill(PATH_BLANKS.strip("\n"), PATH_PIECES)
PERSONS = f'''
{ALL3}
{PREFIX}

SELECT ?name WHERE {{
  ?p  a           ex:Person ;
      ex:hasName  ?name .
}}
ORDER BY ?name
'''
SUBCLASS = f'''
{ALL3}
PREFIX ex:   <http://example.org/movie#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?name WHERE {{
  ?p  a/rdfs:subClassOf*  ex:Person ;
      ex:hasName          ?name .
}}
ORDER BY ?name
'''

CELLS.extend([
    md(r'''
---

## Part 4 — Missing facts and longer paths (~30 min)

Part 3's patterns match only what is there: a film with no award is not in the result of 3.3, and a question that needs three links needs three patterns. This part asks about facts that are missing, with `OPTIONAL` and `FILTER NOT EXISTS`, and follows longer paths, with **property paths**.

| In a query | Written as | It means |
|---|---|---|
| facts to add if they are there | `OPTIONAL { ... }` | add the facts in the braces to a match where they exist; keep the match where they do not |
| no such facts | `FILTER NOT EXISTS { ... }` | keep a match only where the pattern in the braces finds nothing |
| two different nodes | `FILTER (?d1 != ?d2)` | keep a match only where the two variables have different values |
| one predicate, then another | `ex:actedIn/ex:hasTitle` | a sequence: the path goes on from the first predicate's object |
| a predicate backwards | `^ex:actedIn` | from the object to the subject: from a film to its actors |
| any number of steps | `rdfs:subClassOf*`, or `+` for one or more | the predicate repeated: zero or more times, or one or more |
'''),
    block("4.1", "4.2", "Facts that are missing"),
    step("4.1", "Every film of the season, with its awards if it has any",
         body="`OPTIONAL` adds the facts in its braces to a match where they exist, and keeps the match where they do "
              "not: then `?award` has no value.",
         ask="3.3 found three rows: Oppenheimer's awards. How many rows does this query find?"),
    code(OPTIONAL_Q, label="4.1"),
    answer("**Seven**: Oppenheimer three times, once for each award, and the other four films once each, with no "
           "award. `OPTIONAL` keeps a match when its braces find nothing; without it, as in 3.3, a film with no award "
           "has no match at all. In SQL this is a `LEFT JOIN`: the empty award is a `NULL`."),
    step("4.2", "The films with no award in the graph",
         body="`FILTER NOT EXISTS` keeps a match only where the pattern in its braces finds nothing."),
    code(NO_AWARD, label="4.2"),
    expect("Four rows: Barbie, Dune, Inception and Interstellar. What the four rows say about the films is the next "
           "slide's question."),

    block("4.3", "4.4", "Longer paths"),
    step("4.3", "Which actors have worked with two of our directors?",
         body="The programme team's second question. An actor's two films, `?f1` and `?f2`, with a director each, "
              "`?d1` and `?d2`; the `FILTER` keeps the matches where the two directors are different people. The "
              "comma gives `ex:actedIn` two objects, as in Turtle, and `DISTINCT` removes the repeats (Part 3).",
         ask="Cillian Murphy is in two of the films too. Is he in the result?"),
    code(TWO_DIRECTORS, label="4.3"),
    answer("**No.** Both of Murphy's films, Inception and Oppenheimer, are Nolan's, so in every match `?d1` and `?d2` "
           "are the same node, and the `FILTER` drops it. Only Timothée Chalamet, in Dune (Villeneuve) and "
           "Interstellar (Nolan), has films by two directors. Without `DISTINCT` his name comes twice: once with "
           "Dune as `?f1`, once with Interstellar."),
    step("4.4", "The same question, with a property path",
         body="A property path follows several predicates in one step of a pattern. `/` follows one predicate, then "
              "the next; `^` follows a predicate backwards, from its object to its subject. From an actor, the path "
              "goes to a film, then from the film back to the person who directed it.",
         task="the path from an actor to the directors of the actor's films, in place of the two patterns for "
              "`?f1` and `?f2`."),
    blank_code(PATH_BLANKS, label="4.4", answers=PATH_PIECES, done=PATH),
    fill_answer("4.4", PATH_BLANKS, "sparql",
                "`ex:actedIn` goes from the actor to a film; `^ex:directed` goes from the film back to its director, "
                "since `ex:directed` points from the director to the film. The comma gives the path two objects, "
                "`?d1` and `?d2`. The films need no variable now: the path passes through them. "
                "`ex:actedIn/ex:directed` finds nothing, as no film directed anything; the `^` is what turns the step "
                "round."),
    expect("One row, as in 4.3. If you see `(no results)`, check the direction of each step."),

    block("4.5", "4.6", "Paths of any length"),
    step("4.5", "Who in the graph is a person?",
         body="This query runs on the three files: the catalogue, the data service's file and the vocabulary.",
         ask="Which of the catalogue's six people does the query find?"),
    code(PERSONS, label="4.5"),
    answer("**None**: `(no results)`. No file says that anyone is an `ex:Person`: the catalogue says each person is an "
           "`ex:Director` or an `ex:Actor`. Part 2's rules worked out that they are persons, but `infer()` only "
           "printed those triples; it did not add them to any file. A query matches the triples that are there."),
    step("4.6", "Follow the vocabulary's subclass triples in the query",
         body="`a/rdfs:subClassOf*` follows `a` (`rdf:type`) to a person's class, then `rdfs:subClassOf` any number "
              "of times, including zero times: from `ex:Director` to `ex:Person`."),
    code(SUBCLASS, label="4.6"),
    expect("Six names: the three directors and the three actors. The query does at query time what Part 2's subclass "
           "rule did: it follows the vocabulary's subclass triples."),
    md(r'''
### What Part 4 showed

- **`OPTIONAL` keeps a match when some facts are missing**, with no value for their variables, as a `LEFT JOIN` does in SQL.
- **`FILTER NOT EXISTS` finds what the graph does not record.** Four films have no award in the merged graph; Wikidata lists Academy Awards for three of them, though only two of Dune's six. In an open world, a fact that is not in the graph is unknown, not false.
- **A property path follows several predicates in one step**: `/` for one, then the next; `^` for a predicate backwards; `*` for zero or more times, `+` for one or more.
- **A query matches only the triples that are there.** No file says anyone is an `ex:Person`; `a/rdfs:subClassOf*` finds them by following the vocabulary in the query.
'''),
])

SECTIONS["s4"] = {"description": "Part 4: missing facts and longer paths — OPTIONAL, NOT EXISTS, property paths",
                  "start": "p4-title"}


def _wrap_load(out):
    """cellspell's load line for several files, broken after each file so that it fits a half-width panel."""
    first, _, rest = out.partition("\n")
    first = first.replace(", ", ",\n  ").replace(" and ", " and\n  ").replace("): ", "):\n  ")
    return first + ("\n" + rest if rest else "")


@slide_fn
def p4_title(C, O):
    body = '''
<p class="eyebrow">Part 4 · 30 min</p>
<h1>Missing facts and longer paths</h1>
<p class="lede">What a query finds when a fact is missing; and questions that follow several links.</p>
''' + recap("In Part 3", "A query is a pattern, and each match is a row. The merged graph answered the team’s first "
                         "question: three awards, all Oppenheimer’s.")
    return slide("p4-title", body=body, cls="opener", notes="""
Part 4 asks what the graph says about the other four films, answers the programme team’s second question twice, with patterns and with a property path, and follows the vocabulary inside a query. Three blocks: about six minutes, eight, and six. The rest is talk.""")


@slide_fn
def p4_optional(C, O):
    out = O["4.1"]
    assert "(7 rows)" in out and out.count("Oppenheimer") == 3, out
    body = f'''
<div class="cols">
{panel_code(C["4.1"].split(chr(10)), lang="sparql", cls="grow")}
<div class="stack" style="width:760px">
{panel_out(chr(10).join(_out_lines(out)), cls="fragment", label="Output · 4.1")}
<p class="note fragment">Seven: Oppenheimer once for each award, and the other four films once each, with no award. OPTIONAL keeps a match when its braces find nothing.</p>
</div>
</div>'''
    return slide("p4-optional", eyebrow=P4, tags=[turn("4.1", "4.2"), run("4.1"), ASK],
                 title="3.3 found three rows. How many does OPTIONAL find?", body=body, notes="""
Your turn: 4.1 and 4.2, about six minutes. Ask the question first.

Some say three, as in 3.3; some say five, one per film. It is seven: the four films with no award are kept, once each, with an empty award, and Oppenheimer still has one row per award. OPTIONAL is SPARQL’s LEFT JOIN: the empty cell is SQL’s NULL. A trap worth showing: a FILTER on an OPTIONAL variable drops the rows where it has no value, as a WHERE clause on a LEFT JOIN’s column does in SQL.""")


@slide_fn
def p4_noaward(C, O):
    out = O["4.2"]
    rows = [r[0] for r in _rows(out)]
    assert rows == ["Barbie", "Dune", "Inception", "Interstellar"], rows
    body = f'''
<div class="cols">
{panel_code(C["4.2"].split(chr(10)), lang="sparql", cls="grow")}
<div class="stack" style="width:620px">
{panel_out(chr(10).join(_out_lines(out)), label="Output · 4.2")}
</div>
</div>
<p class="note">FILTER NOT EXISTS keeps a match only where the pattern in its braces finds nothing: the films with no ex:wonAward triple.</p>'''
    return slide("p4-noaward", eyebrow=P4, tags=[run("4.2")], title="The films with no award in the graph",
                 body=body, notes="""
FILTER NOT EXISTS is the opposite of a pattern: it keeps a match only where its braces find nothing. Four films have no ex:wonAward triple in the merged graph. What that tells us about the films is the next slide’s question.

The March 2025 paper asks for this form to keep groups that are not persons: FILTER NOT EXISTS { ?group a schema:Person }. MINUS is another way to write it; the papers use NOT EXISTS.""")


@slide_fn
def p4_open(C, O):
    items = bullets(f"{esc(t)}: {n} Academy Award{'s' if n > 1 else ''}, at the {c}"
                    + (f", where it won {DUNE_WON}" if t == "Dune" else "") for t, n, c in WIKIDATA_AWARDS)
    body = f'''
<div class="cols">
<div class="stack grow">
<p class="note">The merged graph has no award for Barbie, Dune, Inception or Interstellar. That is what the data service recorded, not what happened.</p>
<div class="card"><p class="label">Wikidata lists, for three of them</p>{items}</div>
</div>
<div class="card" style="width:700px"><p class="label">An open world</p>
<p class="body">A fact that is not in the graph is unknown, not false. A query with NOT EXISTS finds what the graph does not record; it cannot find what is not true.</p>
<p class="body">A SQL database is read the other way: a row that is not in a table is taken as false, the closed world.</p></div>
</div>'''
    return slide("p4-open", eyebrow=P4, title="Did any of the four films win an award?", body=body, notes="""
The graph cannot say. The data service’s file lists three awards, all Oppenheimer’s, and says nothing either way about the other films. Wikidata, checked on 2027-01-01 (property P166, award received), lists Academy Awards for three of the four: Inception four, at the 83rd Academy Awards; Dune two, at the 94th; Interstellar one, at the 87th. It lists none on Barbie itself. And Wikidata is an open world too: Dune won six that night (Cinematography, Film Editing, Original Score, Production Design, Sound and Visual Effects), and its item lists two. A fact missing there is not false either.

The past papers ask this in several ways. March 2022: what does this query assume, and what data must be present for it to work? Only facts that are stated can match. March 2025: how many members does a band have, when the data lists two? At least two; applying closed-world reasoning to RDF is the mistake the mark scheme names.""")


@slide_fn
def p4_twodirectors(C, O):
    out = O["4.3"]
    assert [r[0] for r in _rows(out)] == ["Timothée Chalamet"], out
    body = f'''
<div class="cols">
{panel_code(C["4.3"].split(chr(10)), lang="sparql", cls="grow")}
<div class="stack" style="width:700px">
{panel_out(chr(10).join(_out_lines(out)), cls="fragment", label="Output · 4.3")}
<p class="note fragment">No: both of Murphy’s films are Nolan’s, so his two directors are the same node in every match, and the FILTER drops it. Chalamet has films by Villeneuve and by Nolan.</p>
</div>
</div>'''
    return slide("p4-twodirectors", eyebrow=P4, tags=[turn("4.3", "4.4"), run("4.3"), ASK],
                 title="Murphy is in two films. Is he in the result?", body=body, notes="""
Your turn: 4.3 and 4.4, about eight minutes; 4.4 has a blank. Ask the question first.

The programme team’s second question. The pattern takes an actor’s two films, each with its director, and the FILTER keeps the matches where the directors are different people. Murphy is in two films, but both are Nolan’s, so he never passes the FILTER. Chalamet is in Dune, by Villeneuve, and Interstellar, by Nolan. Without DISTINCT his name would come twice, with the two films in either order: Part 3’s lesson, again.

The next slide writes the same question shorter, with a property path.""")


@slide_fn
def p4_paths(C, O):
    rows = [("ex:actedIn/ex:hasTitle", "one predicate, then the next: from an actor to the titles of the actor’s films"),
            ("^ex:actedIn", "a predicate backwards, from object to subject: from a film to its actors"),
            ("rdfs:subClassOf*", "the predicate zero or more times: a class, and every class above it"),
            ("rdfs:subClassOf+", "one or more times: every class above it, but not the class itself")]
    width = max(len(a) for a, _ in rows) * 14.4 + 8
    rows_html = "".join(f'<div class="ans"><p class="mono filled" style="width:{width:.0f}px">{esc(a)}</p>'
                        f'<p class="why">{esc(b)}</p></div>' for a, b in rows)
    nodes = {"c": Node("ex:person_nm3154303", 180, 100), "dune": Node("ex:film_tt1160419", 832, 30),
             "inter": Node("ex:film_tt0816692", 832, 170), "v": Node("ex:person_nm0898288", 1484, 30),
             "n": Node("ex:person_nm0634240", 1484, 170)}
    edges = [("c", "dune", "ex:actedIn", {"side": "above"}), ("c", "inter", "ex:actedIn", {"side": "below"}),
             ("v", "dune", "ex:directed"), ("n", "inter", "ex:directed", {"side": "below"})]
    assert {(nodes[a].text, p, nodes[b].text) for a, b, p, *_ in edges} <= graph_triples("catalogue.ttl")
    body = f'''
<p class="note">A property path follows several predicates in one step of a pattern, so the nodes in between need no variables.</p>
<div class="out"><p class="label">Property paths</p>{rows_html}</div>
<div style="margin-top:16px">{draw(nodes, edges, 1664, 200, "Chalamet’s two films and their directors: " + alt_text(edges, nodes))}</div>
<p class="note">From Chalamet, along an arrow to each of his films, then back along an arrow to each film’s director: in 4.4 you write that as one path.</p>'''
    return slide("p4-paths", eyebrow=P4, title="Property paths", body=body, notes="""
A property path is a short way of writing a chain of patterns. / is a sequence; ^ turns a predicate round; * and + repeat it, * with zero steps included and + without; | is either. The nodes in between have no variables, so they cannot be selected.

The past papers use paths often: the April 2021 mock fixes a query with dbp:next+ (the next Doctor, and the next, and so on), and March 2022 and March 2025 follow a birthplace or an origin up through the places it is in, with wdt:P131* and schema:containedIn*. A common mistake the mark schemes name: P131* includes the place itself, P131+ does not. Part 5 uses one on Wikidata.""")


@slide_fn
def p4_path(C, O):
    out = O["4.4"]
    assert [r[0] for r in _rows(out)] == ["Timothée Chalamet"], out
    assert "ex:actedIn/^ex:directed  ?d1 , ?d2 ." in filled(C, "4.4")
    body = f'''
<div class="cols">
<div class="stack grow">
{panel_code(C["4.4"].split(chr(10)), lang="sparql")}
{panel_answer([("ex:actedIn/^ex:directed", "from the actor to a film, then back from the film to its director")], cls="fragment")}
</div>
<div class="stack" style="width:560px">
{panel_out(chr(10).join(_out_lines(out)), cls="fragment", label="Output · 4.4")}
<p class="note fragment">The same answer as 4.3. The films have no variable now: the path passes through them.</p>
</div>
</div>'''
    return slide("p4-path", eyebrow=P4, tags=[run("4.4"), FILL], title="The same question, with a property path",
                 body=body, notes="""
The blank is the whole path: ex:actedIn from the actor to a film, then ^ex:directed from the film back to its director, because ex:directed points from the director to the film. The comma gives the path two objects, ?d1 and ?d2, as it gave ex:actedIn two in 4.3.

The common mistake is to leave out the ^: ex:actedIn/ex:directed asks for what a film directed, and finds nothing. Four patterns became one line, and the films in between need no variable.""")


@slide_fn
def p4_person(C, O):
    out = O["4.5"]
    assert out.startswith(f"✓ Loaded: catalogue.ttl ({N_CAT} triples), source_b.ttl ({N_B} triples) and "
                          f"movie_ontology.ttl ({N_VOCAB} triples)") and out.endswith("(no results)"), out
    body = f'''
<div class="cols">
{panel_code(C["4.5"].split(chr(10)), lang="sparql", cls="grow")}
<div class="stack" style="width:700px">
{panel_out(_wrap_load(out), cls="fragment", label="Output · 4.5")}
<p class="note fragment">None. No file says that anyone is an ex:Person: the catalogue says Director or Actor. Part 2’s rules printed the Person triples; they did not add them to any file.</p>
</div>
</div>'''
    return slide("p4-person", eyebrow=P4, tags=[turn("4.5", "4.6"), run("4.5"), ASK],
                 title="Which of the catalogue’s six people does the query find?", body=body, notes="""
Your turn: 4.5 and 4.6, about six minutes. Ask the question first.

Many say all six: Part 2 showed that the vocabulary makes every director and actor a person. But Part 2’s infer() printed those triples and did not add them to any file, and a query matches only the triples that are there: no file says that anyone is an ex:Person. The query runs on the three files; the load line counts 107 triples.

Two ways out: add the inferred triples to the data, as a reasoner or a triple store with inference does; or follow the vocabulary in the query, as 4.6 does.""")


SUB_NODES = {"n": Node("ex:person_nm0634240", 180, 52), "d": Node("ex:Director", 832, 52),
             "p": Node("ex:Person", 1484, 52)}
SUB_EDGES = [("n", "d", "a"), ("d", "p", "rdfs:subClassOf")]


@slide_fn
def p4_subclass(C, O):
    out = O["4.6"]
    assert len(_rows(out)) == 6 and "Timothée Chalamet" in out, out
    body = f'''
<div class="cols">
{panel_code(C["4.6"].split(chr(10)), lang="sparql", cls="grow")}
<div class="stack" style="width:560px">
{panel_out(chr(10).join(_out_lines(out)), label="Output · 4.6")}
</div>
</div>
{draw(SUB_NODES, SUB_EDGES, 1664, 80, "The path for Nolan: " + alt_text(SUB_EDGES, SUB_NODES))}
<p class="note">From Nolan along <code>a</code> (catalogue.ttl), then up <code>rdfs:subClassOf</code> (movie_ontology.ttl). In SQL, a path of any length needs a recursive query, <code>WITH RECURSIVE</code>.</p>'''
    return slide("p4-subclass", eyebrow=P4, tags=[run("4.6")], title="Following the vocabulary in the query",
                 body=body, notes="""
The path goes from each person to their class with a, then up rdfs:subClassOf any number of times: from ex:Director to ex:Person. All six people are found, and no triple was added. This is Part 2’s subclass rule, done at query time.

The * matters: with zero steps included, a node typed ex:Person itself would be found too; with +, it would not. Wikidata queries use the same idea all the time: wdt:P31/wdt:P279* finds everything that is an instance of a class or of any of its subclasses. In SQL, a path of any length needs a recursive query (WITH RECURSIVE) or a fixed number of joins: the March 2022 paper asks how you would do it.""")
