#!/usr/bin/env node
/* Export the Topic 6 code-along deck to PowerPoint and PDF.

     cd office && npm install          once: pptxgenjs, JSZip, the IBM Plex fonts, Lucide icons
     node office/export.js [pptx|pdf]  from build/, after `python build.py deck`

   It reads the Slides artifact's files in out/deck/project and writes
   06-code-along-document-modelling.pptx and .pdf beside the notebook. It needs Playwright
   with Chromium (require('playwright')). Another deck sets DECK_PROJECT, its project folder,
   and DECK_OUT, the path of its files without the extension (build_foundation.py does).

   PDF: the slides' own HTML and deck.css, printed by Chromium in IBM Plex, one slide per page,
   with every click-to-reveal step shown, so it looks like the online deck.

   PPTX: the same HTML is laid out again in Arial and Courier New, fonts PowerPoint has, and
   each box, rule, text block, icon, arrow and table becomes a native PowerPoint object where
   Chromium put it. Text keeps Chromium's line breaks. Code is set in Consolas, narrower than
   Courier New, so it fits the boxes measured for it. Each click-to-reveal step becomes one
   click: its objects fade in together, in the deck's order. The title of each slide is its
   title placeholder; speaker notes come from each slide's <aside>; the sections are the deck's.

   What the Slides type adds to deck.css (the page, tables, icons and arrows) is approximated
   here, in TYPE_CSS, ICONS and arrowPoints.
*/
'use strict';
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');
const PptxGenJS = require('pptxgenjs');
const JSZip = require('jszip');

const HERE = __dirname;
const BUILD = path.dirname(HERE);
const PROJECT = process.env.DECK_PROJECT || path.join(BUILD, 'out', 'deck', 'project');
const OUT = process.env.DECK_OUT || path.join(path.dirname(BUILD), '06-code-along-document-modelling');
const MOD = path.join(HERE, 'node_modules');

const W = 1920, H = 1080;   // a slide, in CSS px
const IN = 1 / 144;         // inches per px: 1920 px is LAYOUT_WIDE's 13.333 in
const PT = 0.5;             // points per px
const BOTTOM = 920;         // content ends above the footer (as in the online deck's checks)

// The deck's colours (deck.css), as the PowerPoint theme's twelve slots
const THEME = {
  name: 'Ocean Paper',
  colors: {
    dk1: '0F2236', lt1: 'FFFFFF', dk2: '4A5D72', lt2: 'ECF1F5',
    accent1: '1D5FB0', accent2: '0B716D', accent3: '1C7547', accent4: '8F5A00',
    accent5: 'B83A2E', accent6: '5F7387', hlink: '1D5FB0', folHlink: '4A5D72',
  },
};
const SANS = 'Arial', MONO = 'Consolas';

// x-icon names the deck uses, as Lucide icons
const ICONS = { Play: 'play', Code: 'code-xml', Database: 'database', Wrench: 'wrench', Clock: 'clock' };

// The Slides type's own styles that deck.css relies on
const TYPE_CSS = `
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
html, body { background: #ffffff; }
@page { size: 1920px 1080px; margin: 0; }
section { width: 1920px; height: 1080px; position: relative; overflow: hidden; break-after: page; }
aside { display: none; }
x-icon, x-shape { display: block; flex-shrink: 0; }
x-icon svg, x-shape svg { display: block; width: 100%; height: 100%; }
table { border-collapse: collapse; }
th, td { border: 2px solid #cbcbcb; padding: 0.35em 0.6em; text-align: left; vertical-align: middle; }
th { font-weight: 600; background: #ededec; }
`;
// Every click-to-reveal step shown
const SHOW_ALL = `.fragment { opacity: 1 !important; transform: none !important; transition: none !important; }`;

const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

function fontFace(family, weight, file) {
  const data = fs.readFileSync(path.join(MOD, '@fontsource', file.split('/')[0], 'files', file.split('/')[1]));
  return `@font-face { font-family: '${family}'; font-style: normal; font-weight: ${weight}; ` +
         `src: url(data:font/woff2;base64,${data.toString('base64')}) format('woff2'); }`;
}

// IBM Plex, as online (for the PDF)
function plexFonts() {
  const out = [];
  for (const sub of ['latin', 'latin-ext']) {
    for (const w of [400, 600, 700]) out.push(fontFace('IBM Plex Sans', w, `ibm-plex-sans/ibm-plex-sans-${sub}-${w}-normal.woff2`));
    for (const w of [400, 600]) out.push(fontFace('IBM Plex Mono', w, `ibm-plex-mono/ibm-plex-mono-${sub}-${w}-normal.woff2`));
  }
  return out.join('\n');
}

