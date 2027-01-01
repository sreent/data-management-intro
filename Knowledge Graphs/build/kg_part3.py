"""Knowledge Graphs code-along, Part 3 — Questions as graph patterns: SPARQL on the merged graph."""
import sqlite3

from rdflib import URIRef

from kit import (CELLS, SECTIONS, slide_fn, md, code, check, block, step, expect, answer, blank_code, fill_answer,
                 fill, filled, panel_code, panel_answer, panel_out, pill, recap, turn, run, ASK, FILL, slide, esc)
from kg_data import CATALOGUE, SOURCE_B, MERGED
from kg_draw import Node, draw, alt_text, legend
from kg_part1 import graph_triples

P3 = "Part 3 · Questions as graph patterns"
FIX = pill("ask", "Fix the query", "Wrench")
N_CAT, N_B, N_MERGED = len(CATALOGUE), len(SOURCE_B), len(MERGED)
PREFIX = "PREFIX ex: <http://example.org/movie#>"
BOTH = "%%sparql --files catalogue.ttl,source_b.ttl"

TITLES = f'''
%%sparql --file catalogue.ttl
{PREFIX}

SELECT ?film ?title WHERE {{
  ?film ex:hasTitle ?title .
}}
ORDER BY ?title
'''
DIRECTORS = f'''
%%sparql --file catalogue.ttl
{PREFIX}

SELECT ?title ?director WHERE {{
  ?film   ex:hasTitle  ?title .
  ?person ex:directed  ?film .
  ?person ex:hasName   ?director .
}}
ORDER BY ?title
'''
# 3.2's query in SQL, on one table of triples: the slide shows it, and the build checks that it gives 3.2's rows
SQL = '''
SELECT t1.o AS title, t3.o AS director
FROM triples t1
JOIN triples t2 ON t2.o = t1.s AND t2.p = 'ex:directed'
JOIN triples t3 ON t3.s = t2.s AND t3.p = 'ex:hasName'
WHERE t1.p = 'ex:hasTitle'
ORDER BY title;
'''
AWARDS = f'''
{BOTH}
{PREFIX}

SELECT ?title ?award WHERE {{
  ?film  ex:hasTitle  ?title ;
         ex:wonAward  ?a .
  ?a     ex:hasName   ?award .
}}
ORDER BY ?award
'''
# The blanked cell is what students see, so it keeps the columns lined up; the filled cell is one space narrower
GENRES_BLANKS = f'''
{BOTH}
{PREFIX}

SELECT ?title ?genre WHERE {{
  ?film  ex:hasTitle  ?title ;
         ex:hasGenre  ___ .
  ___    ex:hasName   ?genre .
}}
ORDER BY ?title ?genre
'''
GENRES_PIECES = ["?g", "?g"]
GENRES = fill(GENRES_BLANKS.strip("\n"), GENRES_PIECES)
RECENT = f'''
{BOTH}
{PREFIX}

SELECT ?title ?year WHERE {{
  ?film  ex:hasTitle     ?title ;
         ex:releaseYear  ?year .
  FILTER (?year >= 2015)
}}
ORDER BY DESC(?year) ?title
'''
# Three mistakes of the kinds that the past papers ask students to find (April 2021 mock, September 2022,
# September 2024): a name where SELECT needs a variable, a comma where a semicolon belongs, a variable without ?
BROKEN = f'''
%%sparql --file catalogue.ttl
{PREFIX}

SELECT ex:title WHERE {{
  ?person  ex:hasName   "Christopher Nolan" ,
           ex:directed  ?film .
  ?film    ex:hasTitle  title .
}}
ORDER BY ?title
'''
FIXED = (BROKEN.replace("SELECT ex:title", "SELECT ?title").replace('"Christopher Nolan" ,', '"Christopher Nolan" ;')
         .replace("ex:hasTitle  title .", "ex:hasTitle  ?title ."))
