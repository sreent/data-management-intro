"""Knowledge Graphs code-along, Part 5 — Facts from Wikidata: Linked Data, and publishing the programme."""
from rdflib import OWL

from kit import (CELLS, SECTIONS, slide_fn, md, code, block, step, expect, answer, blank_code, fill_answer,
                 fill, filled, panel_code, panel_answer, panel_out, recap, turn, run, ASK, FILL, slide, esc)
from kg_data import CATALOGUE, SOURCE_B, WIKIDATA, DIRECTOR_IDS, EX, WD, WDT
from kg_draw import Node, draw, alt_text, legend
from kg_part3 import _out_lines, _rows

P5 = "Part 5 · Facts from Wikidata"
ENDPOINT = "https://query.wikidata.org/sparql"
N_CAT, N_B, N_WD = len(CATALOGUE), len(SOURCE_B), len(WIKIDATA)
WD_PREFIXES = """PREFIX wd:   <http://www.wikidata.org/entity/>
PREFIX wdt:  <http://www.wikidata.org/prop/direct/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>"""
IDS = '  VALUES ?imdb { "nm0634240" "nm0898288" "nm1950086" }'

NAMES = f'''
%%sparql --file wikidata.ttl
{WD_PREFIXES}

SELECT ?imdb ?person ?name WHERE {{
{IDS}
  ?person  wdt:P345    ?imdb ;
           rdfs:label  ?name .
  FILTER (LANG(?name) = "en")
}}
ORDER BY ?imdb
'''
BORN = f'''
%%sparql --file wikidata.ttl
{WD_PREFIXES}

SELECT ?imdb ?born WHERE {{
{IDS}
  ?person  wdt:P345    ?imdb ;
           wdt:P19     ?place .
  ?place   rdfs:label  ?born .
  FILTER (LANG(?born) = "en")
}}
ORDER BY ?imdb
'''
BORN_1970 = (BORN.replace("           wdt:P19     ?place .", "           wdt:P19     ?place ;\n           wdt:P569    ?dob .")
             .replace('  FILTER (LANG(?born) = "en")', '  FILTER (LANG(?born) = "en")\n  FILTER (YEAR(?dob) < 1970)'))
assert BORN_1970.count("?dob") == 2, BORN_1970
assert [(str(r[0]), str(r[1])) for r in WIKIDATA.query(BORN_1970.split("\n", 2)[2])] == [("nm0898288", "Gentilly")]
CANADA = f'''
%%sparql --file wikidata.ttl
{WD_PREFIXES}

SELECT ?imdb WHERE {{
{IDS}
  ?person  wdt:P345  ?imdb ;
           wdt:P19   wd:Q16 .
}}
'''
CANADA_PATH = f'''
%%sparql --file wikidata.ttl
{WD_PREFIXES}

SELECT ?imdb WHERE {{
{IDS}
  ?person  wdt:P345           ?imdb ;
           wdt:P19/wdt:P131*  wd:Q16 .
}}
'''
LINKS = '''
%%writefile links.ttl
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix ex:  <http://example.org/movie#> .
@prefix wd:  <http://www.wikidata.org/entity/> .

ex:person_nm0634240  owl:sameAs  wd:Q25191 .
ex:person_nm0898288  owl:sameAs  wd:Q548823 .
ex:person_nm1950086  owl:sameAs  wd:Q271967 .
'''
LINKS_PIECES = ["wd:Q548823", "ex:person_nm1950086"]
LINKS_BLANKS = (LINKS.replace("owl:sameAs  wd:Q548823 .", "owl:sameAs  ___ .")
                .replace("ex:person_nm1950086  owl:sameAs", "___  owl:sameAs"))
ALL_THREE = '''
%%sparql --files catalogue.ttl,source_b.ttl,links.ttl,wikidata.ttl
PREFIX ex:   <http://example.org/movie#>
PREFIX owl:  <http://www.w3.org/2002/07/owl#>
PREFIX wdt:  <http://www.wikidata.org/prop/direct/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?title ?director ?born ?award WHERE {
  ?film    ex:hasTitle  ?title .
  ?person  ex:directed  ?film ;
           ex:hasName   ?director ;
           owl:sameAs   ?wd .
  ?wd      wdt:P19      ?place .
  ?place   rdfs:label   ?born .
  FILTER (LANG(?born) = "en")
  OPTIONAL { ?film ex:wonAward ?a . ?a ex:hasName ?award }
}
ORDER BY ?title ?award
'''
SERVICE_Q = f'''
%%sparql --files catalogue.ttl,links.ttl
PREFIX ex:   <http://example.org/movie#>
PREFIX owl:  <http://www.w3.org/2002/07/owl#>
PREFIX wdt:  <http://www.wikidata.org/prop/direct/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?director ?born WHERE {{
  ?person  ex:hasName  ?director ;
           owl:sameAs  ?wd .
  SERVICE <{ENDPOINT}> {{
    ?wd     wdt:P19     ?place .
    ?place  rdfs:label  ?born .
    FILTER (LANG(?born) = "en")
  }}
}}
ORDER BY ?director
'''
PROGRAMME = '''
# Lantern's programme in schema.org's terms, for its web page
PROGRAMME = """
PREFIX ex:     <http://example.org/movie#>
PREFIX owl:    <http://www.w3.org/2002/07/owl#>
PREFIX schema: <http://schema.org/>

CONSTRUCT {
  ?film    a                schema:Movie ;
           schema:name      ?title ;
           schema:director  ?person .
  ?person  a                schema:Person ;
           schema:name      ?name ;
           schema:sameAs    ?wd .
} WHERE {
  ?film    ex:hasTitle  ?title .
  ?person  ex:directed  ?film ;
           ex:hasName   ?name ;
           owl:sameAs   ?wd .
}"""
season = Graph().parse("catalogue.ttl").parse("links.ttl")
programme = season.query(PROGRAMME).graph
print(len(programme), "triples in schema.org's terms")
schema_json(programme, "ex:film_tt1160419", "ex:person_nm0898288")
'''
# The links must be the ones that wikidata.ttl's IMDb ids give
assert {(f"ex:person_{i}", f"wd:{str(q).rsplit('/', 1)[1]}") for i, q in DIRECTOR_IDS.items()} == {
    tuple(l.split()[0:3:2]) for l in LINKS.split("\n") if l.startswith("ex:person_")}