// Arial and Courier New under deck.css's font names (for the PPTX's measurements): Liberation
// Sans and Liberation Mono share their widths
function officeFonts() {
  return [
    `@font-face { font-family: 'IBM Plex Sans'; font-weight: 100 599; src: local('Arial'), local('Liberation Sans'), local('LiberationSans'); }`,
    `@font-face { font-family: 'IBM Plex Sans'; font-weight: 600 900; src: local('Arial Bold'), local('Arial-BoldMT'), local('Liberation Sans Bold'), local('LiberationSans-Bold'); }`,
    `@font-face { font-family: 'IBM Plex Mono'; font-weight: 100 599; src: local('Courier New'), local('Liberation Mono'), local('LiberationMono'); }`,
    `@font-face { font-family: 'IBM Plex Mono'; font-weight: 600 900; src: local('Courier New Bold'), local('CourierNewPS-BoldMT'), local('Liberation Mono Bold'), local('LiberationMono-Bold'); }`,
  ].join('\n');
}

function lucide(name) {
  const svg = fs.readFileSync(path.join(MOD, 'lucide-static', 'icons', `${name}.svg`), 'utf8');
  return svg.replace(/<!--[\s\S]*?-->/g, '').replace(/\s(width|height)="24"/g, '').trim();
}

function slideHtml(id) {
  const html = fs.readFileSync(path.join(PROJECT, 'slides', `${id}.html`), 'utf8');
  return html.replace(/<x-icon name="([A-Za-z]+)"><\/x-icon>/g, (m, name) => {
    if (!ICONS[name]) throw new Error(`${id}: no icon for x-icon "${name}"; add it to ICONS`);
    return `<x-icon name="${name}">${lucide(ICONS[name])}</x-icon>`;
  });
}

function documentHtml(deck, fonts) {
  const css = fs.readFileSync(path.join(PROJECT, 'deck.css'), 'utf8');
  return `<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>${esc(deck.title)}</title>
<style>${fonts}\n${TYPE_CSS}\n${css}\n${SHOW_ALL}</style></head>
<body>${deck.order.map(slideHtml).join('\n')}</body></html>`;
}

// What the type does when it draws a slide: x-shape arrows from the element's box and
// background colour, and a column that takes its header cell's alignment
function typeFixups() {
  const arrowPoints = (kind, w, h) => {
    const p = [[0, 0.3], [0.625, 0.3], [0.625, 0.1], [1, 0.5], [0.625, 0.9], [0.625, 0.7], [0, 0.7]];
    return p.map(([x, y]) => `${(kind === 'arrow-left' ? 1 - x : x) * w},${y * h}`).join(' ');
  };
  for (const el of document.querySelectorAll('x-shape')) {
    const kind = el.getAttribute('kind');
    if (kind !== 'arrow-right' && kind !== 'arrow-left') throw new Error(`x-shape kind "${kind}" is not drawn here`);
    const fill = getComputedStyle(el).backgroundColor;
    el.dataset.fill = fill;
    el.style.background = 'none';
    const w = el.offsetWidth, h = el.offsetHeight;
    el.innerHTML = `<svg viewBox="0 0 ${w} ${h}"><polygon points="${arrowPoints(kind, w, h)}" fill="${fill}"/></svg>`;
  }
  for (const t of document.querySelectorAll('table')) {
    const head = t.rows[0];
    if (!head) continue;
    [...head.cells].forEach((th, i) => {
      if (!th.style.textAlign) return;
      for (const r of [...t.rows].slice(1)) if (r.cells[i]) r.cells[i].style.textAlign = th.style.textAlign;
    });
  }
}