assert FIXED.count("?title") == 3 and "," not in FIXED.split("WHERE")[1], FIXED
NOLAN_GENRES = f'''
{BOTH}
{PREFIX}

SELECT ?genre WHERE {{
  ?person  ex:hasName   "Christopher Nolan" ;
           ex:directed  ?film .
  ?film    ex:hasGenre  ?g .
  ?g       ex:hasName   ?genre .
}}
ORDER BY ?genre
'''

CELLS.extend([
    md(r'''
---

## Part 3 — Questions as graph patterns: SPARQL on the merged graph (~30 min)

A SPARQL query is a **pattern**: triples written as in Turtle, with **variables** such as `?film` where the query has blanks. The query finds every way to match the pattern in the graph. Each match is a row of the result, with a value for each variable. `%%sparql --file catalogue.ttl` runs a query on the catalogue alone; `%%sparql --files catalogue.ttl,source_b.ttl` runs it on the two files merged, the graph of Part 2.

| In a query | Written as | It means |
|---|---|---|
| the prefixes | `PREFIX ex: <http://example.org/movie#>` | what `ex:` stands for, as `@prefix` does in Turtle |
| the variables to show | `SELECT ?title ?director` | the columns of the result |
| the pattern | `WHERE { ... }` | triples with variables in them; `;` and `,` and `.` as in Turtle |
| a join | the same variable in two triple patterns | both patterns must match the same node |
| a constant | a URI or a value in a pattern, such as `"Christopher Nolan"` | only matches with that node or value |
| a test | `FILTER (?year >= 2015)` | keep only the matches for which the test is true |
| the order | `ORDER BY ?title`, `ORDER BY DESC(?year)` | the order of the rows; without it, rows come in no fixed order |
| no repeats | `SELECT DISTINCT ?genre` | each different row once |
'''),
    block("3.1", "3.2", "A pattern, then a join"),
    step("3.1", "One triple pattern",
         body="The pattern `?film ex:hasTitle ?title .` matches every triple whose predicate is `ex:hasTitle`. Each "
              "match gives `?film` a film and `?title` its title."),
    code(TITLES, label="3.1"),
    expect(f"`✓ Loaded: catalogue.ttl ({N_CAT} triples)`, then five rows, one for each film: its URI, written with the "
           "query's prefix, and its title, in the order of the titles."),
    step("3.2", "Who directed each film?",
         body="Three triple patterns. `?film` is in the first two, and `?person` in the last two: a value must fit "
              "every pattern that its variable is in. That is how a query joins.",
         ask="Christopher Nolan's name is stored once in the graph (Part 1). How many times is it in this query's "
             "result?"),
    code(DIRECTORS, label="3.2"),
    answer("**Three times**, once for each of his films. A row is one match of the whole pattern: Nolan's node "
           "matches `?person` with Inception, with Interstellar and with Oppenheimer, so his name is in three rows. "
           "The graph stores a fact once; a result repeats it in every match that it is part of.\n\n"
           "In SQL, on one table `triples(s, p, o)`, the same query needs a copy of the table for each triple "
           "pattern, joined where the patterns share a variable:\n\n```sql\n" + SQL.strip("\n") + "\n```\n\n"
           "The past papers ask for this translation (March 2022, September 2022)."),

    block("3.3", "3.4", "Questions across the two sources"),
    step("3.3", "Which films in our season won an award, and which awards?",
         body="The programme team's first question. A film's title is in the catalogue, and its awards are in the data "
              "service's file, so this query runs on both (`--files`). `?a` is the award: the object of "
              "`ex:wonAward`, and the subject of `ex:hasName`."),
    code(AWARDS, label="3.3"),
    expect(f"The load line, with `{N_MERGED} triples in the merged graph`; then three rows: Oppenheimer, once for "
           "each of its three awards. On `catalogue.ttl` alone the same query finds `(no results)`: the catalogue "
           "has no awards."),
    step("3.4", "Each film's genres",
         body="A genre is a node with a name (Part 2). Join each film to the name of its genre, as 3.3 joins each film "
              "to the name of its award.",
         task="the variable for the genre node, in both of the patterns that it is in."),
    blank_code(GENRES_BLANKS, label="3.4", answers=GENRES_PIECES, done=GENRES),
    fill_answer("3.4", GENRES_BLANKS, "sparql",
                "The genre is the object of `ex:hasGenre` and the subject of `ex:hasName`. The same variable in both "
                "places, whatever its name (`?g` here), makes the two patterns meet at one node. Two different "
                "variables would not join: every film's genre with every name in the graph, 150 rows. One variable "
                "for both the genre and its name, `?genre` in each blank, asks for a node that is its own name: "
                "`(no results)`."),
    expect("Ten rows: each of the five films, with each of its genres. If you see `(no results)` or 150 rows, look "
           "at the two blanks again, then open the Answer."),

    block("3.5", "3.7", "A test, a query to fix, and repeats"),
    step("3.5", "Films since 2015, newest first",
         body="`FILTER` keeps the matches for which its test is true. `DESC` sorts from the largest value down."),
    code(RECENT, label="3.5"),
    expect("Three rows: Barbie and Oppenheimer, from 2023, then Dune, from 2021. The years are numbers "
           "(`xsd:integer`, Part 1), so `>=` compares them as numbers."),
    step("3.6", "Fix the query",
         body="This query should list the titles of the films that Christopher Nolan directed, but it has three "
              "mistakes, of the kinds that the past papers ask you to find. The rules to check it against: `SELECT` "
              "names variables; in a pattern, `;` starts another predicate for the same subject, and `,` another "
              "object for the same predicate; every variable starts with `?`. Run it first. The error names a line, "
              "counted from the `PREFIX` line, and the column where the parser stopped: the mistake is there or just "
              "before it. Fix the mistakes one at a time, and run it after each."),
    code(BROKEN, label="3.6", test=FIXED),
    check(BROKEN, label="3.6-as-is"),          # the test copy also runs it unfixed, for the error on the slide
    answer("```sparql\n" + FIXED.strip("\n") + "\n```\n\n"
           "- `SELECT ?title`: `SELECT` names variables. `ex:title` is a URI, and not even one in the graph.\n"
           "- `;` after `\"Christopher Nolan\"`: the next line is another predicate of the same subject, `?person`. "
           "A `,` would start another object of `ex:hasName`.\n"
           "- `?title` in the last pattern: without its `?`, `title` is not a variable, and the query does not "
           "parse.\n\n"
           "The fixed query finds three films: Inception, Interstellar and Oppenheimer. The name is written into "
           "the pattern as a value: a constant in a pattern keeps only the matches with that value, with no "
           "`FILTER`."),
    expect("First a `SPARQL error` that names a line and a column; after the three fixes, three rows."),
    step("3.7", "The genres of Nolan's films",
         body="The films that 3.6 found, each joined to the names of its genres.",
         ask="Will each genre be in the result once?"),
    code(NOLAN_GENRES, label="3.7"),
    answer("**No: Drama and Science Fiction are there twice**, six rows for four genres. Each of Nolan's three films "
           "has two genres, and each film and genre is one match, so a genre that two of his films share is in two "
           "rows. To list each genre once, write `SELECT DISTINCT ?genre` and run the cell again: four rows. The "
           "past papers' model answers use `DISTINCT` wherever a value can be reached by more than one match."),
    md(r'''
### What Part 3 showed

- **A query is a pattern with variables.** Each match of the whole pattern is one row, with a value for each variable.
- **The same variable in two triple patterns joins them**: both must match the same node. A shared URI joined the two files in Part 2; a shared variable joins the patterns of a query. In SQL on one table of triples, each pattern is a copy of the table, and each shared variable a join condition.
- **A row is one match**, so a node that is part of several matches is in several rows: Nolan's name, stored once, is in three. `SELECT DISTINCT` lists each different row once.
- **The merged graph answers questions that need both sources**, such as which of the season's films won an award.
- **A constant in a pattern, or a `FILTER`, keeps only some matches**; `ORDER BY` sets the order. Without `ORDER BY`, rows come in no fixed order.
- **To check a query**: `SELECT` names variables; `;` and `,` and `.` mean what they mean in Turtle; every variable starts with `?`.
'''),
])

