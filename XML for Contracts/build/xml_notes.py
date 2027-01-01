"""Topic 7's lecture notes: the lecture told as a story, for reading, as a PDF.

The text is xml_notes.md, in a small Markdown: # ## ### headings, paragraphs, - lists, | tables
(\\| for a | in a cell), `code`, **bold**, *italic*, [n] for source n, lines that start with < as
HTML, and boxes: "> [think] ..." (Before you read on), "> [notebook] ...", "> [exam] ...".

Its fenced blocks are checked against the same data as the notebook and the slides, so that the
three agree. The words after ``` say what a block is:
  xml|dtd|json|text file=F     an excerpt of data file F: its lines must be in F, in order
                               ("…" lines skipped); a JSON block must be a value in F
  xml cell=L                   lines of the notebook cell of step L
  xml cells                    lines of some cell of the notebook (an Answer, for example)
  xpath file=F [ns=p,q] [out=L]
                               a path, run here on F (with lxml when it has prefixes); with out=L,
                               its result must be the notebook's output for step L
  cell L [short=…]             step L's cell and its output from the notebook's run
  out L [short=…] [bare]       step L's output alone; short=F, parser, dtd or rng cut the messages to
                               "line N: …", as the slides do; bare leaves out the first and last lines
  run no-issuedate             first-try.xml without its IssueDate, against the schema, run here
  check                        not shown: lines "F [ns=p,q] | path | result" that must hold
  tree, words, checks, contents
                               Part 1's invoice tree, the notebook's word list, the three checks,
                               and the list of chapters
  nbtable cell="…"             the first table of the notebook's markdown cell that holds the text
Any label="…" becomes the block's caption.
"""
import html
import json
import re
import subprocess
import tempfile
from pathlib import Path

from lxml import etree

from kit import PATTERNS
from xml_data import TEXT, wrap
from xml_part1 import TREE
from xml_part2 import _short

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "xml_notes.md"
FONTS = HERE.parent.parent / "Document Modelling" / "build" / "office" / "node_modules" / "@fontsource"
# The namespaces as the files declare them; Notes checks that the Setup cell stores the same URIs
_UBL = etree.fromstring(TEXT["invoice-ubl.xml"].encode()).nsmap
NS = {"inv": _UBL[None], "cac": _UBL["cac"], "cbc": _UBL["cbc"],
      "tei": etree.fromstring(TEXT["castlist.xml"].encode()).nsmap[None]}
WIDTH = 92          # characters of code that fit the page at the normal code size
TITLE = "XML for Contracts"
SUBTITLE = "Write an invoice in XML, check it against a schema, and read it with XPath"
AUTHOR = "Tarapong Sreenuch"
BOX_TITLES = {"think": "Before you read on", "notebook": "In the notebook", "exam": "In the exam"}
NO_PAGE_BREAK = set()


# ---------------------------------------------------------------- running XPath on the data
class Data:
    """The data files in a folder of their own, as the notebook's folder holds them."""

    def __init__(self):
        self.dir = Path(tempfile.mkdtemp(prefix="notes-"))
        for name, text in TEXT.items():
            (self.dir / name).write_text(text, encoding="utf-8")

    def xpath(self, file, expr, ns=()):
        """What %%xpath prints: xmllint for a plain path, lxml when the path uses prefixes."""
        if ns:
            result = etree.parse(str(self.dir / file)).xpath(expr, namespaces={p: NS[p] for p in ns})
            return fmt(result)
        run = subprocess.run(["xmllint", "--xpath", expr, file], cwd=self.dir, capture_output=True, text=True)
        if "XPath set is empty" in run.stderr:
            return "(no results)"
        assert run.returncode == 0, (expr, run.stderr)
        return run.stdout.rstrip("\n")

    def without_issuedate(self):
        """first-try.xml with its IssueDate line taken out, against the schema: one message only."""
        lines = TEXT["first-try.xml"].split("\n")
        kept = [l for l in lines if "<IssueDate>" not in l]
        assert len(kept) == len(lines) - 1
        (self.dir / "no-date" / "first-try.xml").parent.mkdir(exist_ok=True)
        (self.dir / "no-date" / "first-try.xml").write_text("\n".join(kept), encoding="utf-8")
        (self.dir / "no-date" / "invoice.xsd").write_text(TEXT["invoice.xsd"], encoding="utf-8")
        run = subprocess.run(["xmllint", "--noout", "--schema", "invoice.xsd", "first-try.xml"],
                             cwd=self.dir / "no-date", capture_output=True, text=True)
        msgs = _short(run.stderr, "first-try.xml")
        assert len(msgs) == 1 and "'Supplier'" in msgs[0] and "IssueDate" in msgs[0], run.stderr
        assert "first-try.xml fails to validate" in run.stderr
        return "\n".join(["✗ Validation failed:", *msgs, "first-try.xml fails to validate"])