// Runs in the page: every slide as a list of items in drawing order
function extractSlides() {
  const px = (v) => parseFloat(v) || 0;
  const rgb = (s) => {
    const m = /rgba?\(([^)]+)\)/.exec(s || '');
    if (!m) return null;
    const p = m[1].split(/[\s,/]+/).filter(Boolean).map(Number);
    return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 };
  };
  const hex = (c) => [c.r, c.g, c.b].map((v) => Math.round(v).toString(16).padStart(2, '0')).join('').toUpperCase();
  const TEXT = new Set(['P', 'H1', 'H2', 'H3', 'TH', 'TD', 'LI']);
  const INLINE = new Set(['SPAN', 'B', 'STRONG', 'I', 'EM', 'CODE', 'BR']);
  const slides = [];

  for (const section of document.querySelectorAll('section')) {
    const S = section.getBoundingClientRect();
    const frags = [...section.querySelectorAll('.fragment')];
    const fragOf = (el) => frags.indexOf(el.closest('.fragment'));
    const rel = (r) => ({ x: r.left - S.left, y: r.top - S.top, w: r.width, h: r.height });
    const items = [];
    let footer = null, titled = false, bottom = 0;

    const fontOf = (cs) => ({ size: px(cs.fontSize), mono: /Mono|Courier/i.test(cs.fontFamily) });
    const runStyle = (cs) => ({
      color: hex(rgb(cs.color)),
      bold: parseInt(cs.fontWeight, 10) >= 600,
      italic: cs.fontStyle === 'italic',
      mono: /Mono|Courier/i.test(cs.fontFamily),
      size: px(cs.fontSize),
      spacing: cs.letterSpacing === 'normal' ? 0 : px(cs.letterSpacing),
      upper: cs.textTransform === 'uppercase',
    });

    // An element's text as Chromium laid it out: lines of runs, and how far right they reach
    function textLines(el, cs) {
      const lh = cs.lineHeight === 'normal' ? px(cs.fontSize) * 1.2 : px(cs.lineHeight);
      const r = el.getBoundingClientRect();
      const top = r.top + px(cs.borderTopWidth) + px(cs.paddingTop);
      const lines = [];
      let right = -Infinity, left = Infinity;
      const range = document.createRange();
      const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
      while (walker.nextNode()) {
        const node = walker.currentNode;
        const style = runStyle(getComputedStyle(node.parentElement));
        const key = JSON.stringify(style);
        for (let i = 0; i < node.data.length; i++) {
          const ch = node.data[i];
          range.setStart(node, i);
          range.setEnd(node, i + 1);
          const rc = [...range.getClientRects()].find((q) => q.width > 0);
          if (!rc) continue;
          const at = Math.max(0, Math.floor((rc.top + rc.height / 2 - top) / lh));
          while (lines.length <= at) lines.push([]);
          lines[at].push({ ch, key, style });
          if (ch !== ' ') { right = Math.max(right, rc.right); left = Math.min(left, rc.left); }
        }
      }
      const out = lines.map((chars) => {
        while (chars.length && chars[0].ch === ' ') chars.shift();
        while (chars.length && chars[chars.length - 1].ch === ' ') chars.pop();
        const runs = [];
        for (const c of chars) {
          const last = runs[runs.length - 1];
          if (last && last.key === c.key) last.text += c.ch;
          else runs.push({ key: c.key, style: c.style, text: c.ch });
        }
        return runs.map(({ style, text }) => ({ style, text: style.upper ? text.toUpperCase() : text }));
      });
      return { lh, lines: out, left: left - S.left, right: right - S.left };
    }

    function textItem(el, cs, frag) {
      for (const c of el.querySelectorAll('*')) {
        if (!INLINE.has(c.tagName)) throw new Error(`${section.id}: <${c.tagName.toLowerCase()}> inside a text block`);
      }
      const r = el.getBoundingClientRect();
      const t = textLines(el, cs);
      const x = r.left - S.left + px(cs.borderLeftWidth) + px(cs.paddingLeft);
      const y = r.top - S.top + px(cs.borderTopWidth) + px(cs.paddingTop);
      const w = r.width - px(cs.borderLeftWidth) - px(cs.paddingLeft) - px(cs.borderRightWidth) - px(cs.paddingRight);
      const align = { right: 'right', end: 'right', center: 'center' }[cs.textAlign] || 'left';
      const item = { kind: 'text', x, y, w, h: t.lines.length * t.lh, lh: t.lh, align, lines: t.lines,
                     font: fontOf(cs), inkLeft: t.left, inkRight: t.right, frag, tag: el.tagName };
      if (!titled && (el.tagName === 'H1' || el.tagName === 'H2')) { item.title = true; titled = true; }
      return item;
    }

    function decorate(el, cs, frag) {
      const r = rel(el.getBoundingClientRect());
      if (r.w <= 0 || r.h <= 0) return;
      const bg = rgb(cs.backgroundColor);
      const sides = ['Top', 'Right', 'Bottom', 'Left'].map((s) => ({
        w: cs[`border${s}Style`] === 'none' ? 0 : px(cs[`border${s}Width`]),
        c: rgb(cs[`border${s}Color`]),
      }));
      const uniform = sides.every((s) => s.w > 0 && s.w === sides[0].w && hex(s.c) === hex(sides[0].c));
      const fill = bg && bg.a > 0 ? hex(bg) : null;
      if (fill || uniform) {
        items.push({ kind: 'rect', ...r, fill, line: uniform ? { w: sides[0].w, color: hex(sides[0].c), dash: cs.borderTopStyle === 'dashed' } : null,
                     radius: px(cs.borderTopLeftRadius), frag });
      }
      if (uniform) return;
      sides.forEach((s, i) => {
        if (!s.w) return;
        const k = s.w / 2;
        const [x1, y1, x2, y2] = [
          [r.x, r.y + k, r.x + r.w, r.y + k],
          [r.x + r.w - k, r.y, r.x + r.w - k, r.y + r.h],
          [r.x, r.y + r.h - k, r.x + r.w, r.y + r.h - k],
          [r.x + k, r.y, r.x + k, r.y + r.h],
        ][i];
        items.push({ kind: 'line', x1, y1, x2, y2, w: s.w, color: hex(s.c), frag });
      });
    }

    function tableItem(t, frag) {
      const rows = [...t.rows];
      const cells = rows.map((row) => [...row.cells]);
      for (const c of cells.flat()) if (c.colSpan > 1 || c.rowSpan > 1) throw new Error(`${section.id}: merged table cells`);
      const first = rel(cells[0][0].getBoundingClientRect());
      const colW = cells[0].map((c) => c.getBoundingClientRect().width);
      const rowH = cells.map((row) => row[0].getBoundingClientRect().height);
      const data = cells.map((row) => row.map((cell) => {
        const cs = getComputedStyle(cell);
        let bg = rgb(cs.backgroundColor);
        if (!bg || bg.a === 0) bg = rgb(getComputedStyle(cell.parentElement).backgroundColor);
        const t = textLines(cell, cs);
        return {
          lines: t.lines, lh: t.lh, font: fontOf(cs), fill: bg && bg.a > 0 ? hex(bg) : null,
          pad: ['Top', 'Right', 'Bottom', 'Left'].map((s) => px(cs[`padding${s}`])),
          borders: ['Top', 'Right', 'Bottom', 'Left'].map((s) => ({
            w: cs[`border${s}Style`] === 'none' ? 0 : px(cs[`border${s}Width`]), color: hex(rgb(cs[`border${s}Color`])),
          })),
          align: { right: 'right', end: 'right', center: 'center' }[cs.textAlign] || 'left',
          valign: { top: 'top', bottom: 'bottom' }[cs.verticalAlign] || 'middle',
        };
      }));
      return { kind: 'table', x: first.x, y: first.y, colW, rowH, cells: data, frag };
    }

    function walk(el) {
      const tag = el.tagName.toUpperCase();
      if (tag === 'ASIDE') return;
      const cs = getComputedStyle(el);
      if (cs.display === 'none' || cs.visibility === 'hidden') return;
      const cls = el.getAttribute('class') || '';
      if (/\bfooter\b/.test(cls)) {
        const texts = [...el.querySelectorAll('.ftext:not(.pn)')].map((p) => p.textContent);
        footer = { texts, ...rel(el.getBoundingClientRect()) };
        return;
      }
      const r = rel(el.getBoundingClientRect());
      bottom = Math.max(bottom, r.y + r.h);
      const frag = fragOf(el);
      if (tag === 'TABLE') { items.push(tableItem(el, frag)); return; }
      if (tag === 'X-ICON') {
        items.push({ kind: 'icon', name: el.getAttribute('name'), color: hex(rgb(cs.color)), svg: el.innerHTML, ...r, frag });
        return;
      }
      if (tag === 'SVG') {
        items.push({ kind: 'svg', svg: el.outerHTML, label: el.getAttribute('aria-label') || '', ...r, frag });
        return;
      }
      if (tag === 'X-SHAPE') {
        items.push({ kind: 'arrow', dir: el.getAttribute('kind'), fill: hex(rgb(el.dataset.fill)), ...r, frag });
        return;
      }
      decorate(el, cs, frag);
      if (TEXT.has(tag)) { items.push(textItem(el, cs, frag)); return; }
      if ([...el.childNodes].some((n) => n.nodeType === 3 && n.data.trim())) {
        throw new Error(`${section.id}: text directly inside <${tag.toLowerCase()} class="${cls}">`);
      }
      for (const c of el.children) walk(c);
    }
    for (const c of section.children) walk(c);

    const aside = section.querySelector('aside');
    slides.push({
      id: section.id, items, footer, bottom, frags: frags.length,
      transition: section.dataset.transition || '',
      notes: aside ? aside.textContent.trim() : '',
    });
  }
  return slides;
}