CELLS.extend([
    md(rf'''
---

## Part 5 — Facts from Wikidata: Linked Data, and publishing the programme (~40 min)

The programme team's third question, where each director was born, is in none of Lantern's files. Wikidata has it. Wikidata names each thing with an item, such as `wd:Q25191`, and each property with a P-number, such as `wdt:P19`, place of birth. It also records each person's IMDb id (`wdt:P345`): the ids that Lantern's URIs are built from, and the bridge between the two graphs.

The queries here run on `wikidata.ttl`, {N_WD} triples that Wikidata gave about the three directors on 2027-01-01, so everyone gets the same answer. Each one also runs on Wikidata itself: replace its first line with `%%sparql --endpoint {ENDPOINT}`. Wikidata's editors change it every day, so its answer may differ.

| In a query | Written as | It means |
|---|---|---|
| a list of values | `VALUES ?imdb {{ "nm0634240" "nm0898288" }}` | the values a variable may take |
| the language of a text | `LANG(?name) = "en"`, `LANG(?name) IN ("en", "mul")` | the tag after `@`: `"Denis Villeneuve"@en`; `mul` for a name that is the same in every language, such as `"Christopher Nolan"@mul` |
| a path of places | `wdt:P19/wdt:P131*` | the place of birth, then the places it is in, zero or more steps |
| a link | `owl:sameAs` | the two URIs name the same thing |
| another endpoint | `SERVICE <{ENDPOINT}> {{ ... }}` | match this part of the pattern on that endpoint |
| names, on Wikidata's own endpoint | `SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en,mul" . }}` | fills `?personLabel` with the name of `?person`, in the first of the languages listed that it has; the past papers use it (March 2022, September 2024) |
| new triples | `CONSTRUCT {{ ... }} WHERE {{ ... }}` | a graph made from each match, instead of a table |
'''),
    block("5.1", "5.2", "Lantern's directors on Wikidata"),
    step("5.1", "Find the directors by their IMDb ids",
         body="`VALUES` gives `?imdb` the three directors' ids, from Lantern's catalogue. Each Wikidata item with one "
              "of those ids under `wdt:P345` is a director; `rdfs:label` is its name, in a language.",
         ask="The query looks for three directors' names in English. How many rows does it find?"),
    code(NAMES, label="5.1"),
    answer("**Two.** Christopher Nolan is missing: on Wikidata his name is labelled `mul`, for a name that is "
           "the same in every language, and it has no `en` label, so the `FILTER` drops it. A query written for the "
           "past papers can now miss people: the missing row is a fact stored another way, not a missing person.\n\n"
           "Change the test to `LANG(?name) IN (\"en\", \"mul\")` and run it again: five rows, Nolan once and the "
           "other two twice, because they have both an `en` and a `mul` label with the same text. Those are two "
           "different literals, so even `SELECT DISTINCT` would keep both. `SELECT DISTINCT ?imdb ?person (STR(?name) AS ?text)` "
           "gives three rows: `STR` keeps the text and drops the language."),
    step("5.2", "Where was each director born?",
         body="The programme team's third question. `wdt:P19` is the place of birth, and the place's English name is "
              "its `rdfs:label`. The names of the directors come later, from the catalogue, in 5.6."),
    code(BORN, label="5.2"),
    expect("Three rows: `nm0634240` in the City of Westminster, `nm0898288` in Gentilly, `nm1950086` in Sacramento."),
    md("**Try it:** the past papers test dates with `YEAR()` (September 2024, question 4). `wdt:P569` is the date "
       "of birth. In 5.2, change `wdt:P19 ?place .` to `wdt:P19 ?place ; wdt:P569 ?dob .`, add "
       "`FILTER (YEAR(?dob) < 1970)` under the other `FILTER`, and run it again. Which directors are left?"),
    answer("**One: `nm0898288`, Villeneuve, born in 1967.** Nolan was born in 1970 and Gerwig in 1983, so the test "
           "drops them. `YEAR()` takes the year of a date as a number, so `<` compares numbers, as `>=` compared the "
           "years in 3.5."),

    block("5.3", "5.4", "Places inside places"),
    step("5.3", "Which director was born in Canada?",
         body="`wd:Q16` is Canada. The pattern asks for a director whose place of birth is `wd:Q16`.",
         ask="Denis Villeneuve was born in Gentilly, in Quebec, in Canada. Does the query find him?"),
    code(CANADA, label="5.3"),
    answer("**No**: `(no results)`. His place of birth, `wdt:P19`, is Gentilly (`wd:Q5533651`), and a pattern matches "
           "only the node it names: Gentilly is not `wd:Q16`. Wikidata says that Gentilly is in Canada through a chain "
           "of `wdt:P131` triples, one place inside the next. The March 2022 paper asks this of people born in New "
           "York City: someone born in Queens has `wdt:P19` Queens, not New York City."),
    step("5.4", "Follow the places that Gentilly is in",
         body="`wdt:P19/wdt:P131*` is the place of birth, then `wdt:P131` (located in) zero or more times. The `*` "
              "includes zero steps: a director whose place of birth is Canada itself, `wd:Q16`, would be found too."),
    code(CANADA_PATH, label="5.4"),
    expect("One row: `nm0898288`, Denis Villeneuve. His place of birth, Gentilly, is in Canada five `wdt:P131` "
           "steps up: Gentilly, Bécancour the city, Bécancour the regional county municipality, Centre-du-Québec, "
           "Quebec, Canada."),

    md(r'''
#### Linked Data: names that can be looked up

Tim Berners-Lee's four rules for Linked Data (2006): **1** use URIs as names for things; **2** use HTTP URIs, so that people can look those names up; **3** when someone looks a URI up, send useful information about it, in RDF; **4** include links to other URIs, so that they can find more things. Wikidata keeps all four: `http://www.wikidata.org/entity/Q25191` is a web address, and a program that asks it for Turtle (the HTTP header `Accept: text/turtle`) gets Nolan's triples, where a browser gets a web page. Lantern's `example.org` URIs name nothing on the real web, so rule 2 does not hold for them. 5.5 adds rule 4: a link from each of Lantern's directors to Wikidata.
'''),
    block("5.5", "5.6", "One question across all three sources"),
    step("5.5", "Link Lantern's directors to Wikidata",
         body="`owl:sameAs` says that two URIs name the same thing. `links.ttl` holds one such link for each director: "
              "Lantern's URI for the person, then Wikidata's item for the same person. The IMDb id finds both: "
              "Lantern builds its URIs from it (Part 1), and Wikidata records it under `wdt:P345` (5.1). Nolan's "
              "link is written.",
         task="Villeneuve's Wikidata item, from 5.1's output, and Lantern's URI for Gerwig, whose IMDb id is nm1950086."),
    blank_code(LINKS_BLANKS, label="5.5", answers=LINKS_PIECES, done=LINKS),
    code('check_links("links.ttl")', label="5.5-check"),
    fill_answer("5.5", LINKS_BLANKS, "turtle",
                "Villeneuve's item is `wd:Q548823`: in 5.1's output, the row with his IMDb id, `nm0898288`. "
                "Gerwig's URI is `ex:person_nm1950086`: `ex:person_` and her IMDb id, as Lantern builds every "
                "person's URI. Three triples now join the two graphs: a link is a triple whose subject is in one "
                "dataset and whose object is in another, as Linked Data's fourth rule asks."),
    expect("`Writing links.ttl`, then the check: `✓ links.ttl: all 3 links match the IMDb ids`. A ✗ line says what "
           "to fix: fix it in the cell above, run that cell again, then the check. 5.6–5.8 use `links.ttl`."),
    step("5.6", "Each film, its director, where the director was born, and its awards",
         body="The query runs on the four files: the catalogue for the films and their directors, the data service "
              "for the awards, the links, and `wikidata.ttl` for the birthplaces. `OPTIONAL` keeps the films with no "
              "award (Part 4)."),
    code(ALL_THREE, label="5.6"),
    expect("Seven rows: each film with its director and the director's place of birth, and Oppenheimer three times, "
           "once for each award. This is today's question answered: one query across the three sources. If the load "
           "line says that `links.ttl` is not found, or you see fewer rows, go back to 5.5 and its check."),

    md("### 5.7 · Another way to ask two datasets\n\nIn class, the lecturer runs 5.7 on the screen, as it needs "
       "Wikidata to answer. Run it too, if you like: it needs the internet."),
    step("5.7", "Ask Wikidata itself, inside the query",
         body="`SERVICE` sends part of the pattern to another endpoint: here, Wikidata's. The query runs on "
              "Lantern's files and the links; for each director, Wikidata answers the part in braces."),
    code(SERVICE_Q, label="5.7"),
    expect("Three rows, as in 5.2, with the directors' names from the catalogue. If Wikidata has changed a place's "
           "name since 2027-01-01, this row shows the new one."),
    md(r'''
#### A live query, or a copy?

| | A live query (`SERVICE`, 5.7) | A copy in the graph (`wikidata.ttl`, 5.6) |
|---|---|---|
| Freshness | today's facts, as Wikidata's editors leave them | the facts of the day the copy was made |
| Speed and availability | needs the network, and Wikidata's endpoint to answer; each query waits for it | fast, and works offline |
| Repeatable answers | the answer can change from one day to the next | the same answer every time |

The past papers ask for this judgement: March 2023, question 3(k), a data dump against Linked Data; March 2024, question 2(c), live Linked Open Data against a copy in a relational database.
'''),
    md(r'''
#### Our own vocabulary, or a shared one?

Lantern's `ex:` terms say exactly what its programs need, such as `ex:directed` and `ex:hasTitle`, but only Lantern's own software knows what they mean. schema.org is a vocabulary that search engines agreed on, for films, people, events and places: fewer terms, some less exact, but read by search engines and other sites. Two older shared vocabularies appear in the past papers: FOAF (Friend of a Friend, `http://xmlns.com/foaf/0.1/`) for people, with `foaf:Person`, `foaf:Agent` and `foaf:name`; and Dublin Core (`http://purl.org/dc/terms/`, written `dct:` or `dcterms:`) for documents, with `dct:title`, `dct:creator` and `dct:date`. The April 2021 mock's question 1(h) reads the Music Ontology, which reuses both. The usual answer is both: keep your own terms inside, and publish in the shared ones. Wikidata uses almost only its own properties; Carnegie Hall's data lab reuses others', mainly schema.org's (the March 2024 paper, question 2(d)). A web page carries the programme as JSON-LD, in a `<script type="application/ld+json">` element.
'''),
    block("5.8", "5.8", "Publishing the programme"),
    step("5.8", "Write the programme in schema.org's terms, as JSON-LD",
         body="`CONSTRUCT` makes new triples from each match: here, Lantern's films and directors in schema.org's "
              "terms (`schema:Movie`, `schema:director`, `schema:sameAs`), the vocabulary that search engines read. "
              "`schema_json()` prints two of the nodes as JSON-LD, the way a web page carries them."),
    code(PROGRAMME, label="5.8"),
    expect("`24 triples in schema.org's terms`: each of the five films with its type, name and director, and each "
           "director with theirs and a link to Wikidata. Then Dune's node and Villeneuve's, as JSON. A "
           "`FileNotFoundError` for `links.ttl` means that 5.5 has not run yet: go back to it."),
    md(r'''
### What Part 5 showed

- **Wikidata is a public knowledge graph**: items (`wd:Q…`) and properties (`wdt:P…`), queried with SPARQL. It records IMDb ids, so Lantern's people can be found there.
- **A missing row can be a fact stored another way**: Nolan's name is labelled `mul`, not `en`. Check what a query leaves out.
- **`wdt:P19` is one place; `wdt:P19/wdt:P131*` follows the places it is in.** A pattern matches only the node it names.
- **Links join datasets**: `owl:sameAs` from Lantern's URIs to Wikidata's items, and one query then spans the catalogue, the data service and Wikidata.
- **Two ways to query two datasets**: load both into one graph (5.6), or send part of the query to the other's endpoint with `SERVICE` (5.7).
- **A live query or a copy**: `SERVICE` gives today's facts but needs the network; a copy is fast and repeatable, but dated.
- **Publishing**: `CONSTRUCT` writes the programme in schema.org's terms, and JSON-LD carries it on a web page.
'''),
])

