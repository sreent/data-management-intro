"""The Knowledge Graphs lecture notes: the lecture told as a story, for reading, as a PDF and a Word file.

The text is kg_notes.md, in the small Markdown of XML for Contracts' notes: # ## ### headings, paragraphs,
- lists and 1. lists, | tables (\\| for a | in a cell), `code`, **bold**, *italic*, [n] for source n, lines that start
with < as HTML, and boxes: "> [think] ..." (Before you read on), "> [notebook] ...", "> [exam] ...".

Its fenced blocks are checked against the same data as the notebook and the slides, so that the three
agree. The words after ``` say what a block is:
  LANG file=F                  an excerpt of data file F: its lines must be in F, in order ("…" skipped).
                               LANG is turtle, sparql, sql, py, json, xml or text (no colours)
  LANG cell=L                  lines of the notebook cell of step L, in order
  LANG cells                   lines of some cell of the notebook (an Answer, for example)
  LANG out=L                   lines of step L's output, in order
  turtle parse=N               Turtle that is in no file: with the ex: prefix it must parse, to N triples
  cell L [nowrap]              step L's cell and its output from the notebook's run; nowrap: the output's
                               font shrinks to fit its widest line, instead of breaking long lines
  out L [nowrap]               step L's output alone
  drawing S [n=K]              the (K-th) node-and-edge drawing of slide S, drawn by the slide's own code,
                               so it passes the slide's checks against the data; with its legend, if any
  nbtable cell="…" [n=K]       the (K-th) table of the notebook's markdown cell that holds the text
  words, contents              the notebook's word list; the list of chapters
Any label="…" becomes the block's caption.
"""
import html
import re
from pathlib import Path

from rdflib import Graph

from kit import PATTERNS, SLIDES
from kg_data import TEXT

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "kg_notes.md"
FONTS = HERE.parent.parent / "Document Modelling" / "build" / "office" / "node_modules" / "@fontsource"
WIDTH = 92          # characters of code that fit the page at the normal code size
PAGE_PX = 643       # the width of the text on an A4 page with 20 mm margins, at 96 px to the inch
TITLE = "Knowledge Graphs"
SUBTITLE = "Write facts as RDF triples, join them across sources, and ask questions with SPARQL"
AUTHOR = "Tarapong Sreenuch"
BOX_TITLES = {"think": "Before you read on", "notebook": "In the notebook", "exam": "In the exam"}
PREFIXES = "@prefix ex: <http://example.org/movie#> .\n"
NUMBERED = re.compile(r"^\d+\. ")     # an item of a numbered list


# ---------------------------------------------------------------- checking excerpts
def norm_lines(text):
    return [l.strip() for l in text.split("\n") if l.strip() and l.strip() != "…"]


def in_order(part, whole, what):
    """Every line of `part` is a line of `whole`, in the same order."""
    want, have, i = norm_lines(part), [l.strip() for l in whole.split("\n")], 0
    for line in want:
        while i < len(have) and have[i] != line:
            i += 1
        assert i < len(have), f"{what}: not found in order: {line!r}"
        i += 1


def wrap(text, width=WIDTH):
    """Lines of an output that are too wide for the page, broken at a space and indented: a result table's
    rows are left whole (the block's font shrinks for them instead)."""
    out = []
    for line in text.split("\n"):
        if len(line) <= width or " | " in line or set(line) <= set("-+ "):
            out.append(line)
            continue
        rest, first = line, True
        while len(rest) > width:
            cut = rest.rfind(" ", 0, width)
            cut = cut if cut > 0 else width
            out.append(rest[:cut])
            rest = "  " + rest[cut:].lstrip()
        out.append(rest)
    return "\n".join(out)


# ---------------------------------------------------------------- inline text
def smart(text):
    """Straight quotes to curly ones, in text that has no code in it."""
    text = re.sub(r"(?<=\w)'", "’", text)
    text = re.sub(r"'(?=\w)", "‘", text)
    text = text.replace("'", "’")
    text = re.sub(r'(?<![\w>])"(?=\S)', "“", text)
    return text.replace('"', "”")


def inline(text):
    out = []
    for part in re.split(r"(`[^`]+`)", text):
        if len(part) > 1 and part.startswith("`") and part.endswith("`"):
            out.append(f"<code>{html.escape(part[1:-1], quote=False)}</code>")
            continue
        s = smart(html.escape(part, quote=False))
        s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"(?<![\w*])\*(?=\S)(.+?)(?<=\S)\*(?![\w*])", r"<em>\1</em>", s)
        s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', s)
        s = re.sub(r"\[(\d)\]", r'<sup class="cite"><a href="#source-\1">\1</a></sup>', s)
        out.append(s)
    return "".join(out)