// ---------------------------------------------------------------- the PowerPoint file

const SCHEME = Object.fromEntries(Object.entries({
  dk1: 'tx1', lt1: 'bg1', dk2: 'tx2', lt2: 'bg2', accent1: 'accent1', accent2: 'accent2', accent3: 'accent3',
  accent4: 'accent4', accent5: 'accent5', accent6: 'accent6',
}).map(([slot, name]) => [THEME.colors[slot], name]));
const col = (hex) => SCHEME[hex] || hex;   // a theme colour where the deck's colour is one

function runsFor(lines) {
  // One paragraph per text block, with a line break (<a:br/>) where Chromium broke the line, so a
  // block still reads, and edits, as one paragraph
  if (!lines.length) return [{ text: '', options: {} }];   // an empty table cell still needs a paragraph
  const out = [];
  lines.forEach((line, i) => {
    if (!line.length) {
      out.push({ text: '\u00a0', options: { softBreakBefore: i > 0 } });
      return;
    }
    line.forEach((run, j) => {
      const st = run.style;
      const options = {
        fontFace: st.mono ? MONO : SANS, fontSize: st.size * PT, bold: st.bold, italic: st.italic,
        color: col(st.color), softBreakBefore: i > 0 && j === 0,
      };
      if (st.spacing) options.charSpacing = st.spacing * PT;
      out.push({ text: run.text.replace(/\u25B6/g, '\u25BA'), options });   // Arial has ► and not ▶
    });
  });
  return out;
}

