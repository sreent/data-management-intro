# How to read these notes

These notes tell the Knowledge Graphs lecture as a story, for reading after the class, or in its place if you missed it. They give the answer to each question that the lecture asks, a few lines after the question, so they are meant for after the class. The story follows one small cinema, its next film season, and the three places where its facts about films are kept. You meet RDF, SPARQL and Wikidata in the order that the cinema needed them.

You have a part in the story. Imagine that you are the cinema's developer, and that the programme team's questions are yours to answer.

Three kinds of box appear along the way:

- **Before you read on** asks you a question. Stop, and write down your answer before you read the next paragraph, which gives the answer.
- **In the notebook** names the steps of the code-along notebook, `code-along-knowledge-graphs.ipynb`, that do what the section describes. Run them to see it for yourself.
- **In the exam** says how the past papers ask about the idea.

Every file, query and output in these notes comes from the same files as the notebook and the slides. When you run a step, you see what these notes show. A list of the words used, with what they mean, is at the end.

```contents
```

# The programme team's questions

Lantern is a small independent cinema in Singapore, invented for this lecture. It is planning its next season, and you are its developer. Before the programme team writes the season's programme, it wants to know more about the films and the people in them.

The facts are in three places, and nobody designed them to work together:

| Source | Kept by | Written in | What it holds |
|---|---|---|---|
| `films.xml` | Lantern | XML | five films, each with its director and cast, and their IMDb ids |
| `source_b.ttl` | a film data service that Lantern pays | RDF, in Turtle | genres for seven films; three awards, all won by one film |
| Wikidata | its editors; anyone can read it | RDF, queried with SPARQL | people's places and dates of birth; names in many languages |

You have met `films.xml` before. It is the file of films from XML for Contracts, where you read it with XPath. There, each film held its director and its cast, so Timothée Chalamet, who acts in two of the five films, was written in the file twice. XML for Contracts ended with a promise: "the films become a graph, in RDF, where each person is one node, whatever the number of films." This lecture keeps that promise.

The programme team has three questions for you:

- Which films in our season won an award, and which awards?
- Which actors have worked with two of our directors?
- Where was each of our directors born?

Two of the three need more than one source. The awards are in the data service's file, but only the catalogue knows which films are in the season. The places of birth are only on Wikidata. The second question needs the catalogue alone, but it follows links: from an actor to films, and from the films to their directors.

The three sources share no schema. What they can share is names: one name for each film and each person. So the question for this lecture is:

<p class="question">Lantern's film facts are in three places that do not share a schema. How does it put them together, and ask one question across all three?</p>

By the end of these notes, you can answer it in four steps, and say what the answer cannot do.

## What a knowledge graph is

The lecture's title names what you will build. A **knowledge graph** is a set of facts about things, such as films and people, stored as a graph, with a vocabulary that says what its classes and properties mean. Wikidata is one. By Part 5, Lantern has built its own, and linked it to Wikidata.

## Where RDF is used today

RDF, the way of writing facts that this lecture uses, is not only a classroom topic. It is used where data from many sources has to join up without one owner: each source keeps its own data, and shared names join it.

| Where | What | Now |
|---|---|---|
| Public data | Wikidata | a knowledge graph that anyone can query with SPARQL, at query.wikidata.org |
| Web pages | schema.org, in JSON-LD | a page describes its film or event for search engines; the Web Almanac found JSON-LD on 41% of the pages it examined in 2024 [1] |
| Libraries and concert halls | BIBFRAME; Carnegie Hall's data | the Library of Congress's RDF standard for library records; Carnegie Hall publishes data about its concerts as RDF, with a SPARQL endpoint |

> [exam] The past papers query Wikidata (March 2022, March 2024, September 2024) and read Carnegie Hall's data (March 2024). September 2021 counts triples of Carnegie Hall's data.

# Part 1 · Facts as triples

Before you can join anything, the facts need one model. Start with one film.

## Dune as facts

Here is the first film in `films.xml`:

```xml file=films.xml label="films.xml · Dune, the first film"
<film id="tt1160419" title="Dune" year="2021">
  <director id="nm0898288" name="Denis Villeneuve"/>
  <cast>
    <actor id="nm3154303" name="Timothée Chalamet" role="Paul Atreides"/>
  </cast>
</film>
```

The XML says it all at once, as a tree: the film holds its director and its cast. The same entry can also be said as separate facts, each about one thing:

- Film tt1160419 is a film.
- Its title is "Dune".
- It was released in 2021.
- Person nm0898288, Denis Villeneuve, directed it.
- Person nm3154303, Timothée Chalamet, acted in it.

Each fact has three parts: what it is about, a property, and a value or another thing. RDF, the Resource Description Framework, writes every fact this way, as a **triple**: a **subject**, a **predicate** and an **object**. The predicate is the property, so these notes use the two words for the same thing.

One fact is left out: Chalamet's role, Paul Atreides. It is a fact about Chalamet in this film, not about Chalamet alone or about the film alone, so one triple cannot hold it. Part 2 comes back to it.

## Which Dune?

Two films are called Dune:

| Title | Year | Director | IMDb id |
|---|---|---|---|
| Dune | 1984 | David Lynch | tt0087182 |
| Dune | 2021 | Denis Villeneuve | tt1160419 |

A program that joined two sources on the title would join facts about different films. A title is a string, and this one names two films. So Lantern names each film with a **URI**, built from its IMDb id: `ex:film_tt1160419`. That is short for `http://example.org/movie#film_tt1160419`, and it names one film only. A person's URI is built the same way: `ex:person_nm0898288` is Villeneuve.

The film data service builds its URIs the same way, so the same film has the same URI in both files. Part 2 joins the two files on it. One more thing about these names: `example.org` is a domain kept for examples, so Lantern's URIs name nothing on the real web. Part 5 meets URIs that do.

## A triple: subject, predicate, object

Each part of a triple has its rules:

| Part | What it can be |
|---|---|
| Subject | a URI, or a **blank node** (a node with no URI): the thing that the fact is about. Never a literal |
| Predicate | a URI: the property |
| Object | a URI: another thing, which has facts of its own; or a **literal**: a value, such as text, a number or a date |

The difference between the two kinds of object matters all day. A URI as an object is a link: from the director you can follow it to the film, then on to the film's title and year. A literal is a dead end, as no other fact can be about it. A web address in quotes, `"http://…"`, is a literal too: text, not a link.

> [exam] The March 2025 paper, question 4(d), asks for the bug in data where values such as `"http://schema.org/StudioAlbum"` are in quotes. They are text, not URIs, so nothing links to them.

## Reading Turtle

RDF can be written in several ways. The one that people read is **Turtle**. Here is `dune.ttl`: the film, and its two people, as triples.