SECTIONS["s3"] = {"description": "Part 3: questions as graph patterns — SPARQL on the merged graph",
                  "start": "p3-title"}


def _out_lines(out):
    """A query's printed result without the line that cellspell prints when it loads files."""
    return [l for l in out.split("\n") if not l.startswith("✓ Loaded")]


def _rows(out):
    """The rows of a result table that cellspell printed, as lists of cells."""
    lines = [l for l in _out_lines(out) if "|" in l or (l.strip() and not l.startswith(("-", "(")))]
    return [[c.strip() for c in l.split("|")] for l in lines[1:]]


def _sql_rows():
    """3.2's question, answered by SQL on one table of the catalogue's triples (the slide's query)."""
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE triples (s TEXT, p TEXT, o TEXT)")
    nm = CATALOGUE.namespace_manager
    db.executemany("INSERT INTO triples VALUES (?, ?, ?)",
                   [tuple(x.n3(nm) if isinstance(x, URIRef) else str(x) for x in t) for t in CATALOGUE])
    return [list(r) for r in db.execute(SQL)]


@slide_fn
def p3_title(C, O):
    body = '''
<p class="eyebrow">Part 3 · 30 min</p>
<h1>Questions as graph patterns</h1>
<p class="lede">SPARQL on the merged graph: a pattern with variables, matched against the graph.</p>
''' + recap("In Part 2", f"The catalogue and the data service’s file became one graph of {N_MERGED} triples, joined "
                         "on shared URIs. The vocabulary’s rules add facts; they do not check them.")
    return slide("p3-title", body=body, cls="opener", notes="""
Part 3 asks the merged graph questions with SPARQL: one pattern, a join, the programme team’s first question, a fill-in, a test, a query to fix, and repeats. Three blocks: about five minutes, seven, and ten. The rest is talk.""")