// pptxgenjs needs a font size on every run of a table cell: an empty line or cell takes the cell's own
function fillSizes(runs, font) {
  const face = font.mono ? MONO : SANS;
  for (const r of runs) if (!r.options.fontSize) Object.assign(r.options, { fontSize: font.size * PT, fontFace: face });
  return runs;
}

const SLACK = 6;   // px of extra width for each text box and table cell, against rounding in another renderer

// Chromium centres a line's glyphs in its line box, half the leading above and half below; PowerPoint and
// LibreOffice put a line's extra height above its glyphs. Raising the text by half the leading puts it
// back where Chromium drew it. Ascent plus descent, in em: Arial 1.117, Consolas about 1.17.
const lift = (lh, font) => (lh - (font.mono ? 1.17 : 1.117) * font.size) / 2;

function addItem(pres, slide, it, n) {
  const name = (base) => `${base} ${n}${it.frag >= 0 ? ` (step ${it.frag + 1})` : ''}`;
  if (it.kind === 'rect') {
    const lw = it.line ? it.line.w : 0;
    const w = it.w - lw, h = it.h - lw;
    const radius = Math.min(Math.max(0, it.radius - lw / 2), Math.min(w, h) / 2);
    slide.addShape(radius > 0 ? pres.shapes.ROUNDED_RECTANGLE : pres.shapes.RECTANGLE, {
      x: (it.x + lw / 2) * IN, y: (it.y + lw / 2) * IN, w: w * IN, h: h * IN,
      fill: it.fill ? { color: col(it.fill) } : { type: 'none' },
      line: it.line ? { color: col(it.line.color), width: it.line.w * PT, ...(it.line.dash ? { dashType: 'dash' } : {}) } : { type: 'none' },
      rectRadius: radius > 0 ? radius * IN : undefined,
      objectName: name(radius > 0 ? 'Box' : 'Band'),
    });
  } else if (it.kind === 'line') {
    slide.addShape(pres.shapes.LINE, {
      x: it.x1 * IN, y: it.y1 * IN, w: (it.x2 - it.x1) * IN, h: (it.y2 - it.y1) * IN,
      line: { color: col(it.color), width: it.w * PT }, objectName: name('Rule'),
    });
  } else if (it.kind === 'text') {
    let x = it.x, w = Math.max(it.w, it.inkRight - it.x);
    if (it.align === 'right') { const l = Math.min(it.x, it.inkLeft); w = it.x + it.w - l + SLACK; x = l - SLACK; }
    else if (it.align === 'center') { x -= SLACK / 2; w += SLACK; }
    else w += SLACK;
    slide.addText(runsFor(it.lines), {
      x: x * IN, y: (it.y - lift(it.lh, it.font)) * IN, w: w * IN, h: it.h * IN, margin: 0, valign: 'top', align: it.align,
      lineSpacing: it.lh * PT, paraSpaceBefore: 0, paraSpaceAfter: 0, fit: 'none', wrap: true,
      isTextBox: true, objectName: it.title ? 'Title' : name('Text'),
    });
    if (it.tag === 'LI' && it.lines.length && it.lines[0].length) {
      // A list item's bullet, where Chromium draws its marker: about 22 px left of the item's text
      const st = it.lines[0][0].style;
      slide.addText([{ text: '\u2022', options: { fontFace: SANS, fontSize: st.size * PT, color: col(st.color) } }], {
        x: (it.x - 34) * IN, y: (it.y - lift(it.lh, it.font)) * IN, w: 24 * IN, h: it.lh * IN, margin: 0, valign: 'top',
        align: 'center', lineSpacing: it.lh * PT, paraSpaceBefore: 0, paraSpaceAfter: 0, fit: 'none', wrap: false,
        isTextBox: true, objectName: name('Bullet'),
      });
    }
  } else if (it.kind === 'icon' || it.kind === 'svg') {
    slide.addImage({
      data: `image/png;base64,${it.png}`, x: it.x * IN, y: it.y * IN, w: it.w * IN, h: it.h * IN,
      objectName: name(it.kind === 'icon' ? 'Icon' : 'Mark'),
      altText: it.kind === 'icon' ? `${it.name} icon` : it.label,
    });
  } else if (it.kind === 'arrow') {
    slide.addShape(it.dir === 'arrow-left' ? pres.shapes.LEFT_ARROW : pres.shapes.RIGHT_ARROW, {
      x: it.x * IN, y: (it.y + it.h * 0.1) * IN, w: it.w * IN, h: it.h * 0.8 * IN,
      fill: { color: col(it.fill) }, line: { type: 'none' }, objectName: name('Arrow'),
    });
  } else if (it.kind === 'table') {
    const rows = it.cells.map((row) => row.map((c) => {
      // margins as in CSS: padding plus half the border; then the text raised as in a text box, and
      // SLACK px more room on the side the text runs towards
      const [t, r, b, l] = c.pad.map((p, i) => p + c.borders[i].w / 2);
      const up = Math.min(lift(c.lh, c.font), t);
      const room = { left: [0, SLACK], right: [SLACK, 0], center: [SLACK / 2, SLACK / 2] }[c.align];
      const margin = [t - up, Math.max(0, r - room[1]), b + up, Math.max(0, l - room[0])];
      return {
        text: fillSizes(runsFor(c.lines), c.font),
        options: {
          fill: c.fill ? { color: col(c.fill) } : undefined,
          border: c.borders.map((s) => (s.w ? { type: 'solid', pt: s.w * PT, color: col(s.color) } : { type: 'none' })),
          margin: margin.map((m) => m * PT),
          valign: c.valign, align: c.align, lineSpacing: c.lh * PT,
        },
      };
    }));
    slide.addTable(rows, {
      x: it.x * IN, y: it.y * IN, w: it.colW.reduce((a, b) => a + b, 0) * IN,
      colW: it.colW.map((v) => v * IN), rowH: it.rowH.map((v) => v * IN), objectName: name('Table'),
    });
  }
}