SECTIONS["s5"] = {"description": "Part 5: facts from Wikidata — Linked Data, links, SERVICE and publishing the programme",
                  "start": "p5-title"}


@slide_fn
def p5_title(C, O):
    body = '''
<p class="eyebrow">Part 5 · 40 min</p>
<h1>Facts from Wikidata</h1>
<p class="lede">Linked Data: the public graph, links to it, and Lantern’s programme published for the web.</p>
''' + recap("In Part 4", "A fact that is missing is unknown, not false; a property path follows several links. The "
                         "merged graph knows the season’s films and awards, but not where the directors were born.")
    return slide("p5-title", body=body, cls="opener", notes="""
Part 5 answers the programme team’s third question from Wikidata, links Lantern’s graph to it, answers today’s question in one query across the three sources, and publishes the programme in schema.org’s terms. Four blocks: about seven minutes, six, eight and five; and 5.7, which you run on the screen, about three. The rest is talk. If you are behind, leave 5.8 for after class.""")


@slide_fn
def p5_wikidata(C, O):
    rows = [("wd:Q25191", "an item: Christopher Nolan. Every thing has a Q-number"),
            ("wdt:P345", "a property: IMDb ID. Lantern’s URIs are built from the same ids"),
            ("wdt:P19", "place of birth"),
            ("wdt:P131", "located in: the place that a place is part of"),
            ('"Christopher Nolan"@mul', "a name with its language: @en for English; @mul for a name that is the same in all languages")]
    width = max(len(a) for a, _ in rows) * 14.4 + 8
    rows_html = "".join(f'<div class="ans"><p class="mono filled" style="width:{width:.0f}px">{esc(a)}</p>'
                        f'<p class="why">{esc(b)}</p></div>' for a, b in rows)
    body = f'''
<p class="note">Wikidata is a public knowledge graph: anyone can read it, and its editors keep it. Its facts are triples, queried with SPARQL at query.wikidata.org.</p>
<div class="out"><p class="label">Read it like this</p>{rows_html}</div>
<p class="note">The notebook queries wikidata.ttl: {N_WD} triples that Wikidata gave about the three directors on 2027-01-01. Each query also runs on Wikidata itself, with --endpoint.</p>'''
    return slide("p5-wikidata", eyebrow=P5, title="Wikidata: items, properties and IMDb ids", body=body, notes=f"""
Wikidata is the Wikimedia Foundation’s free knowledge graph: it keeps structured data for Wikipedia and its sister projects, and anyone can edit it. wd: names items and wdt: direct properties; the numbers mean nothing in themselves, so a label gives each a name, in a language.

The bridge to Lantern is wdt:P345, the IMDb ID: Wikidata records the same nm… ids that Lantern built its URIs from. The queries run on a saved copy, wikidata.ttl, so that the class gets the same answers, and so that a busy or changed Wikidata does not stop the lesson; the copy holds Wikidata’s own URIs and properties, and each query names the three directors with VALUES, so each runs unchanged on {ENDPOINT}. Two sittings give a whole question to Wikidata: March 2022 (question 3) and September 2024 (question 4).""")