```turtle file=dune.ttl label="dune.ttl"
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix ex:  <http://example.org/movie#> .

ex:film_tt1160419  a ex:Film ;
    ex:hasTitle     "Dune" ;
    ex:releaseYear  "2021"^^xsd:integer .

ex:person_nm0898288  a ex:Director ;
    ex:hasName   "Denis Villeneuve" ;
    ex:directed  ex:film_tt1160419 .

ex:person_nm3154303  a ex:Actor ;
    ex:hasName   "Timothée Chalamet" ;
    ex:actedIn   ex:film_tt1160419 .
```

Read it like this:

| In Turtle | It means |
|---|---|
| `@prefix ex: <…>` | `ex:Film` is short for `http://example.org/movie#Film` |
| `a` | is a: short for `rdf:type` |
| `;` | another fact about the same subject |
| `,` | another object for the same subject and predicate |
| `.` | the end of this subject's facts |
| `"2021"^^xsd:integer` | a literal, with its datatype |

The prefix lines are the key to reading the rest. `ex:` is only a short way of writing `http://example.org/movie#`, so the full URI of a prefixed name is the prefix's URI followed by the rest of the name.

## How many triples?

> [think] How many triples does `dune.ttl` hold? Count them before you read on.

Nine: three about each subject. After a subject, each `;` starts another triple about the same subject, and the `.` ends its facts. `a` is a predicate too, so `a ex:Film` is a triple. The usual wrong answers are 3, one for each subject, and 6, which leaves out the `a` lines. The helper `triples()` prints a file's triples, one per line:

```cell 1.2
```

The output writes the subject out on every line: that is the writing that Turtle's `;` saves you.

A comma saves more. Here is Christopher Nolan's entry in `catalogue.ttl`, the whole catalogue in Turtle:

```turtle file=catalogue.ttl label="catalogue.ttl · Christopher Nolan's entry"
ex:person_nm0634240  a ex:Director ;
    ex:hasName   "Christopher Nolan" ;
    ex:directed  ex:film_tt0816692 , ex:film_tt1375666 , ex:film_tt15398776 .
```

> [think] How many triples is Nolan's entry?

Five: one for `a`, one for the name, and three for `ex:directed`, one for each film after it. A `,` gives the same subject and predicate another object. So, to count the triples of any Turtle, count its predicate and object pairs.

> [exam] The past papers ask for a count like this in almost every sitting, often with commas: September 2021, question 1(d); March 2024, question 2(a)(iii); the April 2021 mock, question 2(e)(ii).

> [notebook] Steps 1.1 and 1.2 print Dune's entry in `films.xml`, then `dune.ttl`, then its nine triples. The Answer under 1.2 has Nolan's entry, to count, and a line that checks your count.

## Drawn as a graph

A set of triples is a **graph**. Each subject and object is a node, and each predicate an edge, drawn as an arrow from the subject to the object. Here are the nine triples of `dune.ttl`:

```drawing p1-graph label="dune.ttl · nine triples, drawn as a graph"
```

In these drawings a URI is an oval and a literal a grey box. The film is one node in the middle, and the director and the actor each have an arrow to it. The classes at the top are nodes too: `a` is an edge like any other.

Notice what the tree of `films.xml` could not show. The arrows go from the people to the film, not from the film down to its cast. A second film by Villeneuve would be one more node, with one more arrow from the same person.

## Writing Interstellar's facts

The second film in `films.xml` is Interstellar, directed by Christopher Nolan. Here are its facts, written as `dune.ttl` writes Dune's, with three blanks:

```turtle cell=1.3 label="Step 1.3 · Interstellar, with three blanks"
___  a ex:Film ;
    ex:hasTitle     "Interstellar" ;
    ex:releaseYear  ___ .

ex:person_nm0634240  a ex:Director ;
    ex:hasName   "Christopher Nolan" ;
    ex:directed  ___ .
```

> [think] What goes in each blank? Interstellar's IMDb id is `tt0816692`, and it was released in 2014.

```turtle cells label="Step 1.3 · completed"
ex:film_tt0816692  a ex:Film ;
    ex:hasTitle     "Interstellar" ;
    ex:releaseYear  "2014"^^xsd:integer .

ex:person_nm0634240  a ex:Director ;
    ex:hasName   "Christopher Nolan" ;
    ex:directed  ex:film_tt0816692 .
```

The film's URI is `ex:film_` and its IMDb id, as Dune's is. The year is a typed literal: the value in quotes, `^^`, then its datatype. `"2014"` alone would be text, not a number. The last blank is the same URI as the first, and that is what joins Nolan's facts to the film's. In `films.xml` the director sat inside the film; in the graph, a triple points from him to it.

A helper, `check_film()`, compares the triples in your file with what `films.xml` says about the film and its director:

```out 1.4
```

If you write the year as `"2014"`, without its datatype, the check reports that triple as not in `films.xml`, because text and a number are different values.

## The same triples, written three ways

Turtle is one way to write triples. **N-Triples** writes one triple per line, with every URI in full and no prefixes:

```text out=1.5 label="N-Triples · one of Dune's nine triples"
<http://example.org/movie#film_tt1160419> <http://example.org/movie#hasTitle> "Dune" .
```

**JSON-LD** writes them as JSON: one object for each subject, with its URI under `@id` and its class under `@type`. This is the film's object:

```json out=1.5 label="JSON-LD · the film"
{
  "@id": "ex:film_tt1160419",
  "@type": "ex:Film",
  "ex:hasTitle": "Dune",
  "ex:releaseYear": 2021
}
```

A program reads any of the three into the same graph. Web pages carry RDF as JSON-LD, and Part 5 writes Lantern's programme that way. There is a fourth way too, RDF/XML, which writes triples as XML.

> [exam] March 2024, question 2(a), shows data in one serialisation and asks which it is, then for another one and how it differs. March 2025, question 4(a), asks how converted data relates to JSON-LD.

> [notebook] Step 1.5 prints `dune.ttl` in N-Triples and in JSON-LD.

## The whole catalogue

Writing five films by hand would be slow, and there is no need: the rules you used for Interstellar can be a program. Step 1.6 goes through `films.xml` and adds the same triples for each film, with each film's actors too. This is its loop over a film's actors:

```py cell=1.6 label="Step 1.6 · the loop over a film's actors"
for actor in film.iter("actor"):
    a = EX["person_" + actor.get("id")]
    g.add((a, RDF.type, EX.Actor))
    g.add((a, EX.hasName, Literal(actor.get("name"))))
    g.add((a, EX.actedIn, f))
```

> [think] Chalamet is in two of the five films, so his name is in `films.xml` twice. How many times is it in the converted graph?

Once:

```out 1.6
```

The loop adds his name once for each of his films, but a graph is a **set** of triples: adding a triple that is already there changes nothing. So Chalamet is one node, with one name and two `ex:actedIn` edges, one to each film. The first line of the output says that the converted graph has 37 triples, the same as `catalogue.ttl`, the file that Part 2 reads.

> [notebook] Steps 1.3 to 1.6: write Interstellar's facts, check them, see the other formats, and convert the whole catalogue.

# Part 2 · One graph from two sources

