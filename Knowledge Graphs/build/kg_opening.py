"""Knowledge Graphs code-along: the notebook's title and setup cells, and the opening slides."""
from kit import (SLIDES, CELLS, SECTIONS, slide_fn, md, code, expect, panel_code, turn, ASK, FILL, slide, esc)
from kg_data import helpers_files, lines_of, find_line, FILES, TEXT
from kg_helpers import HELPERS_SRC

NAME = "code-along-knowledge-graphs"
COLAB_URL = ("https://colab.research.google.com/github/sreent/data-management-intro/"
             f"blob/main/Knowledge%20Graphs/{NAME}.ipynb")
XML_LECTURE_QUOTE = "the films become a graph, in RDF, where each person is one node, whatever the number of films."
TIME = [("", "Opening: Lantern’s three sources, and where RDF is used today", 10),
        ("1", "Facts as triples: one film from the catalogue, written in RDF", 25),
        ("2", "One graph from two sources, and the vocabulary they share", 25),
        ("", "Break", 30),
        ("3", "Questions as graph patterns: SPARQL on the merged graph", 30),
        ("4", "Missing facts and longer paths", 30),
        ("", "Break", 30),
        ("5", "Facts from Wikidata: Linked Data, and publishing the programme", 45),
        ("", "Close: back to the question; a graph, tables or a tree", 15)]
assert sum(m for _, _, m in TIME) == 240, TIME

