"""The files the Knowledge Graphs code-along uses, read from the course repository's resources/ folder.

The notebook's Setup cell writes the same files into Colab's working folder (helpers_files), so the
notebook needs no download, and the slides show the files' own lines (TEXT, lines_of).
"""
from pathlib import Path

from lxml import etree
from rdflib import Graph, Literal, Namespace, OWL, RDF, RDFS

RES = Path(__file__).resolve().parents[2] / "resources"

# name in the notebook's folder -> the file in resources/
FILES = {
    "films.xml": RES / "movie-kg" / "films.xml",
    "dune.ttl": RES / "movie-kg" / "lantern" / "dune.ttl",
    "catalogue.ttl": RES / "movie-kg" / "lantern" / "catalogue.ttl",
    # The film data service's file and the vocabulary: the files the SPARQL labs download, unchanged
    "source_b.ttl": RES / "movie-kg" / "source_b.ttl",
    "movie_ontology.ttl": RES / "movie-kg" / "movie_ontology.ttl",
    # Wikidata's facts about the three directors, as Wikidata gave them on 2027-01-01 (seed-data.md has the query)
    "wikidata.ttl": RES / "movie-kg" / "lantern" / "wikidata.ttl",
}

TEXT = {name: path.read_text(encoding="utf-8") for name, path in FILES.items()}

EX = Namespace("http://example.org/movie#")


def lines_of(name, first=1, last=None):
    """Lines first..last (1-based, inclusive) of one of the files, for a slide."""
    lines = TEXT[name].rstrip("\n").split("\n")
    return lines[first - 1:(last or len(lines))]


def find_line(name, text, start=1):
    """The 1-based number of the first line, from `start` on, that contains `text`."""
    lines = TEXT[name].split("\n")
    return next(i + 1 for i in range(start - 1, len(lines)) if text in lines[i])


def graph(name):
    """One of the Turtle files, parsed."""
    return Graph().parse(data=TEXT[name], format="turtle")


def convert(xml_text):
    """films.xml as triples, by the rules of step 1.6 (the same code the notebook shows)."""
    g = Graph()
    g.bind("ex", EX)
    for film in etree.fromstring(xml_text.encode("utf-8")):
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
    return g


# The files must agree: catalogue.ttl is films.xml converted, and dune.ttl is its first film
CATALOGUE = convert(TEXT["films.xml"])
assert set(CATALOGUE) == set(graph("catalogue.ttl")), "catalogue.ttl is not films.xml converted"
DUNE = EX.film_tt1160419
DUNE_PEOPLE = {s for s, p, o in CATALOGUE if o == DUNE}
assert set(graph("dune.ttl")) == {t for t in CATALOGUE if DUNE in (t[0], t[2]) or
                                  (t[0] in DUNE_PEOPLE and t[1] in (RDF.type, EX.hasName))}, \
    "dune.ttl is not Dune's triples in catalogue.ttl: the film, and its director's and actor's"


# Part 2: the data service's file joins the catalogue on the same URIs, and shares no triple with it
SOURCE_B = graph("source_b.ttl")
VOCAB = graph("movie_ontology.ttl")
MERGED = graph("catalogue.ttl") + SOURCE_B
assert not set(graph("catalogue.ttl")) & set(SOURCE_B), "a triple is in both the catalogue and source_b.ttl"
CATALOGUE_FILMS = set(CATALOGUE.subjects(RDF.type, EX.Film))
FILMS_B = set(SOURCE_B.subjects(EX.hasGenre, None))
NOT_SCREENED = FILMS_B - CATALOGUE_FILMS            # in the data service's file, not in Lantern's season
assert CATALOGUE_FILMS <= FILMS_B and NOT_SCREENED == {EX.film_tt0468569, EX.film_tt4925292}, NOT_SCREENED
N_GENRES = len(set(SOURCE_B.subjects(RDF.type, EX.Genre)))
N_AWARDS = len(set(SOURCE_B.subjects(RDF.type, EX.Award)))
N_CLASSES = len(set(VOCAB.subjects(RDF.type, OWL.Class)))
N_PROPERTIES = len(set(VOCAB.subjects(RDF.type, OWL.ObjectProperty)) | set(VOCAB.subjects(RDF.type, OWL.DatatypeProperty)))
assert (len(SOURCE_B), N_GENRES, len(FILMS_B), N_AWARDS) == (36, 6, 7, 3)
assert (len(VOCAB), N_CLASSES, N_PROPERTIES) == (34, 6, 9)
assert (EX.wonAward, RDFS.domain, EX.Film) in VOCAB and (EX.hasGenre, RDFS.domain, EX.Film) in VOCAB
assert (EX.person_nm0614165, RDF.type, EX.Actor) in CATALOGUE, "Cillian Murphy is an actor in the catalogue"


# Part 5: the Wikidata extract holds the three directors, found by the IMDb ids that the catalogue uses
WD = Namespace("http://www.wikidata.org/entity/")
WDT = Namespace("http://www.wikidata.org/prop/direct/")
WIKIDATA = graph("wikidata.ttl")
DIRECTOR_IDS = {"nm0634240": WD.Q25191, "nm0898288": WD.Q548823, "nm1950086": WD.Q271967}
assert {str(o): s for s, o in WIKIDATA.subject_objects(WDT.P345)} == DIRECTOR_IDS, "wikidata.ttl's directors"
assert {EX["person_" + i] for i in DIRECTOR_IDS} == set(CATALOGUE.subjects(RDF.type, EX.Director))
assert len(WIKIDATA) == 46 and not {l.language for l in WIKIDATA.objects(WD.Q25191, RDFS.label)} - {"mul"}, \
    "Nolan's name is labelled mul only, as on 2027-01-01"


def helpers_files():
    """Python source for the Setup cell: a FILES dictionary with each file's text."""
    out = ["FILES = {"]
    for name, text in TEXT.items():
        assert "'''" not in text and "\\" not in text, name
        out.append(f"    {name!r}: '''{text}''',")
    out.append("}")
    return "\n".join(out)
