"""Helpers shared by the notebook cells and the slides, and the registry they fill."""
import html
import json
import re

# ---------------------------------------------------------------- registry
# The part modules (opening.py, part1.py, ...) append to these, in order.

CELLS = []      # notebook cells
SLIDES = []     # (slide id, function(C, O) returning the slide's <section>)
SECTIONS = {}   # deck sections: id -> {"description": ..., "start": slide id}


def slide_fn(fn):
    """Register a slide. Its id is the function's name with _ turned into -."""
    SLIDES.append((fn.__name__.replace("_", "-"), fn))
    return fn


# ---------------------------------------------------------------- notebook


def md(text):
    return {"type": "markdown", "source": text.strip("\n")}


def code(src, label=None, test=None, form=False):
    """A code cell. `label` ties it to a slide (e.g. "1.2"); `test` replaces
    the source in the local test copy only (used for the Colab install cells)."""
    return {"type": "code", "source": src.strip("\n"), "label": label,
            "test": test.strip("\n") if test else None, "form": form}


def check(src, label):
    """A cell that only the local test copy runs, to check the notebook
    itself (for example, that a checkpoint rebuilds what the steps built)."""
    return {"type": "code", "source": src.strip("\n"), "label": label,
            "test": None, "form": False, "test_only": True}


def block(first, last, title):
    """Markdown heading for a run block: the cells a "Your turn" slide names."""
    return md(f"### Your turn: {_span(first, last)} · {title}")


def _span(first, last):
    return first if first == last else f"{first}–{last}"


def step(label, title, body=None, ask=None, task=None):
    """Markdown heading for a numbered step, inside its block. `ask` is the
    question students answer before running the cell; `task` says what to
    write in a cell with blanks (blank_code)."""
    parts = [f"#### ▶ {label} {title}"]
    if body:
        parts.append(body.strip())
    if ask:
        parts.append(f"**Before you run:** {ask.strip()}")
    if task:
        parts.append(f"**Fill in the blanks:** {task.strip()}")
    return md("\n\n".join(parts))


def expect(text):
    return md(f"> **Expected:** {text.strip()}")


def answer(text):
    return md("<details><summary><strong>Answer</strong></summary>\n\n"
              + text.strip() + "\n\n</details>")


# Cells students complete. ___ marks each blank; the notebook keeps the blanks, and the
# local test copy runs the completed cell, so the outputs the slides show are the answer's.
BLANK = "___"
FILLS = {}  # label -> the answers for its blanks, in order


def fill(src, answers):
    """`src` with each ___ replaced, in order, by its answer."""
    parts = src.split(BLANK)
    assert len(parts) == len(answers) + 1, (len(parts) - 1, answers)
    return parts[0] + "".join(a + p for a, p in zip(answers, parts[1:]))


def blank_code(src, label, answers, done):
    """A cell with blanks. `done` is the complete cell the rest of the build uses;
    filling the blanks must give exactly that."""
    src = src.strip("\n")
    assert fill(src, answers) == done.strip("\n"), label
    FILLS[label] = list(answers)
    return code(src, label=label, test=done)


def filled(C, label):
    """The completed code of a cell with blanks, for a slide that shows it done."""
    return fill(C[label], FILLS[label])


def fill_answer(label, src, lang, why):
    """The collapsed Answer under a cell with blanks: the completed cell, then why."""
    fence = {"sql": "sql", "mongo": "javascript", "py": "python", "xml": "xml", "xpath": "xpath",
             "turtle": "turtle", "sparql": "sparql"}[lang]
    return answer(f"```{fence}\n{fill(src.strip(chr(10)), FILLS[label])}\n```\n\n{why.strip()}")


# ------------------------------------------------------------------ slides

SQL_KW = ("SELECT|FROM|LEFT|JOIN|ON|WHERE|ORDER|BY|AND|OR|ALTER|TABLE|ADD|COLUMN|"
          "DEFAULT|INTEGER|INT|TEXT|REAL|VARCHAR|CHAR|DECIMAL|BOOLEAN|TRUE|FALSE|"
          "CREATE|DROP|IF|EXISTS|INSERT|INTO|VALUES|PRIMARY|FOREIGN|KEY|REFERENCES|"
          "NOT|NULL|IS|IN|AS|COUNT|UNION|ALL|JSON")