The catalogue says what each film is and who made it. The film data service says what genre each film is, and which awards it won. Part 2 puts the two together.

## What the film data service sends

The data service's file is `source_b.ttl`: 36 triples, written one per line. Here are Dune's genres, and the three awards:

```turtle file=source_b.ttl label="source_b.ttl · Dune's genres, and the awards"
ex:film_tt1160419    ex:hasGenre  ex:genre_scifi .
ex:film_tt1160419    ex:hasGenre  ex:genre_action .
ex:film_tt1160419    ex:hasGenre  ex:genre_drama .
…
ex:film_tt15398776      ex:wonAward  ex:award_bestpicture .
ex:film_tt15398776      ex:wonAward  ex:award_bestdirector .
ex:film_tt15398776      ex:wonAward  ex:award_bestactor .
```

It gives genres for seven films: Lantern's five, and two more. The three awards are Oppenheimer's, from the 2024 Academy Awards: Best Picture, Best Director and Best Actor. And it names Dune `ex:film_tt1160419`, as Lantern's catalogue does.

## The merge

Joining two tables, or two XML files, means writing a join on a key, or mapping one schema onto the other. Joining two RDF files needs neither. Parse both into one graph, and the job is done:

```cell 2.1
```

The merged graph holds 73 triples: the catalogue's 37 and the data service's 36, as no triple is in both files. And Dune's node now has six triples: `a`, `ex:hasTitle` and `ex:releaseYear` from the catalogue, and three genres from the data service. Nobody wrote a join. The same URI is the same node, so the facts from both files meet on it:

```drawing p2-graph label="Dune's node in the merged graph"
```

That is why Part 1 built its URIs from IMDb ids, as the data service does. Had the service used names of its own, the two Dunes would be two nodes, and some triple would have to say that they are the same film. `owl:sameAs` is the word for that, and Part 5 uses it.

## A film that Lantern does not screen

Two of the data service's seven films are not in Lantern's catalogue: `tt0468569`, The Dark Knight, and `tt4925292`, Lady Bird.

> [think] What does the merged graph know about The Dark Knight?

Only its three genres:

```cell 2.2
```

It has no title, and no triple says that it is a film: the catalogue does not have it, and the data service gives only its genres. A node is whatever the triples say about it, nothing more. A merge brings in everything that each file holds, including films that Lantern does not screen.

> [notebook] Steps 2.1 and 2.2 merge the two files, and print Dune's triples and The Dark Knight's.

## An ontology: the vocabulary of both files

Both files take their classes and properties from one file, `movie_ontology.ttl`. A file like this is called an **ontology**, or a **vocabulary**; these notes use the two words for the same thing. In 34 triples, it names 6 classes and 9 properties, and says how they relate. Each file uses some of them: the catalogue its films, people and their links, the data service its genres and awards. One property, `ex:hasName`, is in both.

Here are two of its entries:

```turtle file=movie_ontology.ttl label="movie_ontology.ttl · two entries"
ex:Director  rdf:type  owl:Class ;
             rdfs:subClassOf  ex:Person .
…
ex:hasGenre    rdf:type      owl:ObjectProperty ;
               rdfs:domain   ex:Film ;
               rdfs:range    ex:Genre .
```

The file declares its classes and properties with terms from OWL, the Web Ontology Language: `owl:Class`, and `owl:ObjectProperty` for a link to a thing (`owl:DatatypeProperty` is a link to a value). Three kinds of its triples carry rules, from RDF Schema (RDFS):

| In the vocabulary | Written as | It says |
|---|---|---|
| a subclass | `ex:Director rdfs:subClassOf ex:Person` | every member of the first class is in the second: every director is a person |
| a domain | `ex:hasGenre rdfs:domain ex:Film` | the subject of every `ex:hasGenre` triple is a film |
| a range | `ex:hasGenre rdfs:range ex:Genre` | the object of every `ex:hasGenre` triple is a genre; for a value, the range is its datatype |

A program that knows these rules can add facts that no file states. Adding the facts that a vocabulary's rules imply is called **inference**.

> [exam] The past papers ask what an ontology is for (September 2023, question 1(d): the role of an ontology extract), and what can be inferred from a few triples (the April 2021 mock, question 1(h), which the end of this part works through).

## The domain rule, by hand

Try the domain rule on The Dark Knight. Step 2.4 asks for the triple that the rule adds, as a Python triple:

```py cell=2.4 label="Step 2.4 · with two blanks"
by_hand = (EX.___, RDF.type, EX.___)
```

> [think] The Dark Knight is the subject of three `ex:hasGenre` triples, and the domain of `ex:hasGenre` is `ex:Film`. What triple does the rule add?

`ex:film_tt0468569 a ex:Film`: The Dark Knight is a film.

```out 2.4
```

It sounds obvious, but no file said it. The usual mistakes are to give the class to the genre, which is the triple's object, or to give the film the range, `ex:Genre`. The domain gives a class to a triple's subject; the range gives a class to its object.

## What the rules add

The helper `infer()` applies the three rules to the whole merged graph until they add nothing more, and prints each new triple with the vocabulary's triple that adds it:

```out 2.5
```

Eight new triples. The Dark Knight and Lady Bird are films, from the domain of `ex:hasGenre`. The six people of the catalogue are persons, from the two subclass triples. `infer()` only prints them: the graph `merged` and the files stay as they were. Remember that, because Part 4 depends on it.

## Murphy becomes a film

At the 2024 Academy Awards, the award for Best Actor went to Cillian Murphy, for Oppenheimer. Suppose that the data service adds it as `ex:person_nm0614165 ex:wonAward ex:award_bestactor`.

> [think] The domain of `ex:wonAward` is `ex:Film`. What do the rules do with a triple that says a person won an award?

They make Murphy a film:

```cell 2.6
```

`ex:person_nm0614165 a ex:Film`, from the domain of `ex:wonAward`, next to `a ex:Person`, from the subclass rule. And no error is shown. This surprises most people, so it is worth a closer look:

```drawing p2-rule label="Murphy's node after the rules"
```

Three points come out of it. First, RDF assumes an **open world**: a fact that is not in the graph is not false; it may just be missing. Nothing in the graph says that a person is not a film, so there is no clash to find. Second, a domain or a range is a rule for adding facts, not a check. It gives a class to whatever is the subject or the object of a triple, and it never rejects a triple. In XML for Contracts, an XSD rejected an invoice; an RDFS vocabulary is not that kind of schema. Third, there are ways to reject data. OWL can say that no person is a film, `ex:Person owl:disjointWith ex:Film`, and a **reasoner**, a program that applies the rules, then reports that the graph contradicts itself. Or **SHACL** checks a graph against shapes: rules that the data must meet, such as "every film has one title".

The data service's vocabulary gives `ex:wonAward` the domain `ex:Film`, perhaps meaning that only films win awards. RDFS reads it as a rule that makes every winner a film.

## A fact about three things