# ---------------------------------------------------------------- blocks
def highlight(lines, lang):
    """Lines of code with the deck's colours: kit's patterns, but plain spaces."""
    pat = PATTERNS.get(lang)
    out = []
    for line in lines:
        if pat is None:
            out.append(html.escape(line, quote=False))
            continue
        pos, parts = 0, []
        for m in pat.finditer(line):
            parts.append(html.escape(line[pos:m.start()], quote=False))
            parts.append(f'<span class="{m.lastgroup}">{html.escape(m.group(), quote=False)}</span>')
            pos = m.end()
        parts.append(html.escape(line[pos:], quote=False))
        out.append("".join(parts))
    return "\n".join(out)


def pre(lines, lang=None, cls=""):
    """A code block whose font shrinks, if need be, so that its widest line fits the page."""
    widest = max((len(l) for l in lines), default=0)
    style = f' style="font-size:{8.2 * WIDTH / widest:.2f}pt"' if widest > WIDTH else ""
    return f'<pre class="{cls}"{style}><code>{highlight(lines, lang)}</code></pre>'


def figure(lines, lang=None, label=None, cls="code"):
    cap = f"<figcaption>{inline(label)}</figcaption>" if label else ""
    return f'<figure class="{cls}">{cap}{pre(lines, lang)}</figure>'


def output(text, label="Output", nowrap=False):
    return figure((text if nowrap else wrap(text)).split("\n"), None, label, cls="output")