PY_KW = ("def|for|in|if|is|not|None|return|import|from|try|except|as|and|or|"
         "True|False|while|with|elif|else")

# A notebook magic at the start of a line (%%sql, %sql, %%mongodb) shows as a keyword.
PATTERNS = {
    "sql": re.compile(r"(?P<com>--.*$)|(?P<str>'[^']*')|(?P<kw>^%%?\w+|\b(?:%s)\b)" % SQL_KW),
    "py": re.compile(r"(?P<com>#.*$)|(?P<str>\"[^\"]*\"|'[^']*')|(?P<kw>^%%?\w+|\b(?:%s)\b)" % PY_KW),
    "json": re.compile(r'(?P<kw>"[^"]*"(?=\s*:))|(?P<str>"[^"]*")'),
    # a %%mongodb cell: the magic, keys and true/false/null as keywords, other strings as strings
    "mongo": re.compile(r'(?P<kw>^%%?\w+|"[^"]*"(?=\s*:)|\b(?:true|false|null)\b)|(?P<str>"[^"]*")'),
    # XML, an XSD or a DTD: comments; the magic, tags, and <? ?> and <! > declarations as keywords;
    # attribute values as strings. Text between tags stays plain.
    "xml": re.compile(r'(?P<com><!--.*?-->)|(?P<kw>^%%?\w+|</?[\w:.-]+|/?>|<\?[\w:.-]+|\?>|<!\w+)|(?P<str>"[^"]*")'),
    # an %%xpath cell: the magic as a keyword, quoted values as strings
    "xpath": re.compile(r"""(?P<kw>^%%?\w+)|(?P<str>"[^"]*"|'[^']*')"""),
    # RDF in Turtle: literals (with a datatype or a language tag) and <IRIs> as strings, so that the # in
    # an IRI is not a comment; comments; the magic, @prefix and the keyword a as keywords
    "turtle": re.compile(r"""(?P<str>"[^"]*"(?:\^\^[\w:]+|@[\w-]+)?|<[^>\s]*>)|(?P<com>#.*$)"""
                         r"""|(?P<kw>^%%?\w+|@prefix|@base|(?<=\s)a(?=\s))"""),
    # a %%sparql cell: literals and <IRIs> as strings; comments; the magic, the query's keywords and a
    "sparql": re.compile(r"""(?P<str>"[^"]*"(?:\^\^[\w:]+|@[\w-]+)?|'[^']*'|<[^>\s]*>)|(?P<com>#.*$)"""
                         r"""|(?P<kw>^%%?\w+|\b(?:PREFIX|SELECT|DISTINCT|WHERE|OPTIONAL|FILTER|NOT|EXISTS|"""
                         r"""UNION|MINUS|ORDER|BY|ASC|DESC|LIMIT|OFFSET|GROUP|HAVING|COUNT|SUM|AVG|MIN|MAX|AS|"""
                         r"""ASK|CONSTRUCT|DESCRIBE|SERVICE|BIND|VALUES|LANG|LANGMATCHES|STR|REGEX|BOUND|"""
                         r"""CONTAINS|COALESCE)\b|(?<=\s)a(?=\s))"""),
}


def esc(text):
    return html.escape(text, quote=False)


def _spaces(escaped, line_start=False):
    """Keep indentation and aligned columns: runs of spaces, and a space that
    starts the line, become &#160;."""
    escaped = re.sub(r" {2,}", lambda m: "&#160;" * len(m.group()), escaped)
    return re.sub(r"^ ", "&#160;", escaped) if line_start else escaped


def _plain(line):
    return _spaces(esc(line), line_start=True) if line else "&#160;"


def _highlight(line, lang):
    pat = PATTERNS.get(lang)
    if not line:
        return "&#160;"
    if pat is None:
        return _plain(line)
    out, pos = [], 0
    for m in pat.finditer(line):
        out.append(_spaces(esc(line[pos:m.start()]), line_start=(pos == 0)))
        out.append(f'<span class="{m.lastgroup}">{_spaces(esc(m.group()), line_start=(m.start() == 0))}</span>')
        pos = m.end()
    out.append(_spaces(esc(line[pos:]), line_start=(pos == 0)))
    return "".join(out)