@slide_fn
def p5_names(C, O):
    out = O["5.1"]
    assert out.startswith(f"✓ Loaded: wikidata.ttl ({N_WD} triples)") and "(2 rows)" in out and "Nolan" not in out, out
    body = f'''
<div class="cols">
{panel_code(C["5.1"].split(chr(10)), lang="sparql", cls="grow")}
<div class="stack" style="width:660px">
{panel_out(chr(10).join(_out_lines(out)), cls="fragment", label="Output · 5.1")}
<p class="note fragment">Two: Nolan is missing. On Wikidata his name is labelled mul, the same in all languages, not en, so the FILTER drops it.</p>
</div>
</div>'''
    return slide("p5-names", eyebrow=P5, tags=[turn("5.1", "5.2"), run("5.1"), ASK],
                 title="Three directors. How many does the query find?", body=body, notes="""
Your turn: 5.1 and 5.2, about seven minutes. Ask the question first.

Reading the query: VALUES gives ?imdb the three directors’ ids, one match for each; LANG(?name) reads the language tag of a name, the part after @.

Everyone says three. The query finds two: Wikidata can give an item one default name for all languages, tagged mul, and Nolan’s name has a mul label and no en one (checked 2027-01-01). The FILTER asks for en, so his row is dropped. The March 2022 solution sheet gets names for question 3(e) in just this way, with FILTER (lang(?personLabel) = "en"); its second way, Wikidata’s label service (SERVICE wikibase:label, which fills ?personLabel with each item’s name in the languages it is given) with "en", now shows Q25191 instead of Nolan’s name (checked the same day). Both need mul: IN ("en", "mul"), or "en,mul".

The point is not Wikidata’s labels: it is that a query returns what matches, and a missing row may be a fact stored another way. The collapsed Answer shows the fix, IN ("en", "mul"), and why it then lists two of the names twice.""")