@slide_fn
def p3_pattern(C, O):
    q = C["3.1"].split("\n")[1:]          # the query, without the magic's line
    rows = [("PREFIX ex: <…>", "what ex: stands for, as @prefix in Turtle"),
            ("SELECT ?film ?title", "the variables to show: the columns of the result"),
            ("?film ex:hasTitle ?title .", "a triple pattern: a triple with variables in it"),
            ("ORDER BY ?title", "the order of the rows; without it, there is none")]
    width = max(len(a) for a, _ in rows) * 14.4 + 8
    rows_html = "".join(f'<div class="ans"><p class="mono filled" style="width:{width:.0f}px">{esc(a)}</p>'
                        f'<p class="why">{esc(b)}</p></div>' for a, b in rows)
    body = f'''
<div class="cols">
{panel_code(q, lang="sparql", cls="grow")}
<div class="out" style="width:900px"><p class="label">Read it like this</p>{rows_html}</div>
</div>
<p class="note">The query finds every way to match its pattern in the graph. Each match is a row: a value for each variable, here a film and its title.</p>'''
    return slide("p3-pattern", eyebrow=P3, title="A query is a pattern with variables", body=body, notes="""
SPARQL reads like Turtle with blanks in it. A variable starts with ?, and stands for any node or value. The query engine looks for every way to give the variables values so that each triple pattern becomes a triple of the graph; each way is one row, a binding. The past papers ask students to write such queries in almost every sitting, to read them (what does this query return?), and to fix them.

The first query has one triple pattern; the next slide runs it, and the one after adds a join.""")