function sectionTitles(deck) {
  const start = {};
  for (const s of Object.values(deck.sections || {})) start[s.start] = s.description.split(':')[0].trim();
  return start;
}

async function buildPptx(deck, slides, file) {
  const pres = new PptxGenJS();
  pres.layout = 'LAYOUT_WIDE';
  pres.title = deck.title;
  pres.author = 'Tarapong Sreenuch';
  pres.theme = { headFontFace: SANS, bodyFontFace: SANS };

  const withFooter = slides.find((s) => s.footer);
  const title = { placeholder: { options: { name: 'title', type: 'title', x: 128 * IN, y: 188 * IN, w: 1664 * IN, h: 63 * IN,
    fontFace: SANS, fontSize: 28, bold: true, color: col('0F2236'), margin: 0, valign: 'top' }, text: '' } };
  if (withFooter) {
    // The footer in thirds: its texts on the left and in the middle, the slide number on the right
    const f = withFooter.footer, lh = 24 * 1.4, third = f.w / 3, y = (f.y + f.h - lh) * IN;
    const texts = f.texts.slice(0, 2).map((text, i) => ({ text: { text, options: {
      x: (f.x + i * third) * IN, y, w: third * IN, h: lh * IN, margin: 0, valign: 'top', align: i ? 'center' : 'left',
      fontFace: SANS, fontSize: 12, color: col('5F7387'), lineSpacing: lh * PT } } }));
    pres.defineSlideMaster({
      title: 'Content', background: { color: 'FFFFFF' },
      objects: [title, ...texts],
      slideNumber: { x: (f.x + 2 * third) * IN, y, w: third * IN, h: lh * IN, align: 'right',
        valign: 'top', margin: [0, 0, 0, 0], fontFace: SANS, fontSize: 12, color: col('5F7387') },
    });
  }
  pres.defineSlideMaster({ title: 'Opener', background: { color: 'FFFFFF' }, objects: [title] });

  const starts = sectionTitles(deck);
  let section = null;
  for (const s of slides) {
    if (starts[s.id]) { section = starts[s.id]; pres.addSection({ title: section }); }
    const slide = pres.addSlide({ masterName: s.footer ? 'Content' : 'Opener', sectionTitle: section || undefined });
    s.items.forEach((it, i) => addItem(pres, slide, it, i + 1));
    if (s.notes) slide.addNotes(s.notes);
  }
  await pres.writeFile({ fileName: file });
  await finish(file, slides);
}

// ------------------------------------------------- what pptxgenjs does not write