So how could the data record that Murphy won Best Actor, for Oppenheimer? That is a fact about three things: the person, the award and the film. One triple links only two, which is why the data service records its awards on the film. The usual way is to give the win a node of its own. Nothing outside needs to name that node, so it is often a blank node, written `[ … ]` in Turtle:

```turtle cells label="A node for the win, as a blank node"
ex:person_nm0614165  ex:won  [
    ex:award    ex:award_bestactor ;
    ex:forFilm  ex:film_tt15398776
] .
```

That is three triples: the blank node is the object of the first, and the subject of the other two. `ex:won`, `ex:award` and `ex:forFilm` are not in `movie_ontology.ttl`; a vocabulary would have to add them. The role that Part 1 left out is the same kind of fact, and takes the same shape:

```turtle parse=3 label="Chalamet's role in Dune, the same way"
ex:person_nm3154303  ex:played  [ ex:character "Paul Atreides" ; ex:inFilm ex:film_tt1160419 ] .
```

> [exam] Blank nodes for a member of a band are in the data of March 2023, question 3(c), which asks how many members a snippet lists (count the people, not the blank nodes), and March 2025, question 4(h), whose query goes through the blank node to the person.

> [notebook] Steps 2.3 to 2.6: the vocabulary's entries, the domain rule by hand, what the rules add, and Murphy. The Answer under 2.6 has the blank node.

## Which of these MUST be true?

The past papers ask one more question about rules, and Step 2.7 asks it on Lantern's data. The rules come from `movie_ontology.ttl`, where `ex:directed` has the domain `ex:Person` and the range `ex:Film`. One more rule comes from OWL: `ex:directed owl:inverseOf ex:directedBy` says that `ex:directedBy` is the same link the other way round. The data is one fact: Villeneuve directed Dune.

```py cell=2.7 label="Step 2.7 · five statements"
ex:person_nm0898288  a  ex:Film .
ex:film_tt1160419  a  ex:Person .
ex:film_tt1160419  a  ex:Film .
ex:film_tt1160419  ex:directedBy  ex:person_nm0898288 .
ex:film_tt1160418  a  ex:Film .
```

> [think] Which of the five statements MUST be true?

iii and iv:

```out 2.7 nowrap
```

iii: the range of `ex:directed` is `ex:Film`, so the object of the fact, Dune's node, is a film. iv: `owl:inverseOf` adds the same link the other way round: Dune `ex:directedBy` Villeneuve. i and ii swap the domain and the range: the domain gives a class to the subject (Villeneuve is an `ex:Person`), and the range gives a class to the object. v is the trap. It names `ex:film_tt1160418`, one character off Dune's URI, so it is another node, and nothing at all is said about it. And a ✗ does not mean false: in an open world, the graph just does not say it.

> [exam] This is the April 2021 mock's question 1(h), which uses the Music Ontology: `mo:listened` has the domain `foaf:Agent`, the range `mo:Performance` and the inverse `mo:listener`. `foaf:` is FOAF, a shared vocabulary for people; Part 5 comes back to shared vocabularies.

# Part 3 · Questions as graph patterns

The merged graph holds the answer to the programme team's first question. Now you need a way to ask for it. That way is SPARQL, the query language for RDF.

## A query is a pattern with variables

A SPARQL query is a **pattern**: triples written as in Turtle, with **variables** such as `?film` where the query has blanks. The query engine looks for every way to give the variables values so that each triple of the pattern is a triple of the graph. Each way is one match, and each match is one row of the result, with a value for each variable.

```cell 3.1
```

| In the query | It means |
|---|---|
| `%%sparql --file catalogue.ttl` | run the query on this file alone (the notebook's magic; `--files a,b` runs it on the files merged) |
| `PREFIX ex: <…>` | what `ex:` stands for, as `@prefix` does in Turtle |
| `SELECT ?film ?title` | the variables to show: the columns of the result |
| `?film ex:hasTitle ?title .` | a triple pattern: a triple with variables in it |
| `ORDER BY ?title` | the order of the rows; without it, the rows come in no fixed order |

The pattern `?film ex:hasTitle ?title .` matches every triple whose predicate is `ex:hasTitle`: five films, five rows.

## A join is a shared variable

Now two patterns that share a variable, and a third:

> [think] Christopher Nolan's name is stored once in the graph (Part 1). How many times is it in this query's result?

```cell 3.2
```

Three times, once for each of his films. A row is one match of the whole pattern, and Nolan's node matches `?person` with Inception, with Interstellar and with Oppenheimer. The graph stores a fact once; a result repeats it in every match that it is part of.

The join is the shared variable. `?film` is in the first two patterns, so the title and the director must belong to the same film. `?person` is in the last two, so the name is the director's. The pattern is a small graph itself, and a match puts a node of the data under each of its variables:

```drawing p3-shape label="The pattern of 3.2, and one of its matches"
```

## The same query in SQL

If you know SQL, you can read a SPARQL pattern as a set of self-joins. Store every triple as a row of one table, `triples(s, p, o)`. Then each triple pattern is one copy of the table, a variable used in two patterns is a join condition, and a URI or a value in a pattern is a condition on a column. This SQL gives the same five rows as 3.2:

```sql cells label="3.2's query in SQL, on one table of triples"
SELECT t1.o AS title, t3.o AS director
FROM triples t1
JOIN triples t2 ON t2.o = t1.s AND t2.p = 'ex:directed'
JOIN triples t3 ON t3.s = t2.s AND t3.p = 'ex:hasName'
WHERE t1.p = 'ex:hasTitle'
ORDER BY title;
```

SPARQL writes each join as a shared variable. SQL has to name every copy of the table and every condition, which is why SPARQL is the more natural language for RDF.

> [exam] March 2022, question 3(h), asks for the relational model of a Wikidata query, with a comparable query in SQL. September 2022, question 4(g), asks for the SQL of a query of seven patterns: seven copies of the table, one for each pattern.

## Questions across the two sources

The programme team's first question needs both sources: a film's title is in the catalogue, and its awards are in the data service's file. So this query runs on both, merged (`--files`):

```cell 3.3
```

Three rows: Oppenheimer, once for each of its three awards, as Nolan came once for each film in 3.2. `?a` is the award: the object of `ex:wonAward`, and the subject of `ex:hasName`, so the two patterns meet at the award. On `catalogue.ttl` alone, the same query finds no rows, as the catalogue has no awards.

That is the first question answered, at least as the data service sees it. Part 4 asks what the answer says about the other four films.

## Each film's genres

A genre is a node with a name, as an award is. Step 3.4 joins each film to the name of each of its genres, with two blanks:

```sparql cell=3.4 label="Step 3.4 · with two blanks"
?film  ex:hasTitle  ?title ;
       ex:hasGenre  ___ .
___    ex:hasName   ?genre .
```

> [think] What goes in the two blanks?

One variable, twice: the genre node, which is the object of `ex:hasGenre` and the subject of `ex:hasName`. Its name can be anything, such as `?g`, as long as it is the same in both places:

```out 3.4
```

The two usual mistakes show in the output. Two different variables do not join, so the query pairs every film's genre with every name in the graph: 150 rows. The same variable that the query selects, `?genre`, in both blanks asks for a genre that is its own name: no results. And The Dark Knight and Lady Bird have genres but no title in the merged graph, so they are not in the result: a row needs every pattern to match.

## Tests and order

`FILTER` keeps the matches for which its test is true, and `DESC` sorts from the largest value down:

```cell 3.5
```

The test compares numbers because Part 1 wrote each year with its datatype, `xsd:integer`. A year written as plain text would not compare as a number with 2015.

## A query to fix

The past papers often give you a query that does not work, and ask you to fix it. Step 3.6 does the same. This query should list the titles of Nolan's films, but it has three mistakes:

```sparql cell=3.6 label="Step 3.6 · three mistakes"
SELECT ex:title WHERE {
  ?person  ex:hasName   "Christopher Nolan" ,
           ex:directed  ?film .
  ?film    ex:hasTitle  title .
}
ORDER BY ?title
```

> [think] Check it against three rules: `SELECT` names variables; in a pattern, `;` starts another predicate for the same subject and `,` another object for the same predicate; every variable starts with `?`. What are the three mistakes?

Run it first, and read the error:

```out 3.6-as-is label="Output · 3.6, as it is"
```

The parser stops at the first mistake it meets. It names the line, counted from the `PREFIX` line, and the column where it stopped: the mistake is there or just before it. Here it is `ex:title` in `SELECT`, which is a URI, not a variable. Fix one mistake, run it again, and the error moves on to the next. The fixed query:

```sparql cells label="Step 3.6 · fixed"
SELECT ?title WHERE {
  ?person  ex:hasName   "Christopher Nolan" ;
           ex:directed  ?film .
  ?film    ex:hasTitle  ?title .
}
```

The `;` after the name: the next line is another predicate of the same subject, `?person`, where a `,` would start another object of `ex:hasName`. And `?title` in the last pattern: without its `?`, `title` is not a variable. The fixed query finds Nolan's three films. His name is in the pattern as a value: a constant in a pattern keeps only the matches with that value, with no `FILTER`.

> [exam] The April 2021 mock, question 2(e)(v), September 2022, question 4(d), and September 2024, question 4(b), each give a query to fix. Besides these kinds of mistake, they fix a predicate that is not the data's (`dbp:companion` for the data's `dbp:companions`), a string without its language tag (`"Leela"` for `"Leela"@en`), missing `PREFIX` lines, and `SHOW` written for `SELECT`.