def table(rows):
    cells = [[c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", r.strip().strip("|"))] for r in rows]
    head, body = cells[0], [r for r in cells[2:]]
    ths = "".join(f"<th>{inline(c)}</th>" for c in head)
    trs = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body)
    cls = ' class="long"' if len(body) > 12 else ""     # a long table may break across pages
    return f'<table{cls}><thead><tr>{ths}</tr></thead><tbody>{trs}</tbody></table>'


def options(info):
    kind, _, rest = info.partition(" ")
    opts = {k: v.strip('"') for k, v in re.findall(r'(\w+)=("[^"]*"|\S+)', rest)}
    words = [w for w in re.sub(r'\w+=("[^"]*"|\S+)', "", rest).split()]
    return kind, opts, words


def cell_lang(src):
    """The language of a notebook cell, for its colours: a query, a file of Turtle, or Python."""
    first = src.split("\n", 1)[0]
    return "sparql" if first.startswith("%%sparql") else "turtle" if first.startswith("%%writefile") else "py"


def _outer_div(html_text, start):
    """The <div> that opens at `start`, up to its own closing tag."""
    depth, i = 0, start
    for m in re.finditer(r"<(/?)div\b", html_text[start:]):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            end = html_text.index(">", start + m.start()) + 1
            return html_text[start:end]
    raise ValueError("a <div> that does not close")


class Notes:
    def __init__(self, C, O, cells):
        self.C, self.O = C, O
        self.cell_sources = [c["source"] for c in cells]
        self.all_cells = "\n".join(self.cell_sources)
        self.words = next(c["source"] for c in cells if "**Words used today**" in c["source"])
        self.slides = {sid: fn for sid, fn in SLIDES}
        self.chapters = []          # (id, text) of each # heading
        self.checked = 0            # blocks checked against the data
        self.drawings = 0

    def drawing(self, sid, label, n=1):
        """Slide `sid`'s n-th drawing, scaled to the page's width: the slide's function draws it, with its checks."""
        page = self.slides[sid](self.C, self.O)
        at = [m.start() for m in re.finditer(r'<div class="graph', page)][n - 1]
        graph = _outer_div(page, at)
        w, h = (int(x) for x in re.search(r"width:(\d+)px;height:(\d+)px", graph).groups())
        alt = html.unescape(re.search(r'aria-label="([^"]*)"', graph).group(1))
        after = page[at + len(graph):]
        m = re.match(r'\s*(?:</div>\s*)*<p class="why" style="margin:0">(.*?)</p>', after, re.S)
        s = min(1.0, PAGE_PX / w)
        self.drawings += 1
        cap = f"<figcaption>{inline(label)}</figcaption>" if label else ""
        legend = f'<p class="legend">{m.group(1)}</p>' if m else ""
        graph = graph.replace('class="graph fragment"', 'class="graph"')
        return (f'<figure class="drawing" id="drawing-{self.drawings}" data-alt="{html.escape(alt)}">{cap}'
                f'<div class="scale" style="width:{w * s:.0f}px;height:{h * s:.0f}px">'
                f'<div style="transform:scale({s:.4f});transform-origin:0 0;width:{w}px;height:{h}px">{graph}</div>'
                f'</div>{legend}</figure>')

    # one fenced block
    def fence(self, info, body):
        kind, opts, words = options(info)
        label = opts.get("label")
        src = "\n".join(body)
        if kind in PATTERNS or kind == "text":
            if "file" in opts:
                in_order(src, TEXT[opts["file"]], opts["file"])
                self.checked += 1
            elif "cell" in opts:
                in_order(src, self.C[opts["cell"]], f"cell {opts['cell']}")
                self.checked += 1
            elif "cells" in words:
                in_order(src, self.all_cells, "the notebook's cells")
                self.checked += 1
            elif "out" in opts:
                in_order(src, self.O[opts["out"]], f"the output of {opts['out']}")
                self.checked += 1
            elif "parse" in opts:
                g = Graph().parse(data=PREFIXES + src, format="turtle")
                assert len(g) == int(opts["parse"]), (len(g), src)
                self.checked += 1
            else:
                raise ValueError(f"a block that nothing checks: {info}")
            return figure(body, None if kind == "text" else kind, label)
        if kind in ("cell", "out"):
            step = words[0]
            text = self.O[step]
            self.checked += 1
            nowrap = "nowrap" in words
            if kind == "out":
                return output(text, label or f"Output · {step}", nowrap)
            code = self.C[step]
            return ('<div class="run">' + figure(code.split("\n"), cell_lang(code), label or f"Step {step}")
                    + output(text, "Output", nowrap) + "</div>")
        if kind == "drawing":
            self.checked += 1
            return self.drawing(words[0], label, int(opts.get("n", 1)))
        if kind == "nbtable":
            source = next(c for c in self.cell_sources if opts["cell"] in c)
            tables, rows = [], []
            for line in source.split("\n") + [""]:
                if line.startswith("|"):
                    rows.append(line)
                elif rows:
                    tables.append(rows)
                    rows = []
            self.checked += 1
            return table(tables[int(opts.get("n", 1)) - 1])
        if kind == "words":
            return table([l for l in self.words.split("\n") if l.startswith("|")])
        if kind == "contents":
            return "<!--contents-->"
        raise ValueError(f"unknown block: {info}")

    def heading(self, level, text):
        slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
        if level == 1:
            self.chapters.append((slug, text))
            part, sep, title = text.partition(" · ")
            inner = (f'<span class="part">{inline(part)}</span>{inline(title)}' if sep else inline(text))
            return f'<h1 id="{slug}">{inner}</h1>'
        return f'<h{level} id="{slug}">{inline(text)}</h{level}>'

    def render(self, source):
        lines, out, i = source.split("\n"), [], 0
        starts = ("```", "#", "|", "> ", "- ", "<")
        while i < len(lines):
            line = lines[i]
            if not line.strip():
                i += 1
            elif line.startswith("```"):
                info, body, i = line[3:].strip(), [], i + 1
                while not lines[i].startswith("```"):
                    body.append(lines[i])
                    i += 1
                out.append(self.fence(info, body))
                i += 1
            elif m := re.match(r"(#{1,3}) (.+)", line):
                out.append(self.heading(len(m.group(1)), m.group(2)))
                i += 1
            elif line.startswith("|"):
                rows = []
                while i < len(lines) and lines[i].startswith("|"):
                    rows.append(lines[i])
                    i += 1
                out.append(table(rows))
            elif line.startswith("> "):
                box = []
                while i < len(lines) and lines[i].startswith(">"):
                    box.append(lines[i][1:].strip())
                    i += 1
                m = re.match(r"\[(\w+)\] ?(.*)", box[0])
                kind, box[0] = m.group(1), m.group(2)
                paras = " ".join(box).split("  ")
                body = "".join(f"<p>{inline(p)}</p>" for p in paras if p.strip())
                out.append(f'<aside class="box {kind}"><p class="box-title">{BOX_TITLES[kind]}</p>{body}</aside>')
            elif line.startswith("- "):
                items = []
                while i < len(lines) and lines[i].startswith("- "):
                    items.append(lines[i][2:])
                    i += 1
                out.append("<ul>" + "".join(f"<li>{inline(t)}</li>" for t in items) + "</ul>")
            elif NUMBERED.match(line):
                items = []
                while i < len(lines) and NUMBERED.match(lines[i]):
                    items.append(NUMBERED.sub("", lines[i]))
                    i += 1
                out.append("<ol>" + "".join(f"<li>{inline(t)}</li>" for t in items) + "</ol>")
            elif line.startswith("<"):
                out.append(line)
                i += 1
            else:
                para = []
                while i < len(lines) and lines[i].strip() and not lines[i].startswith(starts) \
                        and not NUMBERED.match(lines[i]):
                    para.append(lines[i])
                    i += 1
                out.append(f"<p>{inline(' '.join(para))}</p>")
        body = "\n".join(out)
        toc = "".join(f'<li><a href="#{slug}">{inline(text)}</a></li>'
                      for slug, text in self.chapters[1:])
        return body.replace("<!--contents-->", f'<nav class="toc"><p class="toc-title">Contents</p><ol>{toc}</ol></nav>')


def font_faces():
    faces = []
    for fam, folder, weights in (("IBM Plex Sans", "ibm-plex-sans", (400, 600, 700)),
                                 ("IBM Plex Mono", "ibm-plex-mono", (400, 600))):
        for w in weights:
            for style in ("normal", "italic"):
                f = FONTS / folder / "files" / f"{folder}-latin-{w}-{style}.woff2"
                if f.exists():
                    faces.append(f"@font-face {{ font-family: '{fam}'; font-weight: {w}; font-style: {style}; "
                                 f"src: url('{f.as_uri()}') format('woff2'); }}")
    assert len(faces) >= 5, f"IBM Plex not found in {FONTS}: run npm install in Document Modelling/build/office"
    return "\n".join(faces)


CSS = '''
@page { size: A4; }
:root { --text: #0f2236; --muted: #4a5d72; --faint: #5f7387; --accent: #1d5fb0; --accent-soft: #e4eefb;
        --line: #dbe3ea; --sunken: #ecf1f5; --own: #0b716d; --own-bg: #ddf3f1; --warn: #8f5a00; --warn-bg: #fdf3df; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { margin: 0; font-family: 'IBM Plex Sans', 'DejaVu Sans', sans-serif; font-size: 10pt; line-height: 1.56;
       color: var(--text); hyphens: manual; }
h1 { font-size: 21pt; font-weight: 600; line-height: 1.2; margin: 0 0 6mm; break-before: page; letter-spacing: -0.01em; }
h1 .part { display: block; font-size: 8.5pt; font-weight: 600; letter-spacing: 0.09em; text-transform: uppercase;
           color: var(--accent); margin-bottom: 1.5mm; }
h2 { font-size: 13.5pt; font-weight: 600; margin: 7mm 0 2.2mm; break-after: avoid; line-height: 1.25; }
h3 { font-size: 11pt; font-weight: 600; margin: 5mm 0 1.5mm; break-after: avoid; }
p { margin: 0 0 2.8mm; orphans: 3; widows: 3; }
ul, ol { margin: 0 0 3mm; padding-left: 5.5mm; }
li { margin-bottom: 1.2mm; }
strong { font-weight: 700; }
a { color: inherit; text-decoration: none; }
sup.cite { font-family: 'IBM Plex Sans', sans-serif; font-size: 0.68em; font-weight: 600; color: var(--accent); line-height: 0; }
sup.cite::before { content: "["; } sup.cite::after { content: "]"; }
code { font-family: 'IBM Plex Mono', 'DejaVu Sans Mono', monospace; font-size: 0.84em; background: var(--sunken);
       padding: 0.05em 0.12em; border-radius: 2px; }
figure { margin: 3mm 0 4mm; break-inside: avoid; }
figcaption { font-size: 7.4pt; font-weight: 600; letter-spacing: 0.07em; text-transform: uppercase; color: var(--muted);
             margin: 0 0 1.3mm; }
pre { margin: 0; padding: 2.8mm 3.5mm; background: var(--sunken); border-radius: 3px; font-family: 'IBM Plex Mono',
      'DejaVu Sans Mono', monospace; font-size: 8.2pt; line-height: 1.45; white-space: pre; overflow: hidden; }
pre code { font: inherit; background: none; padding: 0; }
figure.output pre { background: #fff; border: 1px solid var(--line); }
.run { break-inside: avoid; margin: 3mm 0 4mm; }
.run figure { margin: 0 0 1.6mm; }
.kw { color: var(--accent); } .str { color: var(--warn); } .com { color: var(--muted); }
figure.drawing .scale { overflow: hidden; margin: 1.5mm 0 0; }
figure.drawing .mono { font-family: 'IBM Plex Mono', 'DejaVu Sans Mono', monospace; font-size: 24px; line-height: 1.4;
                       white-space: nowrap; }
figure.drawing .why { font-family: 'IBM Plex Sans', 'DejaVu Sans', sans-serif; font-size: 24px; line-height: 1.4; }
figure.drawing .legend { font-size: 8pt; color: var(--muted); margin: 1.8mm 0 0; }
table { width: 100%; border-collapse: collapse; font-size: 8.7pt; line-height: 1.4; margin: 3mm 0 4.5mm; break-inside: avoid; }
th { text-align: left; font-weight: 600; background: var(--sunken); border-bottom: 1px solid #c3cfda; }
th, td { padding: 1.5mm 2mm; vertical-align: top; border-bottom: 1px solid var(--line); }
td code, th code { font-size: 0.9em; }
table.long { break-inside: auto; }
table.long tr { break-inside: avoid; }
table.long th, table.long td { padding: 1.15mm 2mm; }
thead { display: table-header-group; }
aside.box { margin: 4mm 0; padding: 2.6mm 4mm 0.6mm; border-left: 3px solid; border-radius: 0 3px 3px 0; break-inside: avoid; }
aside.box p { margin-bottom: 2mm; }
.box-title { font-size: 7.6pt; font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase; margin-bottom: 1mm !important; }
aside.think { background: var(--warn-bg); border-color: var(--warn); } aside.think .box-title { color: var(--warn); }
aside.notebook { background: var(--accent-soft); border-color: var(--accent); } aside.notebook .box-title { color: var(--accent); }
aside.exam { background: var(--own-bg); border-color: var(--own); } aside.exam .box-title { color: var(--own); }
.question { font-size: 12.5pt; font-weight: 500; line-height: 1.4; margin: 5mm 0; padding: 1mm 0 1mm 5mm;
            border-left: 4px solid var(--accent); }
.toc { margin: 6mm 0 0; }
.toc-title { font-size: 7.6pt; font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase; color: var(--muted); }
.toc ol { padding-left: 6mm; font-size: 10.5pt; line-height: 1.9; }
.sources { font-size: 9pt; line-height: 1.45; padding-left: 5mm; }
.sources li { margin-bottom: 2mm; }
.cover { height: 247mm; display: flex; flex-direction: column; break-after: page; }
.cover .eyebrow { font-size: 9pt; font-weight: 600; letter-spacing: 0.09em; text-transform: uppercase; color: var(--accent);
                  margin: 28mm 0 5mm; }
.cover .title { font-size: 38pt; font-weight: 600; line-height: 1.08; letter-spacing: -0.015em; margin: 0 0 5mm; }
.cover .subtitle { font-size: 14pt; line-height: 1.35; color: var(--muted); margin: 0 0 14mm; max-width: 140mm; }
.cover figure { max-width: 125mm; }
.cover .author { margin-top: auto; font-size: 11pt; font-weight: 600; margin-bottom: 1mm; }
.cover .course { font-size: 9.5pt; color: var(--muted); }
'''


def cover():
    from kg_opening import dune_lines
    film = dune_lines()[:3]
    assert film[0].startswith("ex:film_tt1160419") and film[-1].endswith("."), film
    return (f'<section class="cover"><p class="eyebrow">Data Models · Lecture notes</p>'
            f'<p class="title">{TITLE}</p><p class="subtitle">{SUBTITLE}</p>'
            f'{figure(film, "turtle", "dune.ttl · the first film of Lantern’s catalogue, as three facts")}'
            f'<p class="author">{AUTHOR}</p><p class="course">The lecture, told as a story, for reading</p></section>')


def build(C, O, cells, out_html):
    notes = Notes(C, O, cells)
    body = notes.render(SOURCE.read_text())
    doc = (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{TITLE}: lecture notes</title>'
           f'<style>{font_faces()}{CSS}</style></head><body>{cover()}{body}</body></html>')
    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(doc, encoding="utf-8")
    words = len(re.sub(r"<[^>]+>", " ", body).split())
    return {"chapters": len(notes.chapters), "checked": notes.checked, "drawings": notes.drawings, "words": words}