@slide_fn
def p5_born(C, O):
    out = O["5.2"]
    assert [r[1] for r in _rows(out)] == ["City of Westminster", "Gentilly", "Sacramento"], out
    body = f'''
<div class="cols">
{panel_code(C["5.2"].split(chr(10)), lang="sparql", cls="grow")}
<div class="stack" style="width:620px">
{panel_out(chr(10).join(_out_lines(out)), label="Output · 5.2")}
<p class="note">Nolan, Villeneuve and Gerwig, by their IMDb ids. The place names are labelled en.</p>
</div>
</div>'''
    return slide("p5-born", eyebrow=P5, tags=[run("5.2")], title="Where was each director born?", body=body, notes="""
The programme team’s third question, answered from Wikidata: Nolan in the City of Westminster, Villeneuve in Gentilly, Gerwig in Sacramento. The query uses the IMDb ids, not the names: the names come from Lantern’s catalogue in 5.6, once the two graphs are linked.""")


@slide_fn
def p5_canada(C, O):
    out = O["5.3"]
    assert out.strip() == "(no results)", out
    body = f'''
<div class="cols">
{panel_code(C["5.3"].split(chr(10)), lang="sparql", cls="grow")}
<div class="stack" style="width:660px">
{panel_out(out, cls="fragment", label="Output · 5.3")}
<p class="note fragment">No. His place of birth is Gentilly, wd:Q5533651, and a pattern matches only the node it names. Gentilly is in Canada through a chain of wdt:P131 triples.</p>
</div>
</div>'''
    return slide("p5-canada", eyebrow=P5, tags=[turn("5.3", "5.4"), run("5.3"), ASK],
                 title="Villeneuve was born in Canada. Does the query find him?", body=body, notes="""
Your turn: 5.3 and 5.4, about six minutes. Ask the question first.

Most say yes. The pattern asks for a triple whose object is wd:Q16, Canada, and Villeneuve’s wdt:P19 triple has Gentilly as its object. Wikidata records where Gentilly is with wdt:P131, located in: Gentilly is in Bécancour, which is in Centre-du-Québec, and so on up to Canada.

This is the March 2022 paper’s question 3(b) and (c): people born in New York City, where someone born in Queens has wdt:P19 Queens. Its answer is the path on the next slide.""")


CHAIN = [("v", "wd:Q548823", "Denis Villeneuve"), ("g", "wd:Q5533651", "Gentilly"), ("b1", "wd:Q141542", "Bécancour"),
         ("b2", "wd:Q1019386", "Bécancour"), ("c", "wd:Q764294", "Centre-du-Québec"), ("q", "wd:Q176", "Quebec"),
         ("ca", "wd:Q16", "Canada")]
CHAIN_AT = {"v": (150, 45), "g": (560, 45), "b1": (970, 45), "b2": (1400, 45), "c": (1400, 185), "q": (970, 185),
            "ca": (560, 185)}