## Repeats, and DISTINCT

The last step of the part joins Nolan's films to the names of their genres:

> [think] Will each genre be in the result once?

```cell 3.7
```

No: six rows for four genres. Each of Nolan's three films has two genres, each film and genre is one match, and Drama and Science Fiction each belong to two of his films. It is 3.2's lesson again: a row is a match, not a thing. `SELECT DISTINCT ?genre` keeps each different row once: four rows.

> [exam] The past papers' model answers use `DISTINCT` wherever a value can be reached by more than one match, and the March 2022 solution sheet lists forgetting it as a common mistake.

> [notebook] Steps 3.1 to 3.7. The Answer under 3.2 has the SQL, and the one under 3.7 the `DISTINCT` to try.

## Writing a query, step by step

A way to write a query, in the notebook or in the exam:

1. Say what you want as nodes and arrows: a film, its title, the person who directed it, that person's name. A sketch of the path helps.
2. Write one triple pattern for each arrow, with one variable for each node, used again wherever the node appears: that is the join.
3. Choose the columns with `SELECT`, and the order with `ORDER BY`, because rows have no order of their own.
4. Check the query against the rules of 3.6, and the rows against the data: a row is one match, so use `DISTINCT` where a value can repeat.

# Part 4 · Missing facts and longer paths

Part 3's patterns match only what is there. A film with no award is not in the result of 3.3, and a question that follows three links needs three patterns. This part deals with facts that are missing, and with questions that follow several links.

## OPTIONAL keeps what is missing

`OPTIONAL` adds the facts in its braces to a match where they exist, and keeps the match where they do not.

> [think] 3.3 found three rows: Oppenheimer's awards. How many rows does this query find?

```cell 4.1
```

Seven. Oppenheimer is there three times, once for each award, and the other four films once each, with no award. `OPTIONAL` is SPARQL's `LEFT JOIN`: the empty cell is SQL's `NULL`. A trap to know: a `FILTER` on a variable of the `OPTIONAL` part drops the rows where it has no value, as a `WHERE` clause on a `LEFT JOIN`'s column does in SQL.

## The films with no award

`FILTER NOT EXISTS` is the opposite of a pattern: it keeps a match only where the pattern in its braces finds nothing.

```cell 4.2
```

Four films have no `ex:wonAward` triple in the merged graph.

> [exam] March 2025, question 4(g), asks how to keep only the real groups in a result, not the persons: `FILTER NOT EXISTS { ?group a schema:Person }`.

## An open world

> [think] Did any of these four films win an award?

The graph cannot say. The data service's file lists three awards, all Oppenheimer's, and says nothing either way about the other films. That is what the data service recorded, not what happened. Wikidata, checked on 1 January 2027, lists Academy Awards for three of the four:

| Film | Academy Awards that Wikidata lists |
|---|---|
| Inception | 4, at the 83rd Academy Awards |
| Dune | 2, at the 94th Academy Awards |
| Interstellar | 1, at the 87th Academy Awards |
| Barbie | none on the film itself |

And Wikidata is an open world too: Dune won six Academy Awards that night [3], and its item lists two.

This is the open world of Part 2 again. A fact that is not in the graph is unknown, not false. A query with `NOT EXISTS` finds what the graph does not record; it cannot find what is not true. A SQL database is read the other way: a row that is not in a table is taken as false. That is called the **closed world**.

> [exam] March 2022, question 3(b), asks what a query assumes, and what data must be present for it to work: only facts that are stated can match. March 2025, question 4(e), asks who is right when the data lists two members of a band: "two members" or "impossible to know". The data shows at least two; reading RDF as a closed world is the mistake.

> [notebook] Steps 4.1 and 4.2.

## The team's second question

Which actors have worked with two of Lantern's directors? The pattern takes an actor's two films, `?f1` and `?f2`, with a director each, `?d1` and `?d2`, and the `FILTER` keeps the matches where the two directors are different people. The comma gives `ex:actedIn` two objects, as in Turtle.

> [think] Cillian Murphy is in two of the films too. Is he in the result?

```cell 4.3
```

No. Both of Murphy's films, Inception and Oppenheimer, are Nolan's, so in every match `?d1` and `?d2` are the same node, and the `FILTER` drops it. Only Timothée Chalamet, in Dune (Villeneuve) and Interstellar (Nolan), has films by two directors. Without `DISTINCT`, his name would come twice: once with Dune as `?f1`, once with Interstellar.

