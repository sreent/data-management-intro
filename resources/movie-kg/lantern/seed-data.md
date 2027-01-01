# Lantern's Film Season — Slide-Ready Seed Data (Knowledge Graphs code-along)

Lantern is a small independent cinema in Singapore, made up for the Knowledge Graphs code-along. Its programme team wants to answer questions about the films of its next season. The facts are in three places that share no schema: Lantern's catalogue, `../films.xml` (the file of films from XML for Contracts); a film data service's genres and awards, `../source_b.ttl`; and Wikidata. The code-along writes the facts as RDF, joins them in one graph, and queries them with SPARQL.

The vocabulary is the textbook's (Chapters 8 and 9): `ex:` is `http://example.org/movie#`, and URIs are built from IMDb ids.

## Files

| File | What it is | Used in |
|------|------------|---------|
| `../films.xml` | Lantern's catalogue: five films, each with its director and cast, with IMDb ids (the XML for Contracts file, unchanged) | Part 1: Dune's entry, then the whole file, converted to triples |
| `dune.ttl` | Dune, the catalogue's first film, written by hand as triples in Turtle: the film, its director and its actor (the role is left out) | Part 1: steps 1.1, 1.2 and 1.5 |
| `catalogue.ttl` | `../films.xml` converted by the rules below | Part 1: step 1.6 converts the file again and checks that it gives the same triples; Part 2 merges it with `../source_b.ttl` |
| `../source_b.ttl` | the film data service's file: 6 genres, the genres of 7 films, 3 awards and the film that won them (the file the SPARQL labs download, unchanged) | Part 2: merged with `catalogue.ttl` (2.1–2.2) |
| `../movie_ontology.ttl` | the vocabulary both files use: 6 classes and 9 properties, with `rdfs:subClassOf`, `rdfs:domain` and `rdfs:range` (the file the SPARQL labs download, unchanged) | Part 2: two of its entries (2.3) and its three rules (2.4–2.6) |
| `wikidata.ttl` | 46 triples that Wikidata gave about the three directors on 2027-01-01 (see below) | Part 5: the directors' names and places of birth (5.1–5.4), and the query across all three sources (5.6) |

The build checks that `catalogue.ttl` is exactly `../films.xml` converted, that `dune.ttl` is exactly Dune's triples in it, and that no triple is in both `catalogue.ttl` and `../source_b.ttl`.

## The conversion rules (films.xml to triples)

| In films.xml | In the graph |
|--------------|--------------|
| `<film id="tt…" title="…" year="…">` | `ex:film_tt…` `a ex:Film`, `ex:hasTitle "…"`, `ex:releaseYear "…"^^xsd:integer` |
| `<director id="nm…" name="…"/>` | `ex:person_nm…` `a ex:Director`, `ex:hasName "…"`, `ex:directed ex:film_tt…` |
| `<actor id="nm…" name="…" role="…"/>` | `ex:person_nm…` `a ex:Actor`, `ex:hasName "…"`, `ex:actedIn ex:film_tt…` |
| `role="…"` | not converted yet: it is a fact about an actor in one film, not about the actor or the film |

## Triple counts

| File | Triples |
|------|---------|
| `dune.ttl` | 9: three about each of the film, Denis Villeneuve and Timothée Chalamet |
| `catalogue.ttl` | 37: 15 about the five films, 11 about the three directors, 11 about the three actors |
| `../source_b.ttl` | 36: 12 about the six genres, 15 that give seven films their genres, 6 about the three awards, 3 award wins |
| `../movie_ontology.ttl` | 34: 8 about the six classes, 15 about the five object properties, 11 about the four datatype properties |
| the merged graph (2.1) | 73 = 37 + 36, as no triple is in both files |

Timothée Chalamet is in two films and Cillian Murphy in two, so each appears twice in `../films.xml`; in the graph each is one node, with one name and two `ex:actedIn` edges.

## The two films called Dune (slide "Which Dune?")

| Title | Year | Director | IMDb id | Wikidata item |
|-------|------|----------|---------|---------------|
| Dune | 1984 | David Lynch | tt0087182 | Q114819 |
| Dune | 2021 | Denis Villeneuve | tt1160419 | Q60834962 |