@slide_fn
def p5_chain(C, O):
    out = O["5.4"]
    assert [r[0] for r in _rows(out)] == ["nm0898288"], out
    nodes = {k: Node(q, *CHAIN_AT[k], sub=name) for k, q, name in CHAIN}
    edges = [("v", "g", "wdt:P19"), ("g", "b1", "wdt:P131"), ("b1", "b2", "wdt:P131"), ("b2", "c", "wdt:P131"),
             ("c", "q", "wdt:P131"), ("q", "ca", "wdt:P131")]
    for a, b, p in edges:        # every edge is a triple of wikidata.ttl
        pa, pb = nodes[a].text.split(":")[1], nodes[b].text.split(":")[1]
        assert (WD[pa], WDT[p.split(":")[1]], WD[pb]) in WIKIDATA, (a, p, b)
    pattern = C["5.4"].split("\n")[C["5.4"].split("\n").index("SELECT ?imdb WHERE {"):]
    body = f'''
<div class="cols">
<div class="stack grow"><p class="label">5.4 · the pattern</p>{panel_code(pattern, lang="sparql")}</div>
<div class="stack" style="width:520px">
{panel_out(chr(10).join(l for l in _out_lines(out) if l.strip()), label="Output · 5.4")}
</div>
</div>
<div style="margin-top:8px">{draw(nodes, edges, 1664, 230, "Villeneuve’s place of birth and the places it is in: " + alt_text(edges, nodes), cls="fragment")}</div>
<p class="note fragment">wdt:P19, then wdt:P131 five times. Two different places are called Bécancour: the city, and the regional county municipality it is in.</p>'''
    return slide("p5-chain", eyebrow=P5, tags=[run("5.4")], title="Follow the places that Gentilly is in", body=body,
                 notes="""
The path wdt:P19/wdt:P131* follows one P19 edge, then any number of P131 edges: here five, from Gentilly to Canada. The drawing shows the chain as wikidata.ttl has it. Notice the two nodes named Bécancour: Wikidata describes one as a city and the other as the regional county municipality that it is in. Two things with one name, as in Part 1’s two films called Dune.

The * includes zero steps, so the path also finds a person whose place of birth is Canada itself; + would not. The March 2022 solution sheet lists confusing * with + as a common mistake.""")


@slide_fn
def p5_linked(C, O):
    rules = [("1 · Use URIs as names for things", "wd:Q25191 names Christopher Nolan; ex:film_tt1160419 names Dune"),
             ("2 · Use HTTP URIs, which can be looked up", "http://www.wikidata.org/entity/Q25191 is a web address, so people and programs can look the name up"),
             ("3 · Send useful information, in RDF", "when someone looks a URI up: a program that asks for text/turtle gets Nolan’s triples; a browser gets a page"),
             ("4 · Include links to other URIs", "so that more can be found: Wikidata links Nolan to his IMDb id; Lantern will link its people to Wikidata")]
    cards = "".join(f'<div class="card"><h3>{esc(a)}</h3><p class="body">{esc(b)}</p></div>' for a, b in rules)
    body = f'''<div class="cards two">{cards}</div>
<p class="note">A data dump is one big file, fetched whole. Linked Data lets a program follow one URI at a time, as a browser follows links.</p>'''
    return slide("p5-linked", eyebrow=P5, title="Linked Data: names that can be looked up", body=body, notes="""
Tim Berners-Lee’s four rules for Linked Data (2006): use URIs as names; use HTTP URIs so that people can look those names up; when someone looks one up, provide useful information, using the standards such as RDF; and include links to other URIs, so that they can discover more things. Wikidata follows all four: its item URIs are web addresses, and a program that asks for Turtle (an HTTP request with the header Accept: text/turtle) gets the item’s triples instead of the web page. The March 2023 paper’s question 3 asks for exactly that header, and for the benefits of a whole data dump against Linked Data; Linked Data’s principles come up in five of the ten sittings.

Lantern’s own URIs (example.org) are not real web addresses, so rule 2 does not hold for them; a real cinema would use its own domain. The next steps add rule 4: links from Lantern’s people to Wikidata.""")


LINK_NODES = {"film": Node("ex:film_tt15398776", 190, 60), "award": Node("ex:award_bestpicture", 190, 250),
              "nolan": Node("ex:person_nm0634240", 760, 60), "wd": Node("wd:Q25191", 1290, 60, sub="Christopher Nolan"),
              "place": Node("wd:Q179351", 1290, 250, sub="City of Westminster")}
LINK_EDGES = [("nolan", "film", "ex:directed"), ("film", "award", "ex:wonAward", {"style": "b"}),
              ("nolan", "wd", "owl:sameAs", {"style": "link"}), ("wd", "place", "wdt:P19", {"style": "wd"})]