## Property paths

A **property path** follows several predicates in one step of a pattern, so the nodes in between need no variables:

| A path | It means |
|---|---|
| `ex:actedIn/ex:hasTitle` | one predicate, then the next: from an actor to the titles of the actor's films |
| `^ex:actedIn` | a predicate backwards, from object to subject: from a film to its actors |
| `rdfs:subClassOf*` | the predicate zero or more times: a class, and every class above it |
| `rdfs:subClassOf+` | one or more times: every class above it, but not the class itself |

Here is the path that the second question follows, from Chalamet: along an arrow to each of his films, then back along an arrow to each film's director.

```drawing p4-paths label="Chalamet's two films, and their directors"
```

Step 4.4 asks the same question as 4.3 with a path, in place of the two patterns for the films:

```sparql cell=4.4 label="Step 4.4 · with one blank"
?a  ex:hasName  ?actor ;
    ___  ?d1 , ?d2 .
```

> [think] What path goes from an actor to the directors of the actor's films?

```sparql cells label="Step 4.4 · completed"
?a  ex:hasName  ?actor ;
    ex:actedIn/^ex:directed  ?d1 , ?d2 .
```

`ex:actedIn` goes from the actor to a film. `^ex:directed` goes from the film back to its director, because `ex:directed` points from the director to the film. The comma gives the path two objects, `?d1` and `?d2`, and the films need no variable now: the path passes through them. It finds the same one row:

```out 4.4
```

The usual mistake is to leave out the `^`: `ex:actedIn/ex:directed` asks for what a film directed, and finds nothing.

## Who is a person?

> [think] This query runs on the catalogue, the data service's file and the vocabulary. Which of the catalogue's six people does it find?

```cell 4.5
```

None. No file says that anyone is an `ex:Person`: the catalogue says that each person is an `ex:Director` or an `ex:Actor`. Part 2's rules worked out that they are persons, but `infer()` only printed those triples; it did not add them to any file. A query matches the triples that are there.

There are two ways out. You can add the inferred triples to the data, as a reasoner or a triple store with inference does. Or you can follow the vocabulary in the query:

```cell 4.6
```

`a/rdfs:subClassOf*` follows `a` to a person's class, then `rdfs:subClassOf` any number of times, including zero times: from `ex:Director` to `ex:Person`. All six people are found, and no triple was added. This is Part 2's subclass rule, done at query time. The `*` matters: with zero steps included, a node typed `ex:Person` itself is found too; with `+`, it would not be.

In SQL, a path of any length needs a recursive query, `WITH RECURSIVE`, or a fixed number of joins.

> [exam] The past papers use paths often: the April 2021 mock fixes a query with `dbp:next+` (the next Doctor, and the next); March 2022, question 3(c), follows a place of birth up with `wdt:P131*`, and question 3(i) asks how you would do it in SQL; March 2025 follows a band's origin with `schema:containedIn*`. The solution sheets name the mistake of confusing `*` with `+`.

> [notebook] Steps 4.3 to 4.6.

# Part 5 · Facts from Wikidata

The programme team's third question, where each director was born, is in none of Lantern's files. Wikidata has it.

## Wikidata

Wikidata is the Wikimedia Foundation's knowledge graph: anyone can read it, and its editors keep it. Its facts are triples, queried with SPARQL at query.wikidata.org. It names each thing with an item, such as `wd:Q25191`, Christopher Nolan, and each property with a P-number, such as `wdt:P19`, place of birth. The numbers mean nothing in themselves, so each item has a name, its label, in a language.

The bridge to Lantern is `wdt:P345`, the IMDb id. Wikidata records the same `nm…` ids that Lantern builds its URIs from. So the notebook's queries ask for the three directors by their ids. They run on `wikidata.ttl`: 46 triples that Wikidata gave about the three directors on 1 January 2027, so that everyone gets the same answer. Here are two of the directors:

```turtle file=wikidata.ttl label="wikidata.ttl · Nolan and Villeneuve"
wd:Q25191 rdfs:label "Christopher Nolan"@mul ;
    wdt:P19 wd:Q179351 ;
    wdt:P345 "nm0634240" ;
    wdt:P569 "1970-07-30T00:00:00+00:00"^^xsd:dateTime .
…
wd:Q548823 rdfs:label "Denis Villeneuve"@en,
        "Denis Villeneuve"@mul ;
    wdt:P19 wd:Q5533651 ;
    wdt:P345 "nm0898288" ;
    wdt:P569 "1967-10-03T00:00:00+00:00"^^xsd:dateTime .
```

A name has a **language tag** after `@`: `en` is English, and `mul` is a name that is the same in every language. Each query on `wikidata.ttl`, 5.1 to 5.4, also runs on Wikidata itself: replace its first line with `%%sparql --endpoint https://query.wikidata.org/sparql`. Wikidata's editors change it every day, so its answer may differ.

## A name in another language

Step 5.1 finds the directors by their IMDb ids, with their names in English. `VALUES` gives `?imdb` the three ids, one match for each, and `LANG(?name)` reads the language tag of a name.

> [think] The query looks for three directors' names in English. How many rows does it find?

```cell 5.1
```

Two. Christopher Nolan is missing: on Wikidata his name is labelled `mul`, and it has no `en` label, so the `FILTER` drops it. The missing row is a fact stored another way, not a missing person. A query returns what matches, so check what it leaves out.

To find all three, change the test to `LANG(?name) IN ("en", "mul")`. That gives five rows: Nolan once, and the other two twice, because they have both an `en` and a `mul` label with the same text. Those are two different literals, so even `SELECT DISTINCT` would keep both. `SELECT DISTINCT ?imdb ?person (STR(?name) AS ?text)` gives three rows: `STR` keeps the text and drops the language.

On Wikidata's own endpoint, queries often get names another way, with its **label service**, `SERVICE wikibase:label { bd:serviceParam wikibase:language "en,mul" . }`. It fills a variable such as `?personLabel` with the name of `?person`, in the first of the languages listed that it has. With "en" alone, it shows Nolan as `Q25191`.

> [exam] March 2022, question 3(e), asks for more readable results: the names of the people, not their items. Its solution sheet uses both ways, `FILTER (lang(?personLabel) = "en")` and the label service; both now need `mul` for Nolan. September 2024, question 4(b), uses the label service, with `FILTER(YEAR(?dob) < 1600)`.

## Where each director was born

The third question, answered from Wikidata:

```cell 5.2
```

`wdt:P19` is the place of birth, and the place's English name is its `rdfs:label`. The query uses the IMDb ids, not the names: the names come from Lantern's catalogue in 5.6, once the two graphs are linked.

The past papers test dates with `YEAR()`, so try it here. `wdt:P569` is the date of birth: add `wdt:P569 ?dob` to the person's pattern, and `FILTER (YEAR(?dob) < 1970)`. One director is left, Villeneuve, born in 1967; Nolan was born in 1970, and Gerwig in 1983. `YEAR()` takes the year of a date as a number, so `<` compares numbers, as `>=` compared the years in 3.5.

