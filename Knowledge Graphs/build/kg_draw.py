"""Node-and-edge drawings of RDF graphs for the Knowledge Graphs slides.

A drawing is one host <div> of a fixed size. In it, first one <svg> with the edges (a line, and a triangle
for each arrowhead), then the nodes as pinned boxes that hold their own words, then each edge's label as a
pinned <p>. That is the Slides format's way for a diagram whose words stay text (diagrams.md, "Fallback"),
and what Document Modelling's office exporter turns into one picture, shapes and text boxes.

The drawings keep one notation, said on the first slide that has one: a URI is an oval, a literal a grey
box, and a query's variable a dashed oval. An edge goes from subject to object, labelled with its
predicate. Colour never says a thing alone: a legend says it in words.
"""
import math

from kit import esc

INK, MUTED, FAINT = "#0f2236", "#4a5d72", "#7d8ca0"
ACCENT, WARN, GOOD = "#1d5fb0", "#8f5a00", "#1c7547"
PAGE, SUNKEN = "#ffffff", "#ecf1f5"
CHAR = 14.4              # width of one character of .mono text (24px)
SANS = 12.6              # about the width of one character of 24px IBM Plex Sans
TEXT_H = 34              # height of one line of 24px text (line-height 1.4)
NODE_H, NODE_H2 = 56, 90  # a node with one line of text, and with a second, smaller line
EDGE_W = 3
# edge style -> (colour of the line and of its label, dash pattern or None)
STYLES = {"": (MUTED, None), "b": (WARN, None), "new": (GOOD, "10 7"), "var": (ACCENT, None),
          "bind": (ACCENT, "2 8"), "wd": ("#0b716d", None), "link": (ACCENT, None)}


class Node:
    """A node of a drawing: its words, its centre, and what it is (uri, literal or var)."""

    def __init__(self, text, cx, cy, kind="uri", sub=None, w=None):
        self.text, self.cx, self.cy, self.kind, self.sub = text, cx, cy, kind, sub
        need = max(len(text) * CHAR, len(sub or "") * SANS) + 48
        self.w = int(math.ceil((w or need) / 2) * 2)
        self.h = NODE_H2 if sub else NODE_H

    @property
    def left(self):
        return self.cx - self.w / 2

    @property
    def top(self):
        return self.cy - self.h / 2

    def inside(self, x, y):
        hw, hh = self.w / 2, self.h / 2
        dx, dy = abs(x - self.cx), abs(y - self.cy)
        if self.kind == "literal":
            return dx <= hw and dy <= hh
        r = hh                              # an oval: a box with half circles at its two ends
        if dx <= hw - r:
            return dy <= hh
        return (dx - (hw - r)) ** 2 + dy ** 2 <= r * r

    def edge_point(self, tx, ty):
        """Where the line from this node's centre toward (tx, ty) crosses its outline."""
        lo, hi = 0.0, 1.0
        for _ in range(40):
            mid = (lo + hi) / 2
            if self.inside(self.cx + (tx - self.cx) * mid, self.cy + (ty - self.cy) * mid):
                lo = mid
            else:
                hi = mid
        return self.cx + (tx - self.cx) * hi, self.cy + (ty - self.cy) * hi

    def html(self):
        lit, var = self.kind == "literal", self.kind == "var"
        border = f"2px solid {FAINT}" if lit else (f"3px dashed {ACCENT}" if var else f"3px solid {INK}")
        radius = 6 if lit else self.h // 2
        colour = ACCENT if var else INK
        inner = f'<p class="mono" style="margin:0;color:{colour}">{esc(self.text)}</p>'
        if self.sub:
            inner += f'<p class="why" style="margin:0;white-space:nowrap;color:{MUTED}">{esc(self.sub)}</p>'
        return (f'<div style="position:absolute;left:{self.left:.0f}px;top:{self.top:.0f}px;width:{self.w}px;'
                f'height:{self.h}px;box-sizing:border-box;border:{border};border-radius:{radius}px;'
                f'background:{SUNKEN if lit else PAGE};display:flex;flex-direction:column;align-items:center;'
                f'justify-content:center">{inner}</div>')


