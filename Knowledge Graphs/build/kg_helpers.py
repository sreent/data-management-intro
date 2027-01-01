"""The notebook's helper functions. HELPERS_SRC goes into the Helpers cell as it is; the build runs it
too (run_helpers), to test it and to draw the slides' outputs from the same code.
"""
import contextlib
import io
import os
import tempfile

HELPERS_SRC = r'''
from rdflib import Graph, Literal, Namespace, RDF, RDFS, OWL, XSD
from lxml import etree

EX = Namespace("http://example.org/movie#")


def _graph(source):
    """A Turtle file's name, or a Graph, as a Graph."""
    return source if isinstance(source, Graph) else Graph().parse(source)


def _order(t):
    s, p, o = t
    return (str(s), p != RDF.type, str(p), str(o))


def triples(source, subject=None):
    """Print the triples of a Turtle file (or a Graph), one per line, with the file's prefixes,
    and how many there are. With subject=..., only the triples about that subject."""
    g = _graph(source)
    rows = []
    for t in sorted(g.triples((subject, None, None)), key=_order):
        cells = [x.n3(g.namespace_manager) for x in t]
        rows.append([cells[0], "a" if t[1] == RDF.type else cells[1], cells[2]])
    widths = [max([len(r[i]) for r in rows] or [0]) for i in range(3)]
    for r in rows:
        print("  ".join(c.ljust(widths[i]) for i, c in enumerate(r)).rstrip())
    print(f"{len(rows)} triple{'' if len(rows) == 1 else 's'}")


def show_as(source, fmt):
    """Print a Turtle file's triples in another format: "nt" (N-Triples) or "json-ld"."""
    g = _graph(source)
    if fmt == "nt":
        print("\n".join(sorted(g.serialize(format="nt").strip().split("\n"))))
    elif fmt == "json-ld":
        import json
        context = {p: str(ns) for p, ns in g.namespaces() if p in ("ex", "xsd")}
        doc = json.loads(g.serialize(format="json-ld", context=context))
        if "@graph" in doc:
            doc["@graph"] = sorted(doc["@graph"], key=lambda node: node["@id"])
        print(json.dumps(doc, indent=2, ensure_ascii=False))


def _film_triples(film_id):
    """The triples that films.xml gives for one film and its director, by the rules of 1.6."""
    film = etree.parse("films.xml").getroot().find(f"film[@id='{film_id}']")
    f, director = EX["film_" + film_id], film.find("director")
    d = EX["person_" + director.get("id")]
    return {(f, RDF.type, EX.Film), (f, EX.hasTitle, Literal(film.get("title"))),
            (f, EX.releaseYear, Literal(int(film.get("year")))),
            (d, RDF.type, EX.Director), (d, EX.hasName, Literal(director.get("name"))), (d, EX.directed, f)}


def check_film(file, film_id):
    """Compare the facts in a Turtle file with what films.xml says about one film and its director."""
    try:
        mine = Graph().parse(file)
    except FileNotFoundError:
        print(f"✗ {file} is not written yet: fill in the blanks of 1.3, then run it.")
        return
    except Exception as e:
        why = " ".join(line.strip() for line in str(e).splitlines()[:2]).replace(" of <>:", ":")
        print(f"✗ {file} is not Turtle, {why}")
        return
    want, got = _film_triples(film_id), set(mine)
    show = lambda t: "  ".join("a" if x == RDF.type else x.n3(mine.namespace_manager) for x in t)
    if want == got:
        print(f"✓ {file}: all {len(want)} triples match films.xml")
        return
    for t in sorted(want - got, key=_order):
        print("✗ missing:", show(t))
    for t in sorted(got - want, key=_order):
        print("✗ not in films.xml:", show(t))


def schema_json(graph, *ids):
    """Print nodes of a graph written in schema.org's terms as JSON-LD, the way a web page carries them:
    one JSON object for each node, with its URI under @id and its class under @type."""
    import json
    context = {"@vocab": "http://schema.org/", "ex": "http://example.org/movie#", "wd": "http://www.wikidata.org/entity/"}
    doc = json.loads(graph.serialize(format="json-ld", context=context))
    for node in sorted(doc.get("@graph", [doc]), key=lambda n: n["@id"]):
        if not ids or node["@id"] in ids:
            print(json.dumps({k: v for k, v in node.items() if k != "@context"}, indent=2, ensure_ascii=False))


def _rules(g, vocabulary):
    """What the vocabulary's rules add to a graph, applied until they add nothing more: RDFS's three
    (subclass, domain, range) and OWL's owl:inverseOf. {new triple: the vocabulary's triple that adds it}.
    The graph itself is not changed."""
    voc = _graph(vocabulary)
    domains = sorted(voc.subject_objects(RDFS.domain))
    ranges = sorted(voc.subject_objects(RDFS.range))
    parents = sorted(voc.subject_objects(RDFS.subClassOf))
    inverses = sorted(voc.subject_objects(OWL.inverseOf))
    known, new, changed = set(g), {}, True
    while changed:
        changed = False
        for s, p, o in sorted(known, key=_order):
            adds = [((s, RDF.type, c), (p, RDFS.domain, c)) for q, c in domains if q == p]
            adds += [((o, RDF.type, c), (p, RDFS.range, c)) for q, c in ranges
                     if q == p and not isinstance(o, Literal)]   # a value's range is its datatype
            if p == RDF.type:
                adds += [((s, RDF.type, d), (c, RDFS.subClassOf, d)) for c, d in parents if c == o]
            if not isinstance(o, Literal):                           # the same link, the other way round
                adds += [((o, q, s), (p1, OWL.inverseOf, q)) for p1, q in inverses if p1 == p]
                adds += [((o, p1, s), (p1, OWL.inverseOf, q)) for p1, q in inverses if q == p]
            for t, why in adds:
                if t not in known:
                    known.add(t)
                    new[t] = why
                    changed = True
    return new


def _cells(t, nm):
    return [t[0].n3(nm), "a" if t[1] == RDF.type else t[1].n3(nm), t[2].n3(nm)]


def infer(source, vocabulary="movie_ontology.ttl", subject=None):
    """Print the triples that the vocabulary's rules add to a graph: the subclass rule (rdfs:subClassOf),
    the domain rule (rdfs:domain) and the range rule (rdfs:range). Each new triple comes with the
    vocabulary's triple that adds it. With subject=..., only the new triples about that subject."""
    g = _graph(source)
    nm = g.namespace_manager
    new = _rules(g, vocabulary)
    rows = [_cells(t, nm) + ["from", " ".join(x.n3(nm) for x in new[t])]
            for t in sorted(new, key=_order) if subject is None or t[0] == subject]
    widths = [max([len(r[i]) for r in rows] or [0]) for i in range(5)]
    for r in rows:
        print("  ".join(c.ljust(widths[i]) for i, c in enumerate(r)).rstrip())
    print(f"{len(rows)} new triple{'' if len(rows) == 1 else 's'}")


def must_be_true(data, vocabulary, statements):
    """For each statement, one triple per line in Turtle (with the ex: prefix), say whether it MUST be
    true: the data says it, or the vocabulary's rules add it. For anything else, nothing says it, which
    does not make it false: the graph may just not say it (Part 4)."""
    g = _graph(data)
    g.bind("ex", EX)
    nm = g.namespace_manager
    new = _rules(g, vocabulary)
    rows = []
    lines = [l.strip() for l in statements.strip().splitlines() if l.strip()]
    for n, line in enumerate(lines):
        t = next(iter(Graph().parse(data="@prefix ex: <http://example.org/movie#> .\n" + line, format="turtle")))
        if t in g:
            why = "✓ the data says it"
        elif t in new:
            why = "✓ from " + " ".join(x.n3(nm) for x in new[t])
        else:
            why = "✗ nothing says it"
        rows.append((["i.", "ii.", "iii.", "iv.", "v.", "vi.", "vii.", "viii."][n], "  ".join(_cells(t, nm)), why))
    w0, w1 = (max(len(r[i]) for r in rows) for i in (0, 1))
    for mark, shown, why in rows:
        print(f"{mark.ljust(w0)}  {shown.ljust(w1)}  {why}")


def check_links(file="links.ttl"):
    """Check the owl:sameAs links of 5.5: one for each director in catalogue.ttl, to the Wikidata item that
    has the same IMDb id (wdt:P345) in wikidata.ttl. Names each link to fix, without giving the answer."""
    try:
        mine = Graph().parse(file)
    except FileNotFoundError:
        print(f"✗ {file} is not written yet: fill in the blanks of 5.5, then run it.")
        return
    except Exception as e:
        why = " ".join(line.strip() for line in str(e).splitlines()[:2]).replace(" of <>:", ":")
        print(f"✗ {file} is not Turtle, {why}")
        return
    catalogue = Graph().parse("catalogue.ttl")
    directors = {d: str(catalogue.value(d, EX.hasName)) for d in catalogue.subjects(RDF.type, EX.Director)}
    imdb = Namespace("http://www.wikidata.org/prop/direct/").P345
    items = {s: str(o) for s, o in Graph().parse("wikidata.ttl").subject_objects(imdb)}
    show = lambda x: x.n3(mine.namespace_manager)
    links, right = sorted(mine.subject_objects(OWL.sameAs)), set()
    for s, o in links:
        if s not in directors:
            print(f"✗ {show(s)} is not a director in catalogue.ttl: a person's URI is ex:person_ and their IMDb id.")
        elif o not in items:
            print(f"✗ {show(o)} is not in wikidata.ttl: find the item with {directors[s]}'s IMDb id in 5.1's output.")
        elif items[o] != str(s).rsplit("_", 1)[1]:
            print(f"✗ {show(s)} and {show(o)} have different IMDb ids.")
        else:
            right.add(s)
    for d in sorted(set(directors) - right):
        print(f"✗ no right link yet for {directors[d]}.")
    if right == set(directors) and len(links) == len(directors):
        print(f"✓ {file}: all {len(links)} links match the IMDb ids")


def check_by_hand(triple, source, vocabulary="movie_ontology.ttl"):
    """Say whether the vocabulary's rules add a triple that you worked out by hand (2.4)."""
    g = _graph(source)
    nm = g.namespace_manager
    shown = "  ".join(_cells(triple, nm))
    new = _rules(g, vocabulary)
    if triple in new:
        print(f"✓ {shown}")
        print("  added by", " ".join(x.n3(nm) for x in new[triple]))
    elif triple in g:
        print(f"✗ {shown} is in the graph already: a file says it.")
        print("  Which film has genres, but no triple that says it is a film? (2.2)")
    else:
        print(f"✗ the rules do not add {shown}")
        print("  rdfs:domain gives a class to a triple's subject; rdfs:range, to its object.")
'''


def run_helpers(files, code):
    """Run the helpers, then `code`, in a folder that holds `files` (name -> text); return what prints."""
    with tempfile.TemporaryDirectory() as tmp:
        for name, text in files.items():
            with open(os.path.join(tmp, name), "w", encoding="utf-8") as f:
                f.write(text)
        here, out = os.getcwd(), io.StringIO()
        os.chdir(tmp)
        try:
            env = {}
            exec(HELPERS_SRC, env)
            with contextlib.redirect_stdout(out):
                exec(code, env)
        finally:
            os.chdir(here)
    return out.getvalue().rstrip("\n")