CELLS.extend([
    md(f'<a href="{COLAB_URL}" target="_parent"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open In Colab"/></a>'),
    md(r'''
# Code-Along — Knowledge Graphs: Lantern's Film Season

This notebook goes with the Knowledge Graphs lecture. Each step on a slide has a number, such as **▶ 1.2**; the cell with the same heading here is the one to run. Run the cells in order, from the top.

**Lantern** is a small independent cinema in Singapore, made up for this lecture. For its next season, its programme team wants to answer questions about the films and the people in them. The facts are in three places that do not share a schema: Lantern's own catalogue, `films.xml`, the file of films from XML for Contracts; a file of genres and awards from a film data service that Lantern buys data from; and Wikidata, the public knowledge graph. You are Lantern's developer. You put the facts together in one graph, in RDF, and ask questions across all of it with SPARQL.

- **Part 1** writes one film from the catalogue as facts, triples, in Turtle; then the whole catalogue.
- **Part 2** joins the catalogue and the data service's file into one graph, and reads the vocabulary they share.
- **Part 3** asks the merged graph questions with SPARQL: patterns, joins and counts.
- **Part 4** deals with facts that are missing, and with questions that follow several links.
- **Part 5** brings in facts from Wikidata, and publishes Lantern's programme for search engines.
- **The close** answers today's question, and asks when a graph suits the data better than tables or a tree.
- **After the lecture:** the **practice** at the end, with questions in the style of the past papers.

**How the code-along works**

- The slides tell the story. A few times in each part, a slide marked **Your turn** starts a short block of cells to run. Each block has a heading here, such as *Your turn: 1.1–1.2*, and each cell's heading matches the step number on the slide.
- Some cells ask a question under **Before you run**. Write your answer down, then run the cell.
- Some cells have blanks, `___`, under **Fill in the blanks**: the part of the Turtle or the query that the step is about. Work it out, then run the cell; while a blank is left, the cell only prints a reminder. Stuck? The collapsed **Answer** under the cell has the completed code, and why.
- One cell, in Part 3, has mistakes to fix, as the past papers ask: **Fix the query**. Run it, read the error, fix one mistake at a time, and run it again.
- Under each cell, an **Expected** line or a collapsed **Answer** tells you what you should see. The slides show the results we discuss.

**If you fall behind, or Colab restarts:** run the two Setup cells again. They write every file the lecture uses, except the files that your own steps write, such as `interstellar.ttl` in 1.3 and `converted.ttl` in 1.6. So you can go on from where the class is.

**Time budget:** Opening and setup ~10 min | Part 1 ~25 min | Part 2 ~25 min | Break 30 min | Part 3 ~30 min | Part 4 ~30 min | Break 30 min | Part 5 ~45 min | Close ~15 min | **Total 4 h, including two breaks** | After the lecture: about an hour and a half of practice

**Tools required:** Google Colab, with Python's `rdflib`, and the `%%sparql` magic of `cellspell` for the queries

**Words used today**

| Word | Means |
|---|---|
| triple | one fact in three parts: a subject, a predicate and an object |
| subject, predicate, object | what the fact is about; the property; its value, or the thing it points to |
| RDF | Resource Description Framework: the model that writes data as triples |
| URI | a name for one thing, written like a web address: `http://example.org/movie#film_tt1160419` |
| literal | a value, such as text, a number or a date: `"Dune"`, `"2021"^^xsd:integer` |
| datatype | the kind of value that a literal holds, written after `^^`: `xsd:integer`, `xsd:date` |
| language tag | the language of a text literal, written after `@`: `"Dune"@en` |
| graph | a set of triples: the subjects and objects are its nodes, and the predicates its edges |
| Turtle | a way of writing RDF for people to read, with prefixes, `a`, `;` and `,` |
| prefix | a short name for the start of a URI: `ex:` stands for `http://example.org/movie#` |
| N-Triples, JSON-LD | two other ways of writing the same triples: one triple per line with every URI in full; JSON, with `@id` for the subject |
| blank node | a node with no URI, written `[ ... ]` in Turtle |
| class, property | a kind of thing, such as `ex:Film`; a kind of link or value, such as `ex:directed` |
| subclass | a class inside another: every member of `ex:Director` is in `ex:Person` |
| ontology | the file that says which classes and properties a graph uses, and what they mean |
| domain, range | the class of a property's subjects; the class, or datatype, of its objects |
| inference | adding the facts that a vocabulary's rules imply, such as "every director is a person" |
| open world | a fact that is not in the graph is not known to be false: it may just be missing |
| SPARQL | the query language for RDF |
| pattern, variable | a triple with `?variables` in it; a query finds every way to match its patterns |
| binding | one row of a query's results: a value for each variable |
| property path | a chain of predicates in one step of a pattern, such as `ex:directed/ex:hasGenre` |
| Wikidata | the public knowledge graph; `wd:Q…` names an item, and `wdt:P…` a property |
| endpoint | a web address that answers SPARQL queries |
| Linked Data | data published with URIs that a program can look up, and links to other data |
| link | a triple whose subject and object belong to two different datasets, such as `owl:sameAs` |
| schema.org | the vocabulary that web pages use to describe films, events and products for search engines |

---

## Setup

Run these two cells now, while the opening slides are on. They take about a minute.

**Cell 1 — Install `rdflib` and the `%%sparql` magic:**
'''),
    code(r'''
# Knowledge Graphs: Code-Along
!pip install -q "cellspell[sparql] @ git+https://github.com/sreent/jupyter-query-magics.git" rdflib
%load_ext cellspell.sparql
''', label="setup-1", test=r'''
%load_ext cellspell.sparql
'''),
    expect("`✓ sparql spell loaded — %sparql, %%sparql`"),
    md("**Cell 2 — Helpers** (run it once; you don't need to read it):"),
    code(r'''
#@title Cell 2 — Helpers (run once; no need to read)
from pathlib import Path

# The files the lecture uses, from the course repository's resources/ folder: movie-kg/films.xml and
# movie-kg/lantern/. Running this cell writes them afresh, into Colab's working folder.
''' + helpers_files() + r'''

for name, text in FILES.items():
    Path(name).write_text(text, encoding="utf-8")

# A cell that still has blanks (three underscores) prints a reminder instead of running
BLANK = "_" * 3

def _blanks_first(lines):
    if any(BLANK in line for line in lines):
        return [f"print('This cell still has blanks ({BLANK}). Fill them in, then run it again.')\n"]
    return lines

_shell = get_ipython()
_shell.input_transformers_cleanup[:] = [t for t in _shell.input_transformers_cleanup
                                        if getattr(t, "__name__", "") != "_blanks_first"]
_shell.input_transformers_cleanup.append(_blanks_first)
''' + HELPERS_SRC + r'''
print(f"Helpers ready: {len(FILES)} files written.")
''', label="setup-2", form=True),
    expect(f"`Helpers ready: {len(FILES)} files written.`"),
])

SECTIONS["s0"] = {"description": "Opening: Lantern’s three sources, where RDF is used today, and the plan",
                  "start": "cover"}


def dune_lines():
    """Dune's triples as dune.ttl writes them: the file without its comment and prefix lines."""
    return [l for l in lines_of("dune.ttl", find_line("dune.ttl", "ex:film_tt1160419"))]