def fmt(result):
    if isinstance(result, bool):
        return "true" if result else "false"
    if isinstance(result, float):
        return str(int(result)) if result == int(result) else repr(result)
    if isinstance(result, list):
        if not result:
            return "(no results)"
        return "\n".join(etree.tostring(x, encoding=str, with_tail=False) if isinstance(x, etree._Element)
                         else str(x) for x in result)
    return str(result)


def short(output, how, bare=False):
    """An output with xmllint's messages cut to "line N: ...", as the slides show them."""
    lines = output.split("\n")
    if how == "parser":
        msgs = [re.sub(r"^slips\.xml:(\d+): parser error : ", r"line \1: ", l) for l in lines if "parser error" in l]
    elif how == "rng":
        msgs = [re.sub(r"^\S+?\.xml:(\d+): element \w+: Relax-NG validity error : ", r"line \1: ", l)
                for l in lines if "Relax-NG validity error" in l]
    elif how == "dtd":
        msgs = [re.sub(r"^first-try\.xml:(\d+): element \w+: validity error : ", r"line \1: ", l)
                for l in lines if "validity error" in l]
    else:
        msgs = _short(output, how)
    assert msgs, output
    if bare or how == "parser":
        return "\n".join(msgs)
    return "\n".join([lines[0], *msgs, lines[-1]])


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


def json_value_in(value, data):
    if value == data:
        return True
    children = data.values() if isinstance(data, dict) else data if isinstance(data, list) else []
    return any(json_value_in(value, c) for c in children)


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


def output(text, label="Output"):
    return figure(wrap(text, WIDTH).split("\n"), None, label, cls="output")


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


class Notes:
    def __init__(self, C, O, cells):
        self.C, self.O = C, O
        self.cell_sources = [c["source"] for c in cells]
        self.all_cells = "\n".join(self.cell_sources)
        self.words = next(c["source"] for c in cells if "**Words used today**" in c["source"])
        for prefix, uri in NS.items():
            assert f'{prefix.upper()} = "{uri}"' in self.all_cells, f"the Setup cell does not store {prefix}"
        self.data = Data()
        self.chapters = []          # (id, text) of each # heading
        self.checked = 0            # blocks checked against the data

    # one fenced block
    def fence(self, info, body):
        kind, opts, words = options(info)
        label = opts.get("label")
        src = "\n".join(body)
        if kind in ("xml", "dtd", "json", "text"):
            if "file" in opts:
                if kind == "json":
                    assert json_value_in(json.loads(src), json.loads(TEXT[opts["file"]])), src[:80]
                else:
                    in_order(src, TEXT[opts["file"]], opts["file"])
                self.checked += 1
            elif "cell" in opts:
                whole = self.C[opts["cell"]]
                whole = whole.split('"""')[1] if '"""' in whole else whole    # XML inside a Python string
                in_order(src, whole, f"cell {opts['cell']}")
                self.checked += 1
            elif "cells" in words:
                in_order(src, self.all_cells, "the notebook's cells")
                self.checked += 1
            lang = {"dtd": "xml", "text": None}.get(kind, kind)
            return figure(body, lang, label)
        if kind == "xpath":
            file, ns = opts["file"], [p for p in opts.get("ns", "").split(",") if p]
            result = self.data.xpath(file, src, ns)
            if "out" in opts:
                assert result.rstrip() == self.O[opts["out"]].rstrip(), (opts["out"], result, self.O[opts["out"]])
            self.checked += 1
            magic = " ".join(["%%xpath", *[f"--ns {p}={{{p.upper()}}}" for p in ns], file])
            return ('<div class="run">' + figure([magic, *body], "xpath", label)
                    + output(result) + "</div>")
        if kind in ("cell", "out"):
            step = words[0]
            text = self.O[step]
            if "short" in opts:
                text = short(text, opts["short"], bare="bare" in words)
            self.checked += 1
            if kind == "out":
                return output(text, label or "Output")
            return ('<div class="run">' + figure(self.C[step].split("\n"), "xpath", label)
                    + output(text, "Output, shortened" if "short" in opts else "Output") + "</div>")
        if kind == "run":
            assert words == ["no-issuedate"], words
            self.checked += 1
            return output(self.data.without_issuedate(), label or "Output")
        if kind == "check":
            for line in body:
                where, expr, want = [p.strip() for p in line.split("|")]
                file, _, ns = where.partition(" ns=")
                got = "; ".join(l.strip() for l in self.data.xpath(file, expr, ns.split(",") if ns else ()).split("\n"))
                assert got == want, (line, got)
                self.checked += 1
            return ""
        if kind == "tree":
            return figure(TREE.split("\n"), None, "invoice.xml · as a tree")
        if kind == "nbtable":
            source = next(c for c in self.cell_sources if opts["cell"] in c)
            self.checked += 1
            return table([l for l in source.split("\n") if l.startswith("|")])
        if kind == "words":
            rows = [l for l in self.words.split("\n") if l.startswith("|")]
            return table(rows)
        if kind == "checks":
            return CHECKS
        if kind == "contents":
            return "<!--contents-->"
        raise ValueError(f"unknown block: {info}")

    def heading(self, level, text):
        slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
        if level == 1:
            self.chapters.append((slug, text))
            cls = ' class="no-break"' if text in NO_PAGE_BREAK else ""
            part, sep, title = text.partition(" · ")
            inner = (f'<span class="part">{inline(part)}</span>{inline(title)}' if sep else inline(text))
            return f'<h1 id="{slug}"{cls}>{inner}</h1>'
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
            elif line.startswith("<"):
                out.append(line)
                i += 1
            else:
                para = []
                while i < len(lines) and lines[i].strip() and not lines[i].startswith(starts):
                    para.append(lines[i])
                    i += 1
                out.append(f"<p>{inline(' '.join(para))}</p>")
        body = "\n".join(out)
        toc = "".join(f'<li><a href="#{slug}">{inline(text)}</a></li>'
                      for slug, text in self.chapters[1:])
        return body.replace("<!--contents-->", f'<nav class="toc"><p class="toc-title">Contents</p><ol>{toc}</ol></nav>')