@slide_fn
def p5_links(C, O):
    assert (EX.person_nm0634240, EX.directed, EX.film_tt15398776) in CATALOGUE
    assert (EX.film_tt15398776, EX.wonAward, EX.award_bestpicture) in SOURCE_B
    assert (WD.Q25191, WDT.P19, WD.Q179351) in WIKIDATA and "owl:sameAs  wd:Q25191" in LINKS
    body = f'''
{draw(LINK_NODES, LINK_EDGES, 1664, 310, "Three sources joined by one link: " + alt_text(LINK_EDGES, LINK_NODES))}
{legend([("", "Lantern’s catalogue"), ("b", "the data service"), ("link", "links.ttl"), ("wd", "Wikidata")])}
<p class="note">One link, owl:sameAs, says that Lantern’s URI and Wikidata’s item name the same person. Through it, a query can go from a film’s award to its director’s place of birth.</p>'''
    return slide("p5-links", eyebrow=P5, title="One link joins Lantern’s graph to Wikidata", body=body, notes="""
Four edges from three sources: the catalogue says Nolan directed Oppenheimer, the data service says Oppenheimer won Best Picture, Wikidata says where Q25191 was born. Nothing joins them until a link says that ex:person_nm0634240 and wd:Q25191 are the same person: owl:sameAs. Then a query can follow a path across all three.

owl:sameAs is a strong claim: everything said about one URI is true of the other. The March 2024 paper’s Carnegie Hall data uses skos:exactMatch instead, a looser link for things that match closely enough to use in place of each other. Lantern makes the links from the IMDb ids that both graphs record: 5.5.""")


@slide_fn
def p5_sameas(C, O):
    assert "owl:sameAs  wd:Q548823" in filled(C, "5.5") and O["5.5"].strip() == "Writing links.ttl", O["5.5"]
    assert "ex:person_nm1950086  owl:sameAs  wd:Q271967" in filled(C, "5.5")
    assert O["5.5-check"] == "✓ links.ttl: all 3 links match the IMDb ids", O["5.5-check"]
    body = f'''
<div class="cols">
{panel_code(C["5.5"].split(chr(10)), lang="turtle", cls="grow")}
<div class="stack" style="width:700px">
{panel_answer([("wd:Q548823", "Villeneuve’s item: the row of 5.1 with his IMDb id, nm0898288"),
               ("ex:person_nm1950086", "Gerwig’s URI: ex:person_ and her IMDb id, as Lantern builds every person’s")], cls="fragment")}
{panel_out(O["5.5"] + chr(10) + O["5.5-check"], cls="fragment", label="Output · 5.5, then the check")}
</div>
</div>'''
    return slide("p5-sameas", eyebrow=P5, tags=[turn("5.5", "5.6"), FILL], title="Link Lantern’s directors to Wikidata",
                 body=body, notes="""
Your turn: 5.5 and 5.6, about eight minutes; 5.5 has blanks.

The blanks are found two ways from one IMDb id: Villeneuve’s item from 5.1’s output, the row with his id; and Gerwig’s URI from Lantern’s own rule, ex:person_ and the id. Three triples, one per director. The cell after it checks each link against the IMDb ids, and names a link to fix: a mistyped URI would otherwise lose a row in 5.6 without a word. A real catalogue would make the links with a query over the IMDb ids, as CONSTRUCT does in 5.8; three lines by hand show what a link is.""")


@slide_fn
def p5_all(C, O):
    assert "122 triples in the merged graph" in O["5.6"], O["5.6"]
    lines = C["5.6"].split("\n")
    query = lines[lines.index("SELECT ?title ?director ?born ?award WHERE {"):]
    sources = [("?film ex:hasTitle …", "catalogue.ttl"), ("?person ex:directed … ex:hasName …", "catalogue.ttl"),
               ("?person owl:sameAs ?wd", "links.ttl"), ("?wd wdt:P19 … ?place rdfs:label …", "wikidata.ttl"),
               ("OPTIONAL { … ex:wonAward … }", "source_b.ttl, the data service")]
    width = max(len(a) for a, _ in sources) * 14.4 + 8
    rows_html = "".join(f'<div class="ans"><p class="mono filled" style="width:{width:.0f}px">{esc(a)}</p>'
                        f'<p class="why">{esc(b)}</p></div>' for a, b in sources)
    body = f'''
<div class="cols">
{panel_code(query, lang="sparql", cls="grow")}
<div class="out" style="width:820px"><p class="label">The triples each pattern matches come from</p>{rows_html}</div>
</div>
<p class="note">The first line is %%sparql --files catalogue.ttl,source_b.ttl,links.ttl,wikidata.ttl: 122 triples in one graph, where the links join Lantern’s people to Wikidata’s items.</p>'''
    return slide("p5-all", eyebrow=P5, tags=[run("5.6")], title="One query across all three sources", body=body, notes="""
The query runs on the four files loaded into one graph, 122 triples. Each pattern matches triples from one of them: the titles and the directors from Lantern’s catalogue, the link from links.ttl, the places of birth from wikidata.ttl, and the awards, inside OPTIONAL, from the data service. The variables join them: ?film between the catalogue and the awards, ?wd between the links and Wikidata.""")


@slide_fn
def p5_answer(C, O):
    out = O["5.6"]
    rows = _rows(out)
    assert len(rows) == 7 and ["Dune", "Denis Villeneuve", "Gentilly", ""] in rows, rows
    body = f'''
{panel_out(chr(10).join(_out_lines(out)), label="Output · 5.6")}
<p class="note">Oppenheimer won the Academy Award for Best Picture. Its director, Christopher Nolan, was born in the City of Westminster. No single source holds that row.</p>'''
    return slide("p5-answer", eyebrow=P5, title="Today’s question, answered", body=body, notes="""
Today’s question was how Lantern puts facts from three sources that share no schema together, and asks one question across all three. This is the answer: write each source as triples, give the same things the same names or link them, load them into one graph, and ask with one pattern. Read one row aloud. No source holds it: the catalogue knows the film and its director, the data service the award, Wikidata the place of birth.

The close comes back to what made it work, and to when a graph is not the right model.""")