@slide_fn
def cover(C, O):
    film = dune_lines()[:3]
    assert film[0].startswith("ex:film_tt1160419") and film[-1].endswith("."), film
    body = f'''
<div class="cover-grid">
<div class="cover-text">
<div class="bar"></div>
<p class="eyebrow">Data Models · Code-along lecture</p>
<h1>Knowledge Graphs</h1>
<p class="sub">Write facts as RDF triples, join them across sources, and ask questions with SPARQL</p>
<p class="byline">Tarapong Sreenuch</p>
</div>
{panel_code(film, lang="turtle", cls="cover-code")}
</div>'''
    return slide("cover", body=body, cls="opener", footer=False, notes="""
Today’s case is Lantern, a small independent cinema in Singapore, made up for the lecture, planning its next season. Its facts about films are in three places that share no schema: its own catalogue (films.xml, the file of films from XML for Contracts), a film data service’s genres and awards, and Wikidata. Today we write those facts as RDF triples, join them in one graph, and ask questions across it with SPARQL. On the right is the first film of the catalogue, Dune, as three facts.

For a colleague covering this class. XML for Contracts is the lecture before this one: a company, Kopi Tech, had to send its invoices as XML that meets a schema someone else publishes, and its Part 3 practised XPath on films.xml. Document Modelling is the lecture on JSON documents in MongoDB, for a ride-hailing company, RideLink. Property Graphs is the lecture after this one. “The textbook” is the course textbook (folder “course-textbook”): its Chapter 8 is RDF and Knowledge Graphs and its Chapter 9 is SPARQL, on the same films and the same ex: vocabulary as today. The past papers cited by sitting, such as March 2024 or the October 2025 mock, are in the folder “past-exam-papers”, one folder per sitting, each with a solution sheet; study-resources/exam-topics-analysis.md counts which topics each sitting asks.""")


@slide_fn
def how(C, O):
    body = f'''
<p class="note">Open <b>{NAME}.ipynb</b> in Colab now and run the two Setup cells. They take about a minute.</p>
<p class="note">Where: github.com/sreent/data-management-intro, folder “Knowledge Graphs”, then the Open in Colab button at the top of the notebook.</p>
<div class="cards four">
<div class="card">{turn("1.1", "1.2")}<h3>Run in short blocks</h3><p class="body">A “Your turn” slide starts a block: a few cells to run. ▶ 1.2 is the cell headed ▶ 1.2. Between blocks, just listen.</p></div>
<div class="card">{ASK}<h3>Answer, then run</h3><p class="body">Some cells ask a question first. Write your answer down, then run the cell and compare.</p></div>
<div class="card">{FILL}<h3>Work it out, then run</h3><p class="body">Some cells have blanks, ___, or a mistake to fix: the Turtle or the query the step is about. Stuck? Open the Answer under the cell.</p></div>
<div class="card"><h3>Fell behind?</h3><p class="body">Run the Setup cells again: they write every file the lecture uses, except the ones your own steps write. The slides show each block’s results too.</p></div>
</div>'''
    return slide("how", eyebrow="Before we start", title="How the code-along works", body=body, notes=f"""
Before the lecture, post the notebook’s Colab link on the course page: {COLAB_URL}

Give them a minute for Setup: cell 1 installs rdflib, the Python library for RDF, and the %%sparql magic; cell 2 writes the files, and the helper functions that print triples.

It works as in the other code-along lectures: the slides, then a short block of cells, then we talk about the results. Some cells have blanks, and each blank is the point of its step: a URI, a value, a pattern. If someone’s Colab fails, they can follow the slides, which show each result we talk about. Today is four hours, with two breaks.""")


@slide_fn
def question(C, O):
    body = f'''
<div class="cols">
<div class="grow stack">
<p class="eyebrow">In XML for Contracts</p>
<p class="lede">films.xml held five films as a tree: each film holds its director and its cast, so a person in two films appears in the file twice.</p>
</div>
<div class="card quote">
<p class="label">XML for Contracts, last slide</p>
<p class="quote-text">“… {esc(XML_LECTURE_QUOTE)}”</p>
</div>
</div>
<p class="eyebrow">Today’s question</p>
<h2 class="statement">Lantern’s film facts are in three places that do not share a schema. How does it put them together, and ask one question across all three?</h2>'''
    return slide("question", body=body, cls="opener", notes="""
In XML for Contracts, films.xml was a tree: each film holds its director and its cast, so Timothée Chalamet, who is in two of the five films, appears twice. That suits a file that travels whole. It suits facts that several sources share less well.

Today the facts come from three places that nobody designed together. Parts 1 and 2 answer the first half of the question: write the facts in one model, RDF, and join two sources. Parts 3 to 5 answer the second half: ask questions across the joined graph with SPARQL, then reach out to Wikidata.""")