CHECKS = '''<div class="checks">
<div class="check"><p class="n">1</p><p class="t">Well-formed</p><p class="d">XML’s own rules. Any parser checks them.</p><p class="when">Part 1’s three mistakes gave seven messages: fix the first, then check again.</p></div>
<div class="arrow">→</div>
<div class="check"><p class="n">2</p><p class="t">Valid</p><p class="d">The network’s XSD, read one element at a time with the contract card.</p><p class="when">The first try broke it in five places (Part 2).</p></div>
<div class="arrow">→</div>
<div class="check"><p class="n">3</p><p class="t">Correct</p><p class="d">Peppol’s business rules, which are XPath tests, and Kopi Tech’s own.</p><p class="when">The second try failed BR-CO-10 (Part 3).</p></div>
</div>'''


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
h1.no-break { break-before: auto; margin-top: 10mm; font-size: 16pt; }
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
.checks { display: flex; align-items: stretch; gap: 2mm; margin: 4mm 0 5mm; break-inside: avoid; }
.check { flex: 1; border: 1px solid var(--line); border-top: 3px solid var(--accent); border-radius: 3px; padding: 3mm; }
.check p { margin: 0 0 1.5mm; font-size: 8.8pt; line-height: 1.4; }
.check .n { font-size: 8pt; font-weight: 600; color: var(--accent); }
.check .t { font-size: 12pt; font-weight: 600; }
.check .when { color: var(--muted); margin-bottom: 0; }
.arrow { align-self: center; color: var(--faint); font-size: 14pt; }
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
    xml = TEXT["invoice.xml"].split("\n")
    start = next(i for i, l in enumerate(xml) if l.strip() == "<InvoiceLine>")
    line = [l[len(xml[start]) - len(xml[start].lstrip()):] for l in xml[start:start + 6]]
    assert line[-1].strip() == "</InvoiceLine>", line
    return (f'<section class="cover"><p class="eyebrow">Data Models · Topic 7 · Lecture notes</p>'
            f'<p class="title">{TITLE}</p><p class="subtitle">{SUBTITLE}</p>'
            f'{figure(line, "xml", "invoice.xml · one line of Kopi Tech’s invoice")}'
            f'<p class="author">{AUTHOR}</p><p class="course">The lecture, told as a story, for reading</p></section>')


def build(C, O, cells, out_html):
    notes = Notes(C, O, cells)
    body = notes.render(SOURCE.read_text())
    doc = (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{TITLE}: lecture notes</title>'
           f'<style>{font_faces()}{CSS}</style></head><body>{cover()}{body}</body></html>')
    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(doc, encoding="utf-8")
    words = len(re.sub(r"<[^>]+>", " ", body).split())
    return {"chapters": len(notes.chapters), "checked": notes.checked, "words": words}