> [notebook] Steps 5.1 and 5.2. The Answer under 5.1 has the `IN ("en", "mul")` test, and the Answer after 5.2 the `YEAR()` test.

## Places inside places

`wd:Q16` is Canada.

> [think] Denis Villeneuve was born in Gentilly, in Quebec, in Canada. Does this query find him?

```cell 5.3
```

No. His place of birth, `wdt:P19`, is Gentilly (`wd:Q5533651`), and a pattern matches only the node it names: Gentilly is not `wd:Q16`. Wikidata says that Gentilly is in Canada through a chain of `wdt:P131` triples, "located in", one place inside the next. So follow the chain, with a path:

```cell 5.4
```

`wdt:P19/wdt:P131*` is the place of birth, then `wdt:P131` zero or more times. The `*` includes zero steps, so a director whose place of birth is Canada itself, `wd:Q16`, would be found too. The chain that the path follows:

```drawing p5-chain label="Villeneuve's place of birth, and the places it is in"
```

`wdt:P19`, then `wdt:P131` five times. Notice the two places called Bécancour: Wikidata describes one as a city, and the other as the regional county municipality that the city is in. Two things with one name, as in Part 1's two films called Dune.

> [exam] This is March 2022, question 3(b) and (c), with people born in New York City: someone born in Queens has `wdt:P19` Queens, not New York City, and the path finds them.

## Linked Data

Wikidata's names are different from Lantern's. Lantern's are made up on `example.org`; Wikidata's are real web addresses. That difference is the idea of **Linked Data**, which Tim Berners-Lee set out as four rules in 2006 [2]:

1. Use URIs as names for things.
2. Use HTTP URIs, so that people can look those names up.
3. When someone looks a URI up, send useful information about it. (A revision of 2009 names the standards for it: RDF, and SPARQL.)
4. Include links to other URIs, so that they can find more things.

Wikidata keeps all four. `http://www.wikidata.org/entity/Q25191` is a web address, and a program that asks it for Turtle, with the HTTP header `Accept: text/turtle`, gets Nolan's triples, where a browser gets a web page. Lantern's `example.org` URIs name nothing on the real web, so rule 2 does not hold for them; a real cinema would use its own domain. The next step adds rule 4: a link from each of Lantern's directors to Wikidata.

> [exam] March 2023, question 3(a), asks what was put in the `Accept` header, and question 3(k) asks for the benefits and costs of a whole data dump against Linked Data. Linked Data's rules come up in five of the ten sittings.

## Links from Lantern to Wikidata

`owl:sameAs` says that two URIs name the same thing. `links.ttl` holds one such link for each director: Lantern's URI for the person, then Wikidata's item for the same person. The IMDb id finds both: Lantern builds its URIs from it, and Wikidata records it under `wdt:P345`. Nolan's link is written; two parts are blank:

```turtle cell=5.5 label="Step 5.5 · links.ttl, with two blanks"
ex:person_nm0634240  owl:sameAs  wd:Q25191 .
ex:person_nm0898288  owl:sameAs  ___ .
___  owl:sameAs  wd:Q271967 .
```

> [think] What is Villeneuve's Wikidata item, and Lantern's URI for Greta Gerwig, whose IMDb id is nm1950086?

```turtle cells label="Step 5.5 · completed"
ex:person_nm0634240  owl:sameAs  wd:Q25191 .
ex:person_nm0898288  owl:sameAs  wd:Q548823 .
ex:person_nm1950086  owl:sameAs  wd:Q271967 .
```

Villeneuve's item is `wd:Q548823`: in 5.1's output, the row with his IMDb id. Gerwig's URI is `ex:person_nm1950086`: `ex:person_` and her IMDb id, as Lantern builds every person's URI. A check after the step compares each link with the IMDb ids, and names any link to fix:

```out 5.5-check label="Output · the check after 5.5"
```

Three triples now join the two graphs. A **link** is a triple whose subject is in one dataset and whose object is in another, as Linked Data's fourth rule asks. Through one of them, a query can go from a film's award to its director's place of birth:

```drawing p5-links label="Three sources joined by one link"
```

`owl:sameAs` is a strong claim: everything said about one URI is true of the other. Carnegie Hall's data, in the March 2024 paper, uses `skos:exactMatch` instead, a looser link for things that match closely enough to use one for the other.

## One query across all three sources

This is the query that the lecture has been building to. It runs on four files loaded into one graph: the catalogue for the films and their directors, the data service for the awards, the links, and `wikidata.ttl` for the places of birth. `OPTIONAL` keeps the films with no award.

```cell 5.6
```

Seven rows: each film with its director and the director's place of birth, and Oppenheimer three times, once for each award. Read one row: Oppenheimer won the Academy Award for Best Picture, and its director, Christopher Nolan, was born in the City of Westminster. No single source holds that row. The catalogue knows the film and its director, the data service the award, and Wikidata the place of birth. The variables join them: `?film` between the catalogue and the awards, `?wd` between the links and Wikidata.

This is today's question answered: one query across the three sources.

> [exam] March 2024, question 2(b)(ii), asks for a query of the same shape: the birth names of all the sopranos in Carnegie Hall's data, through its links to Wikidata. Question 2(b)(i) asks for the full URL of `wd:Q128297`.

> [notebook] Steps 5.3 to 5.6. If 5.6 says that `links.ttl` is not found, go back to 5.5 and its check.

## Asking Wikidata itself

There is a second way to ask two datasets. `SERVICE` sends part of the pattern to another endpoint: here, Wikidata's. The query runs on Lantern's files and the links, and for each director, Wikidata answers the part in braces:

```cell 5.7
```

The same answer as 5.2 and 5.6, without `wikidata.ttl`: the part in braces ran on Wikidata. In class, the lecturer runs 5.7 on the screen, as it needs the internet.

## A live query, or a copy?

So there are two ways to query two datasets: load a copy of both into one graph (5.6), or send part of the query to the other's endpoint (5.7). Each has its price:

```nbtable cell="#### A live query, or a copy?"
```

> [exam] March 2024, question 2(b)(iii), asks for a query over two endpoints that do not hold each other's data, and question 2(c) weighs live Linked Open Data against a copy in a relational database. March 2023, question 3(k), weighs a data dump against Linked Data.

## Our own vocabulary, or a shared one?

Lantern's `ex:` terms say exactly what its programs need, such as `ex:directed` and `ex:hasTitle`, but only Lantern's own software knows what they mean. **schema.org** is a vocabulary that search engines agreed on, for films, people, events and places: fewer terms, some less exact, but read by search engines and other sites. Two older shared vocabularies appear in the past papers: **FOAF** (Friend of a Friend, `http://xmlns.com/foaf/0.1/`) for people, with `foaf:Person`, `foaf:Agent` and `foaf:name`; and **Dublin Core** (`http://purl.org/dc/terms/`, written `dct:` or `dcterms:`) for documents, with `dct:title`, `dct:creator` and `dct:date`.