@slide_fn
def p3_first(C, O):
    out = O["3.1"]
    assert out.startswith(f"✓ Loaded: catalogue.ttl ({N_CAT} triples)") and "(5 rows)" in out, out
    assert "ex:film_tt1160419" in out and "http://" not in out, out
    body = f'''
<div class="cols">
{panel_code(C["3.1"].split(chr(10)), lang="sparql", cls="grow")}
<div class="stack" style="width:760px">
{panel_out(out, label="Output · 3.1")}
</div>
</div>
<p class="note">One row for each triple that matches: five films. Each URI is written with the query’s prefix, ex:.</p>'''
    return slide("p3-first", eyebrow=P3, tags=[turn("3.1", "3.2"), run("3.1")], title="One triple pattern",
                 body=body, notes="""
Your turn: 3.1 and 3.2, about five minutes. Before they run 3.2, ask the question on the next slide.

The first line is the magic: %%sparql with --file runs the query on that file alone. The first time a cell names a file, it prints a line with the number of triples it loaded. The result is a table, one row for each match, with the URIs written with the query’s prefix.""")


@slide_fn
def p3_join(C, O):
    out = O["3.2"]
    assert out.count("Christopher Nolan") == 3 and "(5 rows)" in out, out
    body = f'''
<div class="cols">
{panel_code(C["3.2"].split(chr(10)), lang="sparql", cls="grow")}
<div class="stack" style="width:760px">
{panel_out(out, cls="fragment", label="Output · 3.2")}
<p class="note fragment">Three times: a row is one match of the whole pattern, and Nolan’s node matches with each of his three films.</p>
</div>
</div>'''
    return slide("p3-join", eyebrow=P3, tags=[run("3.2"), ASK],
                 title="Nolan’s name is stored once. How many times is it in the result?", body=body, notes="""
Ask first. Some say once, because Part 1 showed that the graph stores his name once. The result has it three times: a row is one match of all three patterns, and Nolan’s node is in three matches, one with each of his films.

The join is the shared variable: ?film is in the first two patterns, so the title and the director must belong to the same film; ?person is in the last two, so the name is the director’s. The next slide writes the same query in SQL.""")


# 3.2's pattern (top row) and one of its five matches (bottom row), each variable above its value
COLS = [160, 665, 1163, 1568]
SHAPE_NODES = {"vd": Node("?director", COLS[0], 50, kind="var"), "vp": Node("?person", COLS[1], 50, kind="var"),
               "vf": Node("?film", COLS[2], 50, kind="var"), "vt": Node("?title", COLS[3], 50, kind="var"),
               "d": Node('"Denis Villeneuve"', COLS[0], 330, kind="literal"),
               "p": Node("ex:person_nm0898288", COLS[1], 330), "f": Node("ex:film_tt1160419", COLS[2], 330),
               "t": Node('"Dune"', COLS[3], 330, kind="literal")}
SHAPE_EDGES = [("vp", "vd", "ex:hasName", {"style": "var"}), ("vp", "vf", "ex:directed", {"style": "var"}),
               ("vf", "vt", "ex:hasTitle", {"style": "var"}),
               ("p", "d", "ex:hasName"), ("p", "f", "ex:directed"), ("f", "t", "ex:hasTitle"),
               ("vd", "d", "", {"style": "bind", "head": False}), ("vp", "p", "", {"style": "bind", "head": False}),
               ("vf", "f", "", {"style": "bind", "head": False}), ("vt", "t", "", {"style": "bind", "head": False})]