The Wikidata items were found by their IMDb ids (property P345) on 2027-01-01.

## Files that the notebook's own cells write

These are not in this folder: a cell writes each one when it runs.

| File | Written by | What it shows |
|------|------------|---------------|
| `interstellar.ttl` | step 1.3 | the student's own triples for Interstellar and its director; 1.4 checks them against `../films.xml` |
| `converted.ttl` | step 1.6 | `../films.xml` converted by the rules above |

## Checked results (Part 1)

| Step | What it prints |
|------|----------------|
| 1.2 | the 9 triples of `dune.ttl`, one per line, then `9 triples`. The Answer's count to try, Nolan's entry in `catalogue.ttl` (a comma list of three films): `5 triples` |
| 1.4 | `✓ interstellar.ttl: all 6 triples match films.xml` |
| 1.5 | the 9 triples as N-Triples, then as JSON-LD, one object for each of the three subjects |
| 1.6 | `converted.ttl: 37 triples, the same as catalogue.ttl`, then Chalamet's 4 triples: one name, two `ex:actedIn` |

## The merged graph (Part 2)

`../source_b.ttl` gives genres for seven films: Lantern's five, and two that Lantern does not screen, `tt0468569` and `tt4925292`. `../source_a.ttl`, which the code-along does not use, names them: The Dark Knight (2008, directed by Christopher Nolan) and Lady Bird (2017, directed by Greta Gerwig; Wikidata item Q27480769, found by its IMDb id on 2027-01-01). In the merged graph each of the two has only its genres: no title, and no triple that says it is a film.

The three awards are the Academy Awards for Best Picture, Best Director and Best Actor, all linked to Oppenheimer (`tt15398776`) by `ex:wonAward`. Wikidata, checked on 2027-01-01 (property P166, award received), lists all three for the film (Q108839994), at the 96th Academy Awards, in 2024. It also lists Best Actor for Cillian Murphy (Q202589), and Best Director and Best Picture for Christopher Nolan (Q25191).

## The vocabulary's three rules (Part 2)

The notebook's `infer()` applies these rules until they add nothing more. It does not change the graph it reads.

| Rule | When the vocabulary says | and the graph has | it adds |
|------|--------------------------|-------------------|---------|
| subclass | `C rdfs:subClassOf D` | `x a C` | `x a D` |
| domain | `p rdfs:domain C` | `s p o` | `s a C` |
| range | `p rdfs:range C` | `s p o`, where `o` is not a literal | `o a C` |

## Checked results (Part 2)

| Step | What it prints |
|------|----------------|
| 2.1 | `73 triples`, then Dune's 6 triples: `a`, `ex:hasTitle` and `ex:releaseYear` from the catalogue, three `ex:hasGenre` from the data service |
| 2.2 | The Dark Knight's 3 triples: its genres, and nothing else |
| 2.3 | the 3 triples about `ex:hasGenre` (`owl:ObjectProperty`, domain `ex:Film`, range `ex:Genre`), then the 2 about `ex:Director` (`owl:Class`, a subclass of `ex:Person`) |
| 2.4 | `✓ ex:film_tt0468569  a  ex:Film`, added by `ex:hasGenre rdfs:domain ex:Film` |
| 2.5 | `8 new triples`: The Dark Knight and Lady Bird are films (the domain of `ex:hasGenre`), and the six people of the catalogue are persons (the subclass triples) |
| 2.6 | `2 new triples` about Cillian Murphy, once a triple says that he won Best Actor: `a ex:Film`, from the domain of `ex:wonAward`, and `a ex:Person`, from the subclass rule |
| 2.7 | the rules of `movie_ontology.ttl` plus one triple that the cell adds, `ex:directed owl:inverseOf ex:directedBy` (not in the file), on one fact, Villeneuve `ex:directed` Dune: of five statements, iii (`ex:film_tt1160419 a ex:Film`, from the range) and iv (`ex:film_tt1160419 ex:directedBy ex:person_nm0898288`, from `owl:inverseOf`) MUST be true; i and ii swap the domain and the range; v names `ex:film_tt1160418`, one character off Dune's URI, so another node. The marks: ✗ nothing says it, ✗, ✓ from the range, ✓ from `owl:inverseOf`, ✗ |

