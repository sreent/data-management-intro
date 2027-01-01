# Lantern's Film Season — Slide-Ready Seed Data (Knowledge Graphs code-along)

Lantern is a small independent cinema in Singapore, made up for the Knowledge Graphs code-along. Its programme team wants to answer questions about the films of its next season. The facts are in three places that share no schema: Lantern's catalogue, `../films.xml` (the file of films from XML for Contracts); a film data service's genres and awards, `../source_b.ttl`; and Wikidata. The code-along writes the facts as RDF, joins them in one graph, and queries them with SPARQL.

The vocabulary is the textbook's (Chapters 8 and 9): `ex:` is `http://example.org/movie#`, and URIs are built from IMDb ids.

## Files

| File | What it is | Used in |
|------|------------|---------|
| `../films.xml` | Lantern's catalogue: five films, each with its director and cast, with IMDb ids (the XML for Contracts file, unchanged) | Part 1: Dune's entry, then the whole file, converted to triples |
| `dune.ttl` | Dune, the catalogue's first film, written by hand as triples in Turtle: the film, its director and its actor (the role is left out) | Part 1: steps 1.1, 1.2 and 1.5 |
| `catalogue.ttl` | `../films.xml` converted by the rules below | Part 1: step 1.6 converts the file again and checks that it gives the same triples |

The build checks that `catalogue.ttl` is exactly `../films.xml` converted, and that `dune.ttl` is exactly Dune's triples in it.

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
| 1.2 | the 9 triples of `dune.ttl`, one per line, then `9 triples` |
| 1.4 | `✓ interstellar.ttl: all 6 triples match films.xml` |
| 1.5 | the 9 triples as N-Triples, then as JSON-LD, one object for each of the three subjects |
| 1.6 | `converted.ttl: 37 triples, the same as catalogue.ttl`, then Chalamet's 4 triples: one name, two `ex:actedIn` |