@slide_fn
def p3_shape(C, O):
    match = {(SHAPE_NODES[a].text, pred, SHAPE_NODES[b].text) for a, b, pred, *_ in SHAPE_EDGES[3:6]}
    assert match <= graph_triples("catalogue.ttl"), match
    assert "Denis Villeneuve" in O["3.2"] and "Dune" in O["3.2"]
    body = f'''
{draw(SHAPE_NODES, SHAPE_EDGES, 1664, 370, "The pattern of 3.2, and one of its matches: " + alt_text(SHAPE_EDGES[:6], SHAPE_NODES))}
{legend([("var", "the pattern: triples with variables"), ("", "the graph"), ("bind", "the value each variable takes")])}
<p class="note">A match puts a node of the graph under each variable, so that every arrow of the pattern is an arrow of the graph. 3.2 found five matches, one for each film; three of them have Nolan under ?person.</p>'''
    return slide("p3-shape", eyebrow=P3, title="A pattern, and one of its matches", body=body, notes="""
The pattern of 3.2 is a small graph too: four nodes, three of them variables, and three arrows. To match it, the query engine puts a node or a value of the data under each variable so that every arrow of the pattern is an arrow of the data. Here is one match, the one for Dune: Villeneuve under ?person, the film under ?film, and their name and title under the other two.

A shared variable is a node that two arrows of the pattern meet at: ?film has two arrows, so the title and the director must belong to the same film. That is the join. Each match is one row of the result: 3.2 found five, one for each film, and three of them have Nolan under ?person.""")


@slide_fn
def p3_sql(C, O):
    assert _sql_rows() == _rows(O["3.2"]), (_sql_rows(), _rows(O["3.2"]))
    rules = [("one triple pattern", "one copy of the table: t1, t2, t3"),
             ("a variable in two patterns", "a join condition: ?film is t1.s and t2.o"),
             ("a URI in a pattern", "a condition on a column: t2.p = 'ex:directed'")]
    width = max(len(a) for a, _ in rules) * 14.4 + 8
    rows_html = "".join(f'<div class="ans"><p class="mono filled" style="width:{width:.0f}px">{esc(a)}</p>'
                        f'<p class="why">{esc(b)}</p></div>' for a, b in rules)
    body = f'''
<p class="note">Store every triple as a row of one table, triples(s, p, o). Then 3.2 is this SQL query, and it gives the same five rows:</p>
{panel_code(SQL.strip(chr(10)).split(chr(10)), lang="sql")}
<div class="out"><p class="label">From SPARQL to SQL</p>{rows_html}</div>'''
    return slide("p3-sql", eyebrow=P3, title="The same query in SQL, on a table of triples", body=body, notes="""
If you are behind, skip this slide: 3.2’s Answer in the notebook has the same SQL.

Students who know SQL can read a SPARQL pattern as a set of self-joins. Keep every triple as a row of one table with three columns; each triple pattern becomes one copy of the table, a variable used in two patterns becomes a join condition, and a URI or a value in a pattern becomes a condition on a column. On the catalogue’s triples, this SQL gives the same five rows as 3.2.

The past papers ask for this translation: March 2022 (a self-join for two conditions on one subject) and September 2022 (the SQL for a query of seven patterns). SPARQL writes each join as a shared variable; SQL has to name every copy of the table and every condition, which is why the papers say SPARQL is the more natural language for RDF.""")


@slide_fn
def p3_awards(C, O):
    out = O["3.3"]
    assert out.startswith(f"✓ Loaded: catalogue.ttl ({N_CAT} triples) and source_b.ttl ({N_B} triples): "
                          f"{N_MERGED} triples in the merged graph"), out
    assert out.count("Oppenheimer") == 3 and "(3 rows)" in out, out
    body = f'''
<div class="cols">
{panel_code(C["3.3"].split(chr(10)), lang="sparql", cls="grow")}
<div class="stack" style="width:760px">
{panel_out(chr(10).join(_out_lines(out)), label="Output · 3.3")}
<p class="note">The title comes from the catalogue, the award from the data service. On catalogue.ttl alone, the query finds no rows.</p>
</div>
</div>'''
    return slide("p3-awards", eyebrow=P3, tags=[turn("3.3", "3.4"), run("3.3")],
                 title="Which films in our season won an award, and which awards?", body=body, notes=f"""
Your turn: 3.3 and 3.4, about seven minutes; 3.4 has blanks.

The programme team’s first question, answered. --files runs the query on the two files merged, the graph of Part 2: the first time, the load line says {N_CAT} and {N_B} triples, {N_MERGED} in the merged graph. ?a is the award: the object of ex:wonAward and the subject of ex:hasName, so the two patterns meet at the award. Oppenheimer appears three times, once for each award, as Nolan did in 3.2.

This is the answer that the data service’s file gives. Part 4 asks what the result says about the other four films.""")