def lines(src, first, last=None):
    """Lines `first`..`last` (1-based, inclusive) of a cell's source."""
    all_lines = src.split("\n")
    return all_lines[first - 1:(last or len(all_lines))]


def panel_code(src_lines, lang="py", cls=""):
    if isinstance(src_lines, str):
        src_lines = src_lines.split("\n")
    body = "<br>".join(_highlight(l, lang).replace(BLANK, f'<span class="blank">{BLANK}</span>')
                       for l in src_lines)
    classes = ("code " + cls).strip()
    return f'<div class="{classes}"><p class="mono">{body}</p></div>'


def panel_answer(rows, cls="fragment", label="Answer"):
    """What fills each blank, and why: the answer a fill-in slide reveals on click.
    `rows` is [(value, why), ...]; the values line up in one column."""
    width = max(len(v) for v, _ in rows) * 14.4 + 8
    body = "".join(f'<div class="ans"><p class="mono filled" style="width:{width:.0f}px">{esc(v)}</p>'
                   f'<p class="why">{esc(w)}</p></div>' for v, w in rows)
    classes = ("out " + cls).strip()
    return f'<div class="{classes}"><p class="label">{esc(label)}</p>{body}</div>'


def panel_out(text, cls="", label="Output"):
    body = "<br>".join(_plain(l) for l in text.split("\n"))
    classes = ("out " + cls).strip()
    return (f'<div class="{classes}"><p class="label">{esc(label)}</p>'
            f'<p class="mono">{body}</p></div>')


def fmt_json(value, width=60, indent=0, lead=0):
    """JSON with each object or array on one line when it fits in `width`
    characters (`lead` = characters already on the line), else one entry per line."""
    one = json.dumps(value, ensure_ascii=False)
    if not isinstance(value, (dict, list)) or not value or lead + len(one) <= width:
        return one
    pad = " " * (indent + 2)
    if isinstance(value, dict):
        parts = []
        for k, v in value.items():
            key = json.dumps(k, ensure_ascii=False) + ": "
            parts.append(pad + key + fmt_json(v, width, indent + 2, len(pad) + len(key)))
        return "{\n" + ",\n".join(parts) + "\n" + " " * indent + "}"
    parts = [pad + fmt_json(v, width, indent + 2, len(pad)) for v in value]
    return "[\n" + ",\n".join(parts) + "\n" + " " * indent + "]"


def compact(text, width=60):
    """A %%mongodb cell's printed output with each document re-printed by
    fmt_json. The words and values are the run's own; only line breaks change."""
    decoder, pos, out = json.JSONDecoder(), 0, []
    while pos < len(text):
        if text[pos] == "{" and (pos == 0 or text[pos - 1] == "\n"):
            doc, end = decoder.raw_decode(text, pos)
            out.append(fmt_json(doc, width))
            pos = end + 1 if text[end:end + 1] == "\n" else end
            continue
        nl = text.find("\n", pos)
        nl = len(text) if nl == -1 else nl
        out.append(text[pos:nl])
        pos = nl + 1
    return "\n".join(out)


def excerpt(text, wanted):
    """The lines of a long %%mongodb output that a slide shows: for each text in `wanted`, the first
    line after the last one shown that contains it, without its indentation. "..." marks lines left out
    between two shown lines. The lines are the run's own."""
    lines = text.split("\n")
    out, pos = [], 0
    for want in wanted:
        i = next(j for j in range(pos, len(lines)) if want in lines[j])
        if out and i > pos:
            out.append("...")
        out.append(lines[i].strip())
        pos = i + 1
    return "\n".join(out)


def panel_docs(text, width=60, cls="", label="Output"):
    """A %%mongodb output panel, with its documents printed compactly."""
    return panel_out(compact(text, width), cls=cls, label=label)


def affected(text):
    """The last "N rows affected." line that a %%sql cell printed."""
    found = re.findall(r"^\d+ rows? affected\.$", text, flags=re.M)
    return found[-1] if found else None


def panel_table(table, cls="", label="Output", status=None):
    """A %%sql result as Colab shows it: the row-count line, then the table.
    `table` is {"header": [...], "rows": [[...], ...]}, read from the run's HTML."""
    head = "".join(f"<th>{esc(h)}</th>" for h in table["header"])
    body = "".join("<tr>" + "".join(f"<td>{esc(v)}</td>" for v in row) + "</tr>"
                   for row in table["rows"])
    status_html = f'<p class="mono">{esc(status)}</p>' if status else ""
    classes = ("out " + cls).strip()
    return (f'<div class="{classes}"><p class="label">{esc(label)}</p>{status_html}'
            f'<table class="rt"><tr class="rhead">{head}</tr>{body}</table></div>')