def _label_box(x1, y1, x2, y2, w, h, side, t, gap=10):
    """The top-left corner for a label w x h beside the segment, on `side`, at fraction t along it,
    kept `gap` px clear of the line over the label's whole width or height."""
    mx, my = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
    if side in ("above", "below"):
        left = mx - w / 2
        if abs(x2 - x1) < 1e-6:
            ys = [my]
        else:
            slope = (y2 - y1) / (x2 - x1)
            ys = [my + slope * (left - mx), my + slope * (left + w - mx)]
        top = min(ys) - gap - h if side == "above" else max(ys) + gap
        return left, top
    top = my - h / 2
    if abs(y2 - y1) < 1e-6:
        xs = [mx]
    else:
        inv = (x2 - x1) / (y2 - y1)
        xs = [mx + inv * (top - my), mx + inv * (top + h - my)]
    left = max(xs) + gap if side == "right" else min(xs) - gap - w
    return left, top


def draw(nodes, edges, width, height, alt, cls=""):
    """A drawing. `nodes` maps a key to a Node; `edges` is a list of (from key, to key, label, options)
    where options may give style ("", "b", "new", "var"), side ("above", "below", "left", "right"),
    t (where along the edge the label sits, 0 to 1) and dx, dy (a last nudge for the label)."""
    lines, labels = [], []
    for a_key, b_key, text, *rest in edges:
        opt = rest[0] if rest else {}
        a, b = nodes[a_key], nodes[b_key]
        colour, dash = STYLES[opt.get("style", "")]
        x1, y1 = a.edge_point(b.cx, b.cy)
        x2, y2 = b.edge_point(a.cx, a.cy)
        length = math.hypot(x2 - x1, y2 - y1)
        ux, uy = (x2 - x1) / length, (y2 - y1) / length
        tx, ty = x2 - ux * 3, y2 - uy * 3                     # the tip, just short of the outline
        bx, by = tx - ux * 18, ty - uy * 18                   # the middle of the head's base
        px, py = -uy * 8, ux * 8
        sx, sy = x1 + ux * 2, y1 + uy * 2
        dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
        if opt.get("head", True):
            lines.append(f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{bx:.1f}" y2="{by:.1f}" stroke="{colour}" '
                         f'stroke-width="{EDGE_W}" stroke-linecap="round"{dash_attr}/>'
                         f'<polygon points="{tx:.1f},{ty:.1f} {bx + px:.1f},{by + py:.1f} {bx - px:.1f},{by - py:.1f}" '
                         f'fill="{colour}"/>')
        else:
            lines.append(f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{tx:.1f}" y2="{ty:.1f}" stroke="{colour}" '
                         f'stroke-width="{EDGE_W}" stroke-linecap="round"{dash_attr}/>')
        if text:
            w, h = len(text) * CHAR + 4, TEXT_H
            side = opt.get("side", "above" if abs(x2 - x1) >= abs(y2 - y1) else "right")
            left, top = _label_box(sx, sy, tx, ty, w, h, side, opt.get("t", 0.5))
            left, top = left + opt.get("dx", 0), top + opt.get("dy", 0)
            labels.append(f'<p class="mono" style="position:absolute;left:{left:.0f}px;top:{top:.0f}px;'
                          f'width:{w:.0f}px;margin:0;color:{colour}">{esc(text)}</p>')
        for n in (a, b):
            assert 0 <= n.left and n.left + n.w <= width and 0 <= n.top and n.top + n.h <= height, (n.text, width, height)
    svg = (f'<svg aria-label="{esc(alt)}" style="position:absolute;left:0;top:0" width="{width}" height="{height}" '
           f'viewBox="0 0 {width} {height}">' + "".join(lines) + "</svg>")
    boxes = "".join(n.html() for n in nodes.values())
    klass = f"graph {cls}".strip()
    return (f'<div class="{klass}" style="position:relative;width:{width}px;height:{height}px;flex-shrink:0">'
            + svg + boxes + "".join(labels) + "</div>")


def alt_text(edges, nodes):
    """The drawing's triples in words, for its aria-label: what a screen reader says for the picture."""
    return "; ".join(f"{nodes[a].text} {t or '→'} {nodes[b].text}" for a, b, t, *_ in edges)


def legend(items):
    """One line that says what each kind of edge means, in words: [(style, words), ...]."""
    parts = []
    for style, words in items:
        colour, dash = STYLES[style]
        mark = "- - -" if dash else "——"
        parts.append(f'<span style="color:{colour};font-weight:700">{mark}</span> {esc(words)}')
    return '<p class="why" style="margin:0">' + "&#160;&#160;&#160;".join(parts) + "</p>"