The usual answer is both: keep your own terms inside, and publish in the shared ones. Wikidata uses almost only its own properties, while Carnegie Hall's data reuses others', mainly schema.org's.

> [exam] March 2024, question 2(d), asks why Wikidata uses almost only its own vocabulary while Carnegie Hall's data lab reuses others', and what each gains.

## Publishing the programme

`CONSTRUCT` makes new triples from each match, instead of a table. Step 5.8 uses it to write Lantern's films and directors in schema.org's terms, the vocabulary that search engines read:

```sparql cell=5.8 label="Step 5.8 · the CONSTRUCT query"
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
```

For each match of the `WHERE` part, it writes the triples of the `CONSTRUCT` part. `ex:hasTitle` becomes `schema:name`, and `ex:directed` becomes `schema:director`, which points the other way: from the film to the person. `owl:sameAs` becomes `schema:sameAs`, which schema.org uses for a page that says who or what the item is, such as its Wikidata entry. A helper prints two of the nodes as JSON-LD, the way a web page carries them, in a `<script type="application/ld+json">` element:

```out 5.8
```

Twenty-four triples: each of the five films with its type, name and director, and each director with theirs and a link to Wikidata. It is the same graph as Turtle would write, as Part 1 showed.

> [exam] March 2025, question 4, reads data from MusicBrainz written as JSON-LD, in schema.org's terms.

> [notebook] Steps 5.7 and 5.8.

# Back to the question

Here is the question from the start:

<p class="question">Lantern's film facts are in three places that do not share a schema. How does it put them together, and ask one question across all three?</p>

In four steps:

1. **Write triples.** `films.xml` became 37 triples (Part 1). The data service and Wikidata publish RDF already.
2. **Shared names.** Lantern builds its URIs from IMDb ids, so a film has one URI in both sources, and merging the files joins them (Part 2). `owl:sameAs` links names that differ, such as Lantern's and Wikidata's for the same director (Part 5).
3. **Shared vocabulary.** An ontology: both files take their terms from it, such as `ex:hasName`, and its rules add what the facts imply, such as every director being a person (Part 2).
4. **Ask one query.** SPARQL matches one pattern across the merged graph: `OPTIONAL` for facts that may be missing (Part 4), a property path for links of any length (Parts 4 and 5).

The second step does most of the work. Because Lantern built its URIs from IMDb ids, as the data service does, merging the two files joined their facts with no code at all; Wikidata uses other names, so it took one link for each director.

Two limits stay, and they are worth remembering when you choose a model. The rules add facts but never reject one, so Murphy became a film in Part 2. And a fact that no source holds is unknown, not false: Wikidata lists Academy Awards for three of the four films that have none in Lantern's graph (Part 4).

## A graph, tables or a tree?

If Lantern had only its own catalogue, would it need a graph? Here is the same season in three models:

```nbtable cell="### A graph, tables or a tree?"
```

Lantern's season suits a graph: its facts come from three sources, and its questions follow links. Sometimes every record must pass the same rules before it is stored or sent, like the invoice in XML for Contracts. Then tables, or a tree with a schema, suit better.

> [exam] The past papers ask for this judgement for many marks: March 2023, question 4(e), asks for a relational model to be assessed and compared with one other model; March 2024, question 2(c), weighs live Linked Open Data against a relational copy; September 2024, question 4(g), asks you to evaluate graph, object and relational models. Give the reason, not only the choice.

## From a graph to tables

The past papers also ask for the tables that would hold a graph's data. The usual rules, on Lantern's vocabulary:

```nbtable cell="### From a graph to tables" n=2
```

`ActedIn` is where the `role` in `films.xml`, left out of the graph in Part 1, would go. In RDF it needs a node of its own, as Part 2 showed.

> [exam] March 2025, question 4(j), asks for a relational schema that mirrors the RDF, for 10 marks. Its model answer has a table for each class, foreign keys for single links, a table of pairs for an album's artists, and a table of its own for a band's members, with the dates of each membership.

## The next lecture: Property Graphs

The next lecture starts from a question that a bank's compliance team asks, to check for money laundering: from a flagged account, `acct_2049`, follow the transfers of more than $5,000, up to three steps. Property paths follow links of any length, such as `wdt:P19/wdt:P131*`, but a path cannot test anything about the links it follows. And in RDF, an edge is only a predicate: to give a transfer an amount and a date, the transfer must become a node of its own, a fact about several things, as Murphy's award and Chalamet's role were. Here is one transfer written that way, with the words that the Property Graphs lab uses:

```turtle cells label="One transfer, in RDF"
ex:transfer_1  a ex:Transfer ;
    ex:fromAccount  ex:acct_2049 ;
    ex:toAccount    ex:acct_3017 ;
    ex:amount       8000 ;
    ex:txnDate      "2024-03-01"^^xsd:date .
```

```drawing close-next label="The transfer in RDF: every arrow leaves the transfer's node"
```

A property graph puts the amount and the date on the edge itself, and its query language, Cypher, can test them at every step:

```drawing close-next n=2 label="The same transfer in a property graph"
```

The values are the next lecture's own: `acct_2049` sent `acct_3017` $8,000 on 1 March 2024.

# After reading: in the notebook

If you have the notebook open, five short things to try, each in an Answer under its step:

- **1.2:** count the triples of Nolan's entry in `catalogue.ttl`, with its commas, then check your count.
- **3.7:** add `DISTINCT`, and see six rows become four.
- **5.1:** change the language test to `IN ("en", "mul")`, then use `STR()`, and see why five rows become three.
- **After 5.2:** add `wdt:P569 ?dob` and a `YEAR()` test, and see which director is left.
- **5.5:** mistype one of the links on purpose, and read what the check says.

# Words used in these notes

```words
```

# Sources

<ol class="sources">
<li id="source-1">HTTP Archive, Web Almanac 2024, chapter “Structured Data” (almanac.httparchive.org/en/2024/structured-data): JSON-LD was found on 41% of the pages examined.</li>
<li id="source-2">Tim Berners-Lee, “Linked Data”, Design Issues (w3.org/DesignIssues/LinkedData.html): a note of 2006, revised in 2009, which sets out the four rules.</li>
<li id="source-3">The Hollywood Reporter, “‘Dune’ Wins Six Oscars” (hollywoodreporter.com, March 2022), and Space.com, “‘Dune’ wins 6 Oscars at Academy Awards”: Cinematography, Film Editing, Original Score, Production Design, Sound and Visual Effects, at the 94th Academy Awards.</li>
</ol>

The course textbook has more: its Chapter 8 is RDF and Knowledge Graphs, and its Chapter 9 is SPARQL, on the same films and the same `ex:` vocabulary. The past exam papers are in the course repository, in the folder `past-exam-papers`.