function timingXml(steps, kindOf) {
  let id = 2;
  const clicks = steps.map((spids) => {
    const click = ++id, group = ++id;
    const effects = spids.map((spid, k) => {
      const eff = ++id, set = ++id, anim = ++id;
      const grp = kindOf[spid] === 'pic' ? '' : ' grpId="0"';
      return `<p:par><p:cTn id="${eff}" presetID="10" presetClass="entr" presetSubtype="0" fill="hold"${grp} ` +
        `nodeType="${k === 0 ? 'clickEffect' : 'withEffect'}"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>` +
        `<p:set><p:cBhvr><p:cTn id="${set}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>` +
        `<p:tgtEl><p:spTgt spid="${spid}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst>` +
        `</p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set>` +
        `<p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="${anim}" dur="250"/>` +
        `<p:tgtEl><p:spTgt spid="${spid}"/></p:tgtEl></p:cBhvr></p:animEffect></p:childTnLst></p:cTn></p:par>`;
    }).join('');
    return `<p:par><p:cTn id="${click}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst><p:childTnLst>` +
      `<p:par><p:cTn id="${group}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst>` +
      `<p:childTnLst>${effects}</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>`;
  }).join('');
  const builds = steps.flat().map((spid) => {
    if (kindOf[spid] === 'graphicFrame') return `<p:bldGraphic spid="${spid}" grpId="0"><p:bldAsOne/></p:bldGraphic>`;
    if (kindOf[spid] === 'sp') return `<p:bldP spid="${spid}" grpId="0"${kindOf.text[spid] ? '' : ' animBg="1"'}/>`;
    return '';
  }).join('');
  return '<p:timing><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>' +
    `<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>${clicks}</p:childTnLst></p:cTn>` +
    '<p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>' +
    '<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq>' +
    `</p:childTnLst></p:cTn></p:par></p:tnLst>${builds ? `<p:bldLst>${builds}</p:bldLst>` : ''}</p:timing>`;
}

function finishSlide(xml, s) {
  // unique shape ids, in drawing order (pptxgenjs gives tables and the slide number fixed ids)
  let next = 0;
  xml = xml.replace(/<p:cNvPr id="\d+"/g, () => `<p:cNvPr id="${++next}"`);

  // one <a:pPr> per paragraph, first: pptxgenjs writes the same one before every run
  xml = xml.replace(/<a:p>([\s\S]*?)<\/a:p>/g, (m, body) => {
    let seen = false;
    const once = body.replace(/<a:pPr\b[^>]*?(?:\/>|>[\s\S]*?<\/a:pPr>)/g, (pp) => (seen ? '' : ((seen = true), pp)));
    return `<a:p>${once}</a:p>`;
  });

  // the title text box becomes the slide's title placeholder (pptxgenjs writes <p:cNvPr ...></p:cNvPr>)
  const titled = xml.replace(
    /(<p:cNvPr id="\d+" name="Title"\s*(?:\/>|>\s*<\/p:cNvPr>))\s*<p:cNvSpPr txBox="1"\s*\/>\s*<p:nvPr\s*(?:\/>|>\s*<\/p:nvPr>)/,
    (m, head) => `${head}<p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr><p:nvPr><p:ph type="title"/></p:nvPr>`);
  if (s.items.some((it) => it.title) && titled === xml) throw new Error(`${s.id}: the title did not become a placeholder`);
  xml = titled;

  // arrows: the shaft half the head's height; the head 3/8 of the box's width
  let arrows = 0;
  xml = xml.replace(
    /(name="Arrow [^"]*"[\s\S]*?<a:ext cx="(\d+)" cy="(\d+)"\s*\/>\s*<\/a:xfrm>\s*<a:prstGeom prst="(?:right|left)Arrow">)\s*<a:avLst\s*(?:\/>|>\s*<\/a:avLst>)/g,
    (m, head, cx, cy) => {
      arrows += 1;
      return `${head}<a:avLst><a:gd name="adj1" fmla="val 50000"/>` +
        `<a:gd name="adj2" fmla="val ${Math.round((0.375 * cx / cy) * 100000)}"/></a:avLst>`;
    });
  const want = s.items.filter((it) => it.kind === 'arrow').length;
  if (arrows !== want) throw new Error(`${s.id}: ${want} arrows, ${arrows} shaped`);

  // each object's id, kind and whether it holds text
  const kindOf = { text: {} };
  const byStep = new Map();
  const re = /<p:(sp|pic|graphicFrame|cxnSp)>\s*<p:nv\w+Pr>\s*<p:cNvPr id="(\d+)" name="([^"]*)"/g;
  let m;
  while ((m = re.exec(xml))) {
    const [, kind, id, name] = m;
    kindOf[id] = kind;
    const end = xml.indexOf(`</p:${kind}>`, m.index);
    kindOf.text[id] = /<a:t>[^<]*\S[^<]*<\/a:t>/.test(xml.slice(m.index, end));
    const step = /\(step (\d+)\)$/.exec(name);
    if (step) {
      const k = Number(step[1]);
      if (!byStep.has(k)) byStep.set(k, []);
      byStep.get(k).push(id);
    }
  }
  const steps = [...byStep.keys()].sort((a, b) => a - b).map((k) => byStep.get(k));
  if (steps.length !== s.frags) throw new Error(`${s.id}: ${s.frags} steps in the deck, ${steps.length} in the slide`);

  const transition = s.transition === 'fade' ? '<p:transition spd="med"><p:fade/></p:transition>' : '';
  const timing = steps.length ? timingXml(steps, kindOf) : '';
  if (transition || timing) {
    if (!xml.includes('</p:clrMapOvr>')) throw new Error(`${s.id}: no <p:clrMapOvr> to put the animations after`);
    xml = xml.replace('</p:clrMapOvr>', `</p:clrMapOvr>${transition}${timing}`);
  }
  return xml;
}