@slide_fn
def sources(C, O):
    rows = [
        ("films.xml", "Lantern", "XML", "five films, each with its director and cast, and their IMDb ids"),
        ("source_b.ttl", "a film data service", "RDF, in Turtle", "genres for seven films; three awards, all won by one film"),
        ("Wikidata", "its editors; anyone can read it", "RDF, queried with SPARQL",
         "people’s birthplaces and birth dates; titles in many languages"),
    ]
    trs = "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td><td>{esc(c)}</td><td>{esc(d)}</td></tr>" for a, b, c, d in rows)
    body = ('<table class="t">'
            '<tr class="thead"><th style="width:17%">Source</th><th style="width:20%">Kept by</th>'
            '<th style="width:20%">Written in</th><th>What it holds</th></tr>' + trs + "</table>"
            '<div class="cols">'
            '<div class="card grow"><p class="label">The programme team asks</p>'
            '<ul class="list"><li>Which films in our season won an award, and which?</li>'
            '<li>Which actors are in films by two of our directors?</li>'
            '<li>Where was each of our directors born?</li></ul></div>'
            '<p class="note" style="width:560px">No single source can answer any of the three. The sources share no schema: what they can share is names, one name for each film and each person.</p>'
            '</div>')
    return slide("sources", eyebrow="The problem", title="Lantern’s film facts are in three places", body=body, notes="""
Lantern’s catalogue is films.xml, the file from XML for Contracts: five films, with their directors and casts, and the IMDb id of each film and each person. A film data service, which Lantern pays for, sends genres and awards as RDF, in a file called source_b.ttl. It covers seven films, two of them not in Lantern’s catalogue, and three awards, all of them Oppenheimer’s. Wikidata is the public knowledge graph: anyone can read it and query it.

The three questions are examples of what the season’s team asks. The first needs the catalogue and the data service; the second needs the catalogue only, but follows links across films; the third needs Wikidata. Keep them on the board: the close comes back to them.""")


@slide_fn
def where(C, O):
    rows = [
        ("Public data", "Wikidata", "a knowledge graph that anyone can query with SPARQL, at query.wikidata.org. "
                                     "The past papers query it (March 2022, September 2024)"),
        ("Web pages", "schema.org, in JSON-LD", "a page describes its film, event or product for search engines. "
                                                "JSON-LD was on 41% of pages in 2024, up from 34% in 2022 (Web Almanac)"),
        ("Libraries and concert halls", "BIBFRAME; Carnegie Hall’s data",
         "the Library of Congress’s RDF standard for library records, to replace MARC; Carnegie Hall publishes data "
         "about its concerts as RDF, with a SPARQL endpoint. The past papers use both"),
    ]
    trs = "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td><td>{esc(c)}</td></tr>" for a, b, c in rows)
    body = ('<table class="t">'
            '<tr class="thead"><th style="width:22%">Where</th><th style="width:24%">What</th>'
            '<th>Now</th></tr>' + trs + "</table>"
            '<p class="note">RDF is used where data from many sources has to join up without one owner: each source keeps its own data, and shared names join it.</p>')
    return slide("where", eyebrow="Background", title="Where RDF is used today", body=body, notes="""
Wikidata is the knowledge graph behind Wikipedia’s facts; its data is free to reuse, and its query service answers SPARQL at query.wikidata.org. The March 2022 and September 2024 papers each have a whole question on it.

Web pages: schema.org is a vocabulary that search engines agreed on, and JSON-LD is a way of writing RDF as JSON inside a web page. The HTTP Archive’s Web Almanac 2024, chapter “Structured Data”, says JSON-LD was “implemented on 41% of pages”, “increasing from 34% in 2022 to 41% in 2024”. Google documents schema.org Movie data for its film carousel in search results (Google Search Central, “Movie carousel (Movie) structured data”). Part 5 writes Lantern’s programme that way.

Libraries and archives: BIBFRAME is the Library of Congress’s Linked Data standard for library records, meant to replace MARC; the October 2025 mock asks about the move. Carnegie Hall publishes data about its concerts as RDF, with a SPARQL endpoint; the March 2024 paper is built on it, and September 2021 counts triples from it.""")


@slide_fn
def plan(C, O):
    trs = []
    for part, what, mins in TIME:
        cls = ' class="band"' if what == "Break" else ""
        trs.append(f"<tr{cls}><td>{part}</td><td>{esc(what)}</td><td>{mins}</td></tr>")
    body = ('<table class="t">'
            '<tr class="thead"><th style="width:10%">Part</th><th style="width:76%">What</th>'
            '<th style="width:14%;text-align:right">Minutes</th></tr>'
            + "".join(trs) + "</table>")
    return slide("plan", eyebrow="Plan", title="Plan for today", body=body, notes="""
Three blocks of an hour, with two breaks of thirty minutes: four hours in all. The first block writes facts as triples and joins two sources into one graph. The second asks that graph questions in SPARQL. The third goes out to the public graph, Wikidata, and answers today’s question.""")