## Checked results (Part 3)

The queries run with cellspell's `%%sparql`: `--file catalogue.ttl` on the catalogue alone, `--files catalogue.ttl,source_b.ttl` on the merged graph. Each query has an `ORDER BY`, so its rows come in the same order every time.

| Step | What it prints |
|------|----------------|
| 3.1 | `✓ Loaded: catalogue.ttl (37 triples)`, then the five films, URI and title, by title |
| 3.2 | each film's title and director: 5 rows, with Christopher Nolan in three of them |
| 3.3 | the load line for both files (`73 triples in the merged graph`), then Oppenheimer's three awards, one row each; on `catalogue.ttl` alone, `(no results)` |
| 3.4 | 10 rows: each of the five films with each of its genres. The Dark Knight and Lady Bird have no title in the merged graph, so they are not there |
| 3.5 | Barbie and Oppenheimer (2023), then Dune (2021) |
| 3.6 | as given, `SPARQL error: Expected SelectQuery, found 'ex'  (at char 47), (line:3, col:8)`; fixed, Inception, Interstellar and Oppenheimer |
| 3.7 | 6 rows: Action, Biography, Drama, Drama, Science Fiction, Science Fiction; with `SELECT DISTINCT`, 4 |

The build also runs 3.2 as SQL, on one table `triples(s, p, o)` of the catalogue's triples, and checks that it gives the same five rows.

## Checked results (Part 4)

| Step | What it prints |
|------|----------------|
| 4.1 | 7 rows: Barbie, Dune, Inception and Interstellar once each with no award, then Oppenheimer's three awards |
| 4.2 | the four films with no award in the merged graph: Barbie, Dune, Inception, Interstellar |
| 4.3 | one actor in films by two directors: Timothée Chalamet (Dune, by Denis Villeneuve; Interstellar, by Christopher Nolan); without `DISTINCT`, twice |
| 4.4 | the same row, with the path `ex:actedIn/^ex:directed`; without the `^`, `(no results)` |
| 4.5 | on the three files, `107 triples in the merged graph`, then `(no results)`: no file says that anyone is an `ex:Person` |
| 4.6 | the six people of the catalogue, found with `a/rdfs:subClassOf*` |

### The awards that the merged graph does not have (slide "Did any of the four films win an award?")

Wikidata, checked on 2027-01-01 (property P166, award received, with the ceremony from its qualifier P805), lists Academy Awards for three of the four films that have none in the merged graph:

| Film | Wikidata item | Academy Awards that Wikidata lists |
|------|---------------|------------------------------------|
| Inception | Q25188 | 4, at the 83rd Academy Awards: Cinematography, Sound, Sound Editing, Visual Effects |
| Dune | Q60834962 | 2, at the 94th Academy Awards: Cinematography, Original Score |
| Interstellar | Q13417189 | 1, at the 87th Academy Awards: Visual Effects |
| Barbie | (by IMDb id tt1517268) | none on the film itself |

Wikidata's list is not complete either: Dune won six Academy Awards at the 94th ceremony (Cinematography, Film Editing, Original Score, Production Design, Sound and Visual Effects; reported by The Hollywood Reporter and Space.com), and its item lists two. The slide says so, as a second open-world example.

## The Wikidata extract (Part 5)

`wikidata.ttl` holds what Wikidata gave on 2027-01-01 for the three directors, found by the IMDb ids of the catalogue (`wdt:P345`): each director's name (`rdfs:label`, in English or `mul`), date of birth (`wdt:P569`) and place of birth (`wdt:P19`), and each place that a birthplace is in (`wdt:P131`, with its name). Wikidata's data is free to reuse (CC0). It was fetched from https://query.wikidata.org/sparql with this query:

```sparql
PREFIX wdt:  <http://www.wikidata.org/prop/direct/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
CONSTRUCT {
  ?person wdt:P345 ?imdb ; rdfs:label ?name ; wdt:P569 ?born ; wdt:P19 ?place .
  ?p rdfs:label ?pName ; wdt:P131 ?up .
} WHERE {
  VALUES ?imdb { "nm0634240" "nm0898288" "nm1950086" }
  ?person wdt:P345 ?imdb ; wdt:P19 ?place .
  { ?person rdfs:label ?name . FILTER (LANG(?name) IN ("en", "mul")) }
  UNION { ?person wdt:P569 ?born }
  UNION { ?place wdt:P131* ?p . ?p rdfs:label ?pName . FILTER (LANG(?pName) IN ("en", "mul")) }
  UNION { ?place wdt:P131* ?p . ?p wdt:P131 ?up . ?place wdt:P131* ?up }
}
```

| Director | IMDb id | Wikidata item | Name labels | Place of birth, then the places it is in |
|----------|---------|---------------|-------------|------------------------------------------|
| Christopher Nolan | nm0634240 | Q25191 | `mul` only | City of Westminster (Q179351), Greater London (Q23306, the ceremonial county), Greater London (Q23939248, the region), England (Q21), United Kingdom (Q145) |
| Denis Villeneuve | nm0898288 | Q548823 | `en` and `mul` | Gentilly (Q5533651, a sector of the city of Bécancour), Bécancour (Q141542, the city), Bécancour (Q1019386, the regional county municipality), Centre-du-Québec (Q764294), Quebec (Q176), Canada (Q16) |
| Greta Gerwig | nm1950086 | Q271967 | `en` and `mul` | Sacramento (Q18013), Sacramento County (Q108131), California (Q99), United States (Q30) |

Nolan's name has no `en` label on Wikidata: a query that filters names with `LANG(?name) = "en"` finds two of the three directors (5.1). `mul` is Wikidata's code for a default name for all languages; the query service does not use it in place of `en` unless a query asks for it (`IN ("en", "mul")`, or the label service's `"en,mul"`). The live Wikidata may have changed since the extract: each step says how to run its query there.

## Files that the notebook's own cells write (Part 5)

| File | Written by | What it shows |
|------|------------|---------------|
| `links.ttl` | step 5.5 | three `owl:sameAs` links from Lantern's directors to their Wikidata items |

## Checked results (Part 5)

| Step | What it prints |
|------|----------------|
| 5.1 | `✓ Loaded: wikidata.ttl (46 triples)`, then 2 rows: Villeneuve and Gerwig; Nolan is missing (his name is labelled `mul`) |
| 5.2 | 3 rows: nm0634240 City of Westminster, nm0898288 Gentilly, nm1950086 Sacramento. The Try it, with `wdt:P569 ?dob` and `FILTER (YEAR(?dob) < 1970)`: 1 row, nm0898288 Gentilly (Villeneuve, born 1967; Nolan 1970, Gerwig 1983) |
| 5.3 | `(no results)`: no director has `wdt:P19 wd:Q16`. Like 5.1 and 5.2, it names the three directors with `VALUES`, so it runs unchanged on Wikidata: there too, no results (checked 2027-01-01) |
| 5.4 | 1 row: nm0898288, with `wdt:P19/wdt:P131*`; on Wikidata, the same row (checked 2027-01-01) |
| 5.5 | `Writing links.ttl`; then the check, `check_links("links.ttl")`: `✓ links.ttl: all 3 links match the IMDb ids`. With a mistake it names the link to fix without giving the answer, such as `✗ ex:person_nm195086 is not a director in catalogue.ttl …` and `✗ no right link yet for Greta Gerwig.`; with the blanks left, `✗ links.ttl is not written yet …` |
| 5.6 | on the four files, `122 triples in the merged graph`, then 7 rows: each film, its director, the director's place of birth, and its awards (Oppenheimer three times) |
| 5.7 | live, with `SERVICE`: 3 rows, each director's name and place of birth. In class, the lecturer runs it on the screen |
| 5.8 | `24 triples in schema.org's terms`, then Dune's and Villeneuve's nodes as JSON-LD |