def pill(kind, text, icon):
    return f'<div class="pill {kind}"><x-icon name="{icon}"></x-icon><p>{esc(text)}</p></div>'


def run(label):
    return pill("run", label, "Play")


def turn(first, last):
    """The cue on the first slide of a run block: the cells to run."""
    return pill("turn", f"Your turn: {_span(first, last)}", "Code")


ASK = pill("ask", "Before you run", "Clock")
FILL = pill("ask", "Fill in the blanks", "Wrench")
CHECKPOINT = pill("checkpoint", "Checkpoint", "Database")

# Ocean's state marks: a circle in the state's tone (kelp-700, amber-700, coral-700) with
# its mark in white: a tick, a clock, a cross. The words still say what happened.
MARK_TONES = {"good": "#1c7547", "warn": "#8f5a00", "bad": "#b83a2e"}
MARK_PATHS = {"good": "M12 20.5 L17.5 26 L28.5 14.5",
              "warn": "M20 10.5 V20 L26.5 24",
              "bad": "M14 14 L26 26 M26 14 L14 26"}
MARK_WORDS = {"good": "Works", "warn": "Caution", "bad": "Fails"}


def mark(tone):
    return (f'<svg class="mark" width="40" height="40" viewBox="0 0 40 40" aria-label="{MARK_WORDS[tone]}">'
            f'<circle cx="20" cy="20" r="20" fill="{MARK_TONES[tone]}"/>'
            f'<path d="{MARK_PATHS[tone]}" fill="none" stroke="#ffffff" stroke-width="3.5" '
            f'stroke-linecap="round" stroke-linejoin="round"/></svg>')


def _marked_notes(body):
    """A note with a state (bad, good or warn) gets its mark before the words:
    <p class="note bad ...">text</p> becomes <div class="note bad ...">mark<p>text</p></div>."""
    def one(m):
        tone = next((t for t in ("bad", "good", "warn") if t in m.group(1).split()), None)
        if tone is None:
            return m.group(0)
        return f'<div class="{m.group(1)}">{mark(tone)}<p>{m.group(2)}</p></div>'
    return re.sub(r'<p class="(note\b[^"]*)">(.*?)</p>', one, body, flags=re.S)


def recap(label, text):
    """On a part's title slide: what the part before it showed, in a sentence."""
    return f'<div class="recap"><p class="label">{esc(label)}</p><p class="body">{text}</p></div>'


# The accent bar that opens the cover, part titles and statements
BAR = '<div class="bar"></div>'

# On every slide but the cover, as in the course's other lecture decks:
# the lecturer on the left, the topic in the middle, the slide number on the right.
# Another deck built with this kit sets TOPIC before its slides are drawn.
TOPIC = "Topic 6 · Document Modelling"


def footer_html():
    return ('<div class="footer"><p class="ftext">Tarapong Sreenuch PhD</p>'
            f'<p class="ftext">{esc(TOPIC)}</p>'
            '<p class="ftext pn"></p></div>')


def slide(sid, *, body, notes, title=None, eyebrow=None, tags=(), cls="",
          transition="fade", footer=True):
    head = ""
    if eyebrow or tags or title:
        top = (f'<div class="topline"><p class="eyebrow">{eyebrow or ""}</p>'
               f'<div class="tags">{"".join(tags)}</div></div>')
        head = f'<div class="head">{top}' + (f"<h2>{title}</h2>" if title else "") + "</div>"
    cls_attr = f' class="{cls}"' if cls else ""
    body = _marked_notes(body.strip())
    if "opener" in cls.split() and 'class="bar"' not in body:
        body = BAR + "\n" + body
    parts = [f'<section id="{sid}"{cls_attr} data-transition="{transition}">']
    if head:
        parts.append(head)
    parts.append(body)
    if footer:
        parts.append(footer_html())
    parts.append(f"<aside>{esc(notes.strip())}</aside>")
    parts.append("</section>")
    return "\n".join(parts) + "\n"