@slide_fn
def p5_service(C, O):
    out = O["5.7"]
    assert [r[1] for r in _rows(out)] == ["City of Westminster", "Gentilly", "Sacramento"], out
    body = f'''
<div class="cols">
{panel_code(C["5.7"].split(chr(10)), lang="sparql", cls="grow")}
<div class="stack" style="width:620px">
{panel_out(chr(10).join(_out_lines(out)), label="Output · 5.7")}
<p class="note">The same answer as 5.2 and 5.6, without wikidata.ttl: the part in braces ran on Wikidata.</p>
</div>
</div>'''
    return slide("p5-service", eyebrow=P5, tags=[run("5.7")], title="Ask Wikidata itself, inside the query",
                 body=body, notes="""
Run 5.7 yourself, on the screen, about three minutes: it needs Wikidata to answer, and the room need not wait for it. If Wikidata is slow, the slide shows the result.

SERVICE sends the part of the pattern in braces to Wikidata’s endpoint, with the ?wd values that the local part found, and joins the answers back. The March 2024 paper asks for two ways to query two datasets: load both into one store, as 5.6 did with wikidata.ttl, or send part of the query to the other endpoint with SERVICE. The first is fast and repeatable; the second always has Wikidata’s latest facts. The notebook’s table after 5.7 sets the two side by side: freshness, speed and availability, repeatable answers.""")


@slide_fn
def p5_reuse(C, O):
    cards = [("Lantern’s own terms, ex:", "exactly what Lantern needs, such as ex:directed and ex:hasTitle; but only Lantern’s own software knows what they mean"),
             ("A shared vocabulary", "schema.org, for search engines; FOAF, for people (foaf:Agent); Dublin Core, for documents (dct:date). Other software knows them; fewer terms, some less exact"),
             ("Both, with a mapping", "keep ex: inside, and publish in schema.org’s terms: a CONSTRUCT query maps one to the other (5.8)")]
    cards_html = "".join(f'<div class="card"><h3>{esc(a)}</h3><p class="body">{esc(b)}</p></div>' for a, b in cards)
    body = f'''<div class="cards three">{cards_html}</div>
<p class="note">A web page carries the programme as JSON-LD, in a script element of type application/ld+json.</p>'''
    return slide("p5-reuse", eyebrow=P5, title="Our own vocabulary, or schema.org?", body=body, notes="""
If you are behind, give this slide’s point in a sentence: keep your own terms inside, and publish in a shared vocabulary.

Lantern’s ex: vocabulary says exactly what its programs need, but nobody else knows it. schema.org is the vocabulary that search engines agreed on for films, events, people and places; Google documents schema.org Movie data for its film carousel. The usual answer is both: keep your own vocabulary inside, and publish in the shared one. The March 2024 paper’s question 2(d) asks why Wikidata uses almost only its own vocabulary while Carnegie Hall’s data lab reuses others’, mainly schema.org’s, and what each gains; the March 2025 paper’s question 4 reads MusicBrainz’s JSON-LD, written in schema.org’s terms.

JSON-LD is the form web pages use: the Web Almanac found it on 41% of pages in 2024 (the opening’s slide on where RDF is used).""")


@slide_fn
def p5_jsonld(C, O):
    out = O["5.8"]
    assert out.startswith("24 triples in schema.org's terms") and '"@type": "Movie"' in out and '"wd:Q548823"' in out, out
    lines = C["5.8"].split("\n")
    construct = lines[lines.index("CONSTRUCT {"):lines.index('}"""') + 1]
    construct[-1] = "}"
    first_node = out.split("\n}\n", 1)[0] + "\n}"
    body = f'''
<div class="cols">
<div class="stack grow"><p class="label">5.8 · the CONSTRUCT query</p>{panel_code(construct, lang="sparql")}</div>
<div class="stack" style="width:660px">
{panel_out(first_node, label="Output · 5.8, the first of two nodes")}
<p class="note">Lantern’s terms mapped to schema.org’s: ex:hasTitle to schema:name, ex:directed to schema:director, pointing from the film to the person.</p>
</div>
</div>'''
    return slide("p5-jsonld", eyebrow=P5, tags=[turn("5.8", "5.8"), run("5.8")],
                 title="The programme, in schema.org’s terms, as JSON-LD", body=body, notes="""
Your turn: 5.8, about five minutes. If you are behind, show this slide and leave 5.8 for after class.

CONSTRUCT makes a graph instead of a table: for each match of the WHERE part, it writes the triples of the CONSTRUCT part. Here it maps Lantern’s terms to schema.org’s: ex:hasTitle becomes schema:name, ex:directed becomes schema:director (pointing the other way: from the film to the person), and owl:sameAs becomes schema:sameAs, which schema.org defines as the URL of a page that unambiguously indicates the item’s identity, such as its Wikidata entry.

schema_json prints the nodes as JSON-LD: each node is an object, @id its URI, @type its class, and the @context makes the keys short. This is what Lantern would put in its web page; it is the same graph as the Turtle, as Part 1 showed.""")