@slide_fn
def p3_genres(C, O):
    out = O["3.4"]
    assert "(10 rows)" in out and "Dark Knight" not in out, out
    assert "ex:hasGenre  ?g ." in filled(C, "3.4")
    body = f'''
<div class="cols">
<div class="stack grow">
{panel_code(C["3.4"].split(chr(10)), lang="sparql")}
{panel_answer([("?g", "the genre node: the object of ex:hasGenre"),
               ("?g", "the same variable as the subject of ex:hasName: that joins the two patterns")], cls="fragment")}
</div>
<div class="stack" style="width:620px">
{panel_out(chr(10).join(_out_lines(out)), cls="fragment", label="Output · 3.4")}
</div>
</div>'''
    return slide("p3-genres", eyebrow=P3, tags=[run("3.4"), FILL], title="Each film’s genres", body=body, notes="""
The blanks are one variable, twice: the genre node, which is the object of ex:hasGenre and the subject of ex:hasName. Any name will do, as long as it is the same in both.

Two common mistakes show in the output. Two different variables give 150 rows: every film’s genre, with every name in the graph. Writing ?genre in both blanks asks for a genre that is its own name: no results.

The Dark Knight and Lady Bird have genres, but no title in the merged graph, so they are not in the result: a row needs every pattern to match.""")


@slide_fn
def p3_filter(C, O):
    out = O["3.5"]
    assert "(3 rows)" in out and out.index("Barbie") < out.index("Dune"), out
    body = f'''
<div class="cols">
{panel_code(C["3.5"].split(chr(10)), lang="sparql", cls="grow")}
<div class="stack" style="width:560px">
{panel_out(chr(10).join(_out_lines(out)), label="Output · 3.5")}
</div>
</div>
<p class="note">FILTER keeps the matches for which its test is true. The years are numbers (xsd:integer, Part 1), so the test compares numbers; DESC sorts from the largest.</p>'''
    return slide("p3-filter", eyebrow=P3, tags=[turn("3.5", "3.7"), run("3.5")], title="Films since 2015, newest first",
                 body=body, notes="""
Your turn: 3.5 to 3.7, about ten minutes. 3.6 has three mistakes to fix; before they run 3.7, ask the question on its slide.

FILTER tests each match and keeps those for which the test is true. The comparison works on numbers because Part 1 wrote each year with its datatype; a year written as plain text would not compare as a number with 2015. ORDER BY DESC(?year) ?title sorts by year, newest first, then by title for the two films of 2023.""")


