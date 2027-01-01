"""The files the Knowledge Graphs code-along uses, read from the course repository's resources/ folder.

The notebook's Setup cell writes the same files into Colab's working folder (helpers_files), so the
notebook needs no download, and the slides show the files' own lines (TEXT, lines_of).
"""
from pathlib import Path

from lxml import etree
from rdflib import Graph, Literal, Namespace, RDF

RES = Path(__file__).resolve().parents[2] / "resources"

# name in the notebook's folder -> the file in resources/
FILES = {
    "films.xml": RES / "movie-kg" / "films.xml",
    "dune.ttl": RES / "movie-kg" / "lantern" / "dune.ttl",
    "catalogue.ttl": RES / "movie-kg" / "lantern" / "catalogue.ttl",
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


def helpers_files():
    """Python source for the Setup cell: a FILES dictionary with each file's text."""
    out = ["FILES = {"]
    for name, text in TEXT.items():
        assert "'''" not in text and "\\" not in text, name
        out.append(f"    {name!r}: '''{text}''',")
    out.append("}")
    return "\n".join(out)