async function finish(file, slides) {
  const zip = await JSZip.loadAsync(fs.readFileSync(file));
  const themePart = 'ppt/theme/theme1.xml';
  const scheme = `<a:clrScheme name="${THEME.name}">` + Object.entries(THEME.colors)
    .map(([k, v]) => `<a:${k}><a:srgbClr val="${v}"/></a:${k}>`).join('') + '</a:clrScheme>';
  const theme = (await zip.file(themePart).async('string'))
    .replace(/<a:clrScheme\b[\s\S]*?<\/a:clrScheme>/, scheme)
    .replace(/(<a:(?:theme|fontScheme)\b[^>]*?\bname=")[^"]*"/g, (m, head) => `${head}${THEME.name}"`);
  if (!theme.includes(scheme)) throw new Error('no colour scheme in the theme');
  zip.file(themePart, theme);
  for (let i = 0; i < slides.length; i++) {
    const part = `ppt/slides/slide${i + 1}.xml`;
    zip.file(part, finishSlide(await zip.file(part).async('string'), slides[i]));
  }
  // the same parts without the folder entries pptxgenjs writes, which some cloud services refuse
  const out = new JSZip();
  for (const [name, entry] of Object.entries(zip.files)) {
    if (!entry.dir) out.file(name, await entry.async('nodebuffer'), { createFolders: false });
  }
  fs.writeFileSync(file, await out.generateAsync({ type: 'nodebuffer', compression: 'DEFLATE' }));
}

// ------------------------------------------------------------------------ main

async function rasterize(browser, slides) {
  const page = await browser.newPage({ deviceScaleFactor: 4 });
  const done = new Map();
  for (const it of slides.flatMap((s) => s.items)) {
    if (it.kind !== 'icon' && it.kind !== 'svg') continue;
    const key = `${it.kind}|${it.color || ''}|${it.svg}|${it.w}x${it.h}`;
    if (!done.has(key)) {
      // position:relative: an svg that its page pinned with position:absolute is sized against this box, not the page
      const style = `position:relative;width:${it.w}px;height:${it.h}px${it.color ? `;color:#${it.color}` : ''}`;
      await page.setContent(`<!DOCTYPE html><html><head><style>html,body{margin:0;background:transparent}` +
        `svg{display:block;width:100%;height:100%}</style></head><body><div style="${style}">${it.svg}</div></body></html>`);
      done.set(key, (await page.locator('div').screenshot({ omitBackground: true })).toString('base64'));
    }
    it.png = done.get(key);
  }
  await page.close();
}

async function render(browser, deck, fonts) {
  const page = await browser.newPage({ viewport: { width: W, height: H } });
  await page.setContent(documentHtml(deck, fonts), { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  await page.evaluate(typeFixups);
  return page;
}

async function main() {
  const what = process.argv[2] || 'all';
  if (!['all', 'pdf', 'pptx'].includes(what)) throw new Error(`usage: node office/export.js [pptx|pdf]`);
  const deck = JSON.parse(fs.readFileSync(path.join(PROJECT, 'deck.json'), 'utf8'));
  const browser = await chromium.launch();
  try {
    if (what === 'all' || what === 'pdf') {
      const page = await render(browser, deck, plexFonts());
      await page.pdf({ path: `${OUT}.pdf`, width: `${W}px`, height: `${H}px`, printBackground: true, preferCSSPageSize: true });
      await page.close();
      console.log(`pdf: ${deck.order.length} slides -> ${path.basename(OUT)}.pdf`);
    }
    if (what === 'all' || what === 'pptx') {
      const page = await render(browser, deck, officeFonts());
      const slides = await page.evaluate(extractSlides);
      await page.close();
      for (const s of slides) {
        if (s.bottom > BOTTOM) console.log(`warning: ${s.id} ends at ${Math.round(s.bottom)}px in Arial (limit ${BOTTOM})`);
      }
      await rasterize(browser, slides);
      await buildPptx(deck, slides, `${OUT}.pptx`);
      const steps = slides.reduce((a, s) => a + s.frags, 0);
      console.log(`pptx: ${slides.length} slides, ${steps} click steps -> ${path.basename(OUT)}.pptx`);
    }
  } finally {
    await browser.close();
  }
}

if (require.main === module) main().catch((e) => { console.error(e); process.exit(1); });
module.exports = { render, plexFonts, officeFonts, extractSlides, W, H };