@slide_fn
def p3_fix(C, O):
    out, as_is = O["3.6"], O["3.6-as-is"]
    assert _rows(out) == [["Inception"], ["Interstellar"], ["Oppenheimer"]], out
    assert as_is.startswith("SPARQL error: Expected SelectQuery, found 'ex'") and "(line:3, col:8)" in as_is, as_is
    body = f'''
<div class="cols">
<div class="stack grow">
{panel_code(C["3.6"].split(chr(10)), lang="sparql")}
{panel_out(as_is.replace("  (at char", chr(10) + "  (at char"), label="Output · 3.6, as it is")}
<p class="note">line:3 counts from the PREFIX line.</p>
</div>
<div class="stack" style="width:700px">
{panel_answer([("?title", "SELECT names variables; ex:title is a URI"),
               (";", "the next line is another predicate of the same subject; a comma would start another object of ex:hasName"),
               ("?title", "the last pattern: without its ?, title is not a variable")], cls="fragment")}
{panel_out(chr(10).join(_out_lines(out)), cls="fragment", label="Output · 3.6, fixed")}
</div>
</div>'''
    return slide("p3-fix", eyebrow=P3, tags=[run("3.6"), FIX], title="Fix the query: the titles of Nolan’s films",
                 body=body, notes="""
The past papers ask for this in several sittings: the April 2021 mock, September 2022 and September 2024 each give a query that does not work and ask for a correct version. The three mistakes here are of the kinds they use: a name in SELECT where a variable belongs, a comma where a semicolon belongs, and a variable without its ?. The papers also fix a predicate that is not the data’s (dbp:companion for the data’s dbp:companions, the April 2021 mock), a string without its language tag ("Leela" for "Leela"@en, the same question), missing PREFIX lines (September 2022), and SHOW for SELECT with doubled braces (September 2024).

Have them run it first and read the error: the parser stops at the first mistake it finds and names its line and column, counted from the PREFIX line. Fix one mistake at a time, run again, and the error moves on to the next. The fixed query has the name "Christopher Nolan" in the pattern: a constant keeps only the matches with that value, with no FILTER.""")


@slide_fn
def p3_distinct(C, O):
    out = O["3.7"]
    rows = [r[0] for r in _rows(out)]
    assert rows == ["Action", "Biography", "Drama", "Drama", "Science Fiction", "Science Fiction"], rows
    body = f'''
<div class="cols">
{panel_code(C["3.7"].split(chr(10)), lang="sparql", cls="grow")}
<div class="stack" style="width:620px">
{panel_out(chr(10).join(_out_lines(out)), cls="fragment", label="Output · 3.7")}
<p class="note fragment">No: six rows for four genres. A genre that two of Nolan’s films share is in two matches. SELECT DISTINCT ?genre gives each once: four rows.</p>
</div>
</div>'''
    return slide("p3-distinct", eyebrow=P3, tags=[run("3.7"), ASK], title="Will each genre be in the result once?",
                 body=body, notes="""
Ask first. Many say yes: the question is about genres, and there are four. The result has six rows: each of Nolan’s three films has two genres, each film and genre is one match, and Drama and Science Fiction each belong to two of his films. This is 3.2’s lesson again: a row is a match, not a thing.

SELECT DISTINCT ?genre keeps each different row once: four rows. The past papers’ model answers use DISTINCT wherever a value can be reached by more than one match, and the March 2022 mark scheme lists forgetting it as a common mistake.""")


@slide_fn
def p3_steps(C, O):
    steps_ = [("Say what you want, as nodes and arrows", "a film, its title, the person who directed it, that person’s name"),
              ("Write one triple pattern for each arrow", "one variable for each node, in every pattern that the node is in"),
              ("Choose the columns and the order", "<code>SELECT</code> the variables to show; <code>ORDER BY</code>, because rows have no order of their own"),
              ("Check the query, then the rows", "Each variable starts with <code>?</code>. <code>;</code> and <code>,</code> mean what they mean in Turtle. A row is one match, so use <code>DISTINCT</code> where a value can repeat")]
    cards_html = "".join(f'<div class="card"><h3>{esc(a)}</h3><p class="body">{b}</p></div>' for a, b in steps_)
    body = f'<div class="cards four">{cards_html}</div>'
    return slide("p3-steps", eyebrow=P3, title="Writing a query, step by step", body=body, notes="""
If you are behind, skip this slide: it gathers what Part 3 showed into four steps, for the exam.

A way to write a query in the exam, or here: first say what you want as nodes and arrows; a sketch of the path helps. Then write one triple pattern per arrow, with one variable per node, used again wherever the node appears: that is the join. Then choose the columns and the order. Last, check the query against the rules of 3.6, and the rows against the data: each row is one match, so a value can repeat, and DISTINCT removes the repeats.

Part 4 deals with what this part left out: facts that are missing, and questions that follow several links.""")
