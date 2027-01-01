// Write the lecture notes as a Word file, for editing: the same HTML that notes_pdf.js prints, in Word's
// own styles (Title, Heading 1 and 2, lists, tables, a style for each kind of box), on A4 with the PDF's
// margins. Calibri and Consolas, which come with Word, stand in for IBM Plex, so the file looks the same
// on any computer that has Word. Colours and column widths are read from the page as it prints. A drawing
// of a graph goes in as a picture of it, taken from the same page, with its alt text and its legend.
//   node notes_docx.js notes.html notes.docx MARK     (NODE_PATH must find playwright, and docx from
//                                                     Document Modelling/build/office)
// MARK goes in the file's "last modified by", so the build can tell this file from one saved in Word.
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');
const D = require('docx');
const JSZip = require('jszip');
const AUTO = D.LineRuleType.AUTO;   // written out: LibreOffice does not read a missing rule as auto

const FOOTER = 'Knowledge Graphs · Lecture notes';                      // as in notes_pdf.js
const BODY = 'Calibri', MONO = 'Consolas';
const tw = mm => Math.round(mm * 1440 / 25.4);                             // millimetres to twips
const PAGE = { width: 11906, height: 16838 };                              // A4, 210 x 297 mm
const MARGIN = { top: tw(18), right: tw(20), bottom: tw(20), left: tw(20) };  // as in notes_pdf.js
const WIDTH = PAGE.width - MARGIN.left - MARGIN.right;                     // 9638 twips, 170 mm
const GAP = 227;                                                           // 4 mm after a box or a table
const PAD = 200;                                                           // left and right, in a code box
const MONO_EM = 0.602;   // the widest monospaced font a reader may have in place of Consolas (0.55 em)

// In the browser: the notes as blocks of runs, with the colours and widths that the print styles give
function walk() {
  const css = n => getComputedStyle(n);
  const hex = c => {            // "rgb(r, g, b)" to "RRGGBB"; a transparent colour is white, as on the page
    const v = c.match(/[\d.]+/g);
    return v.length > 3 && +v[3] === 0 ? 'FFFFFF' : v.slice(0, 3).map(x => (+x).toString(16).padStart(2, '0')).join('').toUpperCase();
  };
  const text = n => n ? n.textContent.replace(/\s+/g, ' ').trim() : '';
  const runs = (node, f = {}) => {
    const out = [];
    for (const n of node.childNodes) {
      if (n.nodeType === Node.TEXT_NODE) { if (n.nodeValue) out.push({ ...f, t: n.nodeValue }); continue; }
      if (n.nodeType !== Node.ELEMENT_NODE) continue;
      const tag = n.localName, cls = n.classList, g = { ...f };
      if (tag === 'br') { out.push({ br: true }); continue; }
      if (tag === 'strong' || tag === 'b') g.b = true;
      if (tag === 'em' || tag === 'i') g.i = true;
      if (tag === 'code') g.code = true;
      if (tag === 'span' && ['kw', 'str', 'com'].some(c => cls.contains(c))) g.c = hex(css(n).color);
      if (tag === 'a' && (n.getAttribute('href') || '').startsWith('#')) g.link = n.getAttribute('href').slice(1);
      if (tag === 'sup') {
        Object.assign(g, { sup: true, b: true, c: hex(css(n).color) });
        if (cls.contains('cite')) { out.push({ ...g, t: '[' }, ...runs(n, g), { ...g, t: ']' }); continue; }  // CSS adds these
      }
      out.push(...runs(n, g));
    }
    return out;
  };
  const figure = e => {
    const pre = e.querySelector('pre'), cap = e.querySelector('figcaption'), output = e.classList.contains('output');
    const lines = [[]];
    for (const r of runs(pre)) (r.t || '').split('\n').forEach((part, k) => {
      if (k) lines.push([]);
      if (part) lines[lines.length - 1].push({ ...r, t: part, code: false });
    });
    while (lines.length > 1 && !lines[lines.length - 1].length) lines.pop();
    return { type: 'figure', caption: cap ? text(cap) : null, lines, fill: hex(css(pre).backgroundColor),
             border: output ? hex(css(pre).borderTopColor) : null, widthPt: e.getBoundingClientRect().width * 0.75 };
  };
  const table = e => {
    const head = e.tHead ? e.tHead.rows[0] : null, body = [...e.tBodies].flatMap(b => [...b.rows]);
    const first = (head || body[0]).cells;
    return { type: 'table', long: e.classList.contains('long'), widths: [...first].map(c => c.getBoundingClientRect().width),
             head: head ? [...head.cells].map(c => runs(c)) : null, rows: body.map(r => [...r.cells].map(c => runs(c))),
             headFill: head ? hex(css(head.cells[0]).backgroundColor) : null,
             headLine: head ? hex(css(head.cells[0]).borderBottomColor) : null, line: hex(css(body[0].cells[0]).borderBottomColor) };
  };
  const block = e => {
    const tag = e.localName, cls = e.classList;
    if (tag === 'section' && cls.contains('cover')) {
      const fig = e.querySelector('figure'), author = e.querySelector('.author');
      return { type: 'cover', eyebrow: text(e.querySelector('.eyebrow')), title: text(e.querySelector('.title')),
               subtitle: text(e.querySelector('.subtitle')), figure: figure(fig), author: text(author),
               course: text(e.querySelector('.course')),
               gapPt: (author.getBoundingClientRect().top - fig.getBoundingClientRect().bottom) * 0.75 };
    }
    if (tag === 'h1') {
      const c = e.cloneNode(true), part = c.querySelector('.part');
      if (part) part.remove();
      return { type: 'h1', id: e.id, part: part ? text(part) : null, runs: runs(c) };
    }
    if (tag === 'h2') return { type: 'h2', id: e.id, runs: runs(e) };
    if (tag === 'p') return { type: cls.contains('question') ? 'question' : 'p', runs: runs(e) };
    if (tag === 'ul' || tag === 'ol')
      return { type: 'list', ordered: tag === 'ol', sources: cls.contains('sources'),
               items: [...e.children].map(li => ({ id: li.id || null, runs: runs(li) })) };
    if (tag === 'figure' && cls.contains('drawing')) {
      const cap = e.querySelector('figcaption'), legend = e.querySelector('.legend'), box = e.querySelector('.scale').getBoundingClientRect();
      return { type: 'drawing', id: e.id, caption: cap ? text(cap) : null, legend: legend ? runs(legend) : null,
               alt: e.dataset.alt, widthPt: box.width * 0.75, heightPt: box.height * 0.75 };
    }
    if (tag === 'figure') return figure(e);
    if (tag === 'div' && cls.contains('run')) return { type: 'run', figures: [...e.children].map(figure) };
    if (tag === 'table') return table(e);
    if (tag === 'aside') {
      const t = e.querySelector('.box-title');
      return { type: 'box', title: text(t), color: hex(css(t).color), border: hex(css(e).borderLeftColor),
               fill: hex(css(e).backgroundColor), paras: [...e.children].filter(p => p !== t).map(p => runs(p)) };
    }
    if (tag === 'div' && cls.contains('checks')) {
      const one = e.querySelector('.check'), arrow = e.querySelector('.arrow');
      return { type: 'checks', accent: hex(css(one).borderTopColor), line: hex(css(one).borderBottomColor),
               arrow: text(arrow), arrowColor: hex(css(arrow).color),
               items: [...e.querySelectorAll('.check')].map(c => ({ n: text(c.querySelector('.n')), t: text(c.querySelector('.t')),
                 d: runs(c.querySelector('.d')), when: runs(c.querySelector('.when')) })) };
    }
    if (tag === 'nav') return { type: 'toc', title: text(e.querySelector('.toc-title')),
                                items: [...e.querySelectorAll('li')].map(li => ({ id: null, runs: runs(li) })) };
    throw new Error(`no Word form for <${tag} class="${e.className}">`);
  };
  const v = name => css(document.documentElement).getPropertyValue(name).trim().replace('#', '').toUpperCase();
  return { title: document.title, blocks: [...document.body.children].map(block),
           colors: { text: v('--text'), muted: v('--muted'), faint: v('--faint'), accent: v('--accent'), sunken: v('--sunken') } };
}

// HTML's white space: each run of spaces and new lines is one space, and none at a paragraph's ends
function clean(rs) {
  const out = [];
  let space = true;
  for (const r of rs) {
    if (r.br) { out.push(r); space = true; continue; }
    let t = r.t.replace(/[ \t\r\n]+/g, ' ');
    if (space) t = t.replace(/^ /, '');
    if (!t) continue;
    space = t.endsWith(' ');
    out.push({ ...r, t });
  }
  while (out.length) {
    const last = out[out.length - 1];
    if (!last.br) last.t = last.t.replace(/ $/, '');
    if (last.br || !last.t) { out.pop(); continue; }
    break;
  }
  return out;
}

function build(data) {
  const C = data.colors;
  const NONE = { style: D.BorderStyle.NONE, size: 0, color: 'auto' };
  const NO_BORDERS = { top: NONE, bottom: NONE, left: NONE, right: NONE, insideHorizontal: NONE, insideVertical: NONE };
  const line = (color, size = 6) => ({ style: D.BorderStyle.SINGLE, size, color });
  const fill = f => ({ type: D.ShadingType.CLEAR, color: 'auto', fill: f });
  const dxa = size => ({ size, type: D.WidthType.DXA });

  // Links: the contents to the chapters, and [1] to the sources. Word bookmarks take letters, digits and _
  const targets = new Set(), ids = new Set();
  const visit = x => {
    if (Array.isArray(x)) return x.forEach(visit);
    if (x && typeof x === 'object') { if (x.link) targets.add(x.link); if (x.id) ids.add(x.id); Object.values(x).forEach(visit); }
  };
  visit(data.blocks);
  const anchors = new Map();
  for (const id of targets) {
    if (!ids.has(id)) throw new Error(`a link to #${id}, which no heading or source has`);
    let name = id.replace(/[^A-Za-z0-9]+/g, '_').replace(/^[^A-Za-z]+/, '').slice(0, 36) || 'target';
    while ([...anchors.values()].includes(name)) name += '_';
    anchors.set(id, name);
  }
  let marks = 0;
  const mark = (id, children) => {        // not D.Bookmark: in docx 9.7.1 every Bookmark has the id 1, and Word
    if (!id || !anchors.has(id)) return children;     // needs each to have its own
    const n = ++marks;
    return [new D.BookmarkStart(anchors.get(id), n), ...children, new D.BookmarkEnd(n)];
  };
  const inline = (rs, o = {}) => clean(rs).map(r => {
    if (r.br) return new D.TextRun({ break: 1 });
    const run = new D.TextRun({ text: r.t, bold: r.b || o.bold || undefined, italics: r.i || undefined,
      superScript: r.sup || undefined, color: r.c || undefined,
      ...(r.code ? { style: 'InlineCode', size: o.codeSize } : {}) });
    return r.link ? new D.InternalHyperlink({ anchor: anchors.get(r.link), children: [run] }) : run;
  });

  // Each block adds its paragraphs and tables. A box or a table is followed by a Gap paragraph: Word joins
  // two tables that touch, and a Gap also gives the space below. What follows a Gap needs less space above.
  const kids = [];
  let afterGap = false;
  const push = (...els) => { kids.push(...els); afterGap = false; };
  const gap = () => { kids.push(new D.Paragraph({ style: 'Gap' })); afterGap = true; };
  const above = n => afterGap ? Math.max(0, n - GAP) : n;
  const one = (width, cell) => new D.Table({ width: dxa(width), columnWidths: [width], layout: D.TableLayoutType.FIXED,
    borders: NO_BORDERS, rows: [new D.TableRow({ cantSplit: true, children: [new D.TableCell({ width: dxa(width), ...cell })] })] });

  const addFigure = (f, { keep = false, labelAbove = 170 } = {}) => {
    if (f.caption) push(new D.Paragraph({ style: 'Label', spacing: { before: above(labelAbove) }, children: [new D.TextRun(f.caption)] }));
    const width = Math.min(WIDTH, Math.round(f.widthPt * 20));
    const widest = Math.max(1, ...f.lines.map(l => l.reduce((n, r) => n + [...r.t].length, 0)));
    const size = Math.min(18, Math.floor(2 * ((width - 2 * PAD) / 20 - 2) / (MONO_EM * widest)));   // half-points
    if (size < 13) throw new Error(`a code block is too wide for the page: ${widest} characters`);
    const border = f.border ? line(f.border) : NONE;
    push(one(width, {
      shading: fill(f.fill), margins: { top: 150, bottom: 150, left: PAD, right: PAD },
      borders: { top: border, bottom: border, left: border, right: border },
      children: f.lines.map((l, k) => new D.Paragraph({ style: 'Code', keepNext: keep || k < f.lines.length - 1,
        children: l.map(r => new D.TextRun({ text: r.t, size, color: r.c || undefined, bold: r.b || undefined })) })) }));
  };

  const addTable = t => {
    const total = t.widths.reduce((a, b) => a + b, 0);
    const cols = t.widths.map(w => Math.round(w / total * WIDTH));
    cols[cols.length - 1] += WIDTH - cols.reduce((a, b) => a + b, 0);
    const pad = t.long ? 65 : 85;
    const cell = (rs, k, head, keep) => new D.TableCell({
      width: dxa(cols[k]), margins: { top: pad, bottom: pad, left: 113, right: 113 },
      ...(head ? { shading: fill(t.headFill) } : {}),
      borders: { top: NONE, left: NONE, right: NONE, bottom: line(head ? t.headLine : t.line) },
      children: [new D.Paragraph({ style: 'TableText', keepNext: keep, children: inline(rs, { bold: head, codeSize: 17 }) })] });
    const rows = [];
    if (t.head) rows.push(new D.TableRow({ tableHeader: true, cantSplit: true, children: t.head.map((c, k) => cell(c, k, true, true)) }));
    t.rows.forEach((r, i) => rows.push(new D.TableRow({ cantSplit: true,
      children: r.map((c, k) => cell(c, k, false, !t.long && i < t.rows.length - 1)) })));   // a short table stays on one page
    push(new D.Table({ width: dxa(WIDTH), columnWidths: cols, layout: D.TableLayoutType.FIXED, borders: NO_BORDERS, rows }));
  };

  let lists = 0;
  const config = [{ reference: 'bullets', levels: [{ level: 0, format: D.LevelFormat.BULLET, text: '\u2022',
    alignment: D.AlignmentType.LEFT, style: { paragraph: { indent: { left: 312, hanging: 227 } } } }] }];
  const addList = (b, style) => {
    let reference = 'bullets';
    if (b.ordered) {             // a list of its own, so that it starts at 1
      reference = `numbers${++lists}`;
      config.push({ reference, levels: [{ level: 0, format: D.LevelFormat.DECIMAL, text: '%1.', alignment: D.AlignmentType.LEFT,
        style: { paragraph: { indent: { left: 340, hanging: 284 } } } }] });
    }
    b.items.forEach((it, k) => push(new D.Paragraph({ style, numbering: { reference, level: 0 },
      ...(k === b.items.length - 1 && style === 'ListText' ? { spacing: { after: 170 } } : {}),
      children: mark(it.id, inline(it.runs, { codeSize: style === 'Source' ? 17 : 18 })) })));
  };

  const add = {
    cover: b => {
      push(new D.Paragraph({ style: 'Eyebrow', children: [new D.TextRun(b.eyebrow)] }),
           new D.Paragraph({ heading: D.HeadingLevel.TITLE, children: [new D.TextRun(b.title)] }),
           new D.Paragraph({ style: 'Subtitle', children: [new D.TextRun(b.subtitle)] }));
      addFigure(b.figure);
      gap();
      // The author sits at the foot of the cover, as in the PDF: the same space, less 12 mm, since Word's
      // lines here are a little taller than the PDF's
      push(new D.Paragraph({ style: 'Author', spacing: { before: Math.max(0, Math.round(b.gapPt * 20) - GAP - tw(12)) },
                             children: [new D.TextRun(b.author)] }),
           new D.Paragraph({ style: 'Course', children: [new D.TextRun(b.course)] }));
    },
    // A chapter starts a page: its part label, or else its heading, has the page break. So the heading holds
    // its title alone, and Word's PDF export makes a clean bookmark of it
    h1: b => {
      const heading = { heading: D.HeadingLevel.HEADING_1, children: mark(b.id, inline(b.runs)) };
      if (b.part) push(new D.Paragraph({ style: 'PartLabel', children: [new D.TextRun(b.part)] }), new D.Paragraph(heading));
      else push(new D.Paragraph({ ...heading, pageBreakBefore: true }));
    },
    h2: b => push(new D.Paragraph({ heading: D.HeadingLevel.HEADING_2, spacing: { before: above(400) },
                                    children: mark(b.id, inline(b.runs, { codeSize: 24 })) })),
    p: b => push(new D.Paragraph({ children: inline(b.runs, { codeSize: 18 }) })),
    question: b => push(new D.Paragraph({ style: 'Question', spacing: { before: above(283) }, children: inline(b.runs, { codeSize: 22 }) })),
    list: b => addList(b, b.sources ? 'Source' : 'ListText'),
    figure: f => { addFigure(f); gap(); },
    drawing: b => {
      if (b.caption) push(new D.Paragraph({ style: 'Label', spacing: { before: above(170) }, children: [new D.TextRun(b.caption)] }));
      const px = pt => Math.round(pt * 96 / 72);      // docx sizes a picture in pixels, at 96 to the inch
      push(new D.Paragraph({ style: 'Picture', keepNext: !!b.legend, children: [new D.ImageRun({ type: 'png', data: b.png,
        transformation: { width: px(b.widthPt), height: px(b.heightPt) },
        altText: { name: b.id, title: b.caption || 'A drawing of a graph', description: b.alt } })] }));
      if (b.legend) push(new D.Paragraph({ style: 'Legend', children: inline(b.legend, { codeSize: 16 }) }));
      gap();
    },
    run: b => { b.figures.forEach((f, k) => addFigure(f, { keep: k < b.figures.length - 1, labelAbove: k ? 90 : 170 })); gap(); },
    table: t => { addTable(t); gap(); },
    box: b => {
      push(one(WIDTH, { shading: fill(b.fill), margins: { top: 150, bottom: 40, left: 230, right: 230 },
        borders: { top: NONE, bottom: NONE, right: NONE, left: line(b.border, 24) },
        children: [new D.Paragraph({ style: 'BoxTitle', children: [new D.TextRun({ text: b.title, color: b.color })] }),
                   ...b.paras.map((rs, k) => new D.Paragraph({ style: 'BoxText', keepNext: k < b.paras.length - 1,
                                                               children: inline(rs, { codeSize: 18 }) }))] }));
      gap();
    },
    checks: b => {
      if (b.items.length !== 3) throw new Error('the checks diagram has three boxes');
      const arrow = 454, box = Math.floor((WIDTH - 2 * arrow) / 3), cols = [box, arrow, box, arrow, WIDTH - 2 * arrow - 2 * box];
      const boxCell = (it, k) => new D.TableCell({ width: dxa(cols[k]), margins: { top: 170, bottom: 170, left: 170, right: 170 },
        borders: { top: line(b.accent, 24), left: line(b.line), right: line(b.line), bottom: line(b.line) },
        children: [new D.Paragraph({ style: 'CheckNumber', children: [new D.TextRun(it.n)] }),
                   new D.Paragraph({ style: 'CheckTitle', children: [new D.TextRun(it.t)] }),
                   new D.Paragraph({ style: 'CheckText', children: inline(it.d, { codeSize: 17 }) }),
                   new D.Paragraph({ style: 'CheckWhen', children: inline(it.when, { codeSize: 17 }) })] });
      const arrowCell = k => new D.TableCell({ width: dxa(cols[k]), verticalAlign: D.VerticalAlign.CENTER,
        borders: { top: NONE, bottom: NONE, left: NONE, right: NONE },
        children: [new D.Paragraph({ alignment: D.AlignmentType.CENTER, spacing: { after: 0 },
                                     children: [new D.TextRun({ text: b.arrow, size: 28, color: b.arrowColor })] })] });
      push(new D.Table({ width: dxa(WIDTH), columnWidths: cols, layout: D.TableLayoutType.FIXED, borders: NO_BORDERS,
        rows: [new D.TableRow({ cantSplit: true, children: [boxCell(b.items[0], 0), arrowCell(1), boxCell(b.items[1], 2),
                                                             arrowCell(3), boxCell(b.items[2], 4)] })] }));
      gap();
    },
    toc: b => {
      push(new D.Paragraph({ style: 'Label', spacing: { before: 340 }, children: [new D.TextRun(b.title)] }));
      addList({ ordered: true, items: b.items }, 'ContentsItem');
    },
  };
  for (const b of data.blocks) add[b.type](b);

  // Each style names its font: Subtitle and Footer are also styles of LibreOffice's own, whose font shows where ours has none
  const ps = (id, run, paragraph) => ({ id, name: id.replace(/([a-z])([A-Z])/g, '$1 $2'), basedOn: 'Normal', next: 'Normal',
                                       quickFormat: true, run: { font: BODY, ...run }, paragraph });
  const styles = {
    default: {
      document: { run: { font: BODY, size: 22, color: C.text, language: { value: 'en-GB' } },
                  paragraph: { spacing: { before: 0, after: 160, line: 276, lineRule: AUTO } } },
      title: { run: { font: BODY, size: 84, bold: true, color: C.text }, paragraph: { spacing: { before: 0, after: tw(5), line: 240, lineRule: AUTO } } },
      heading1: { run: { font: BODY, size: 44, bold: true, color: C.text },
                  paragraph: { spacing: { before: 0, after: tw(6), line: 240, lineRule: AUTO }, keepNext: true, keepLines: true,
                               outlineLevel: 0 } },
      heading2: { run: { font: BODY, size: 29, bold: true, color: C.text },
                  paragraph: { spacing: { before: 400, after: 125, line: 240, lineRule: AUTO }, keepNext: true, keepLines: true,
                               outlineLevel: 1 } },
    },
    paragraphStyles: [
      // Normal, which Word's own files always define: without it, other programs (pandoc) lose the headings
      { id: 'Normal', name: 'Normal', quickFormat: true, run: { font: BODY, size: 22, color: C.text },
        paragraph: { spacing: { before: 0, after: 160, line: 276, lineRule: AUTO } } },
      ps('Eyebrow', { size: 20, bold: true, color: C.accent, allCaps: true, characterSpacing: 18 },
         { spacing: { before: tw(28), after: tw(5), line: 240, lineRule: AUTO } }),
      ps('PartLabel', { size: 18, bold: true, color: C.accent, allCaps: true, characterSpacing: 16 },
         { spacing: { before: 0, after: 85, line: 240, lineRule: AUTO }, keepNext: true, keepLines: true, pageBreakBefore: true }),
      ps('Subtitle', { size: 31, color: C.muted }, { spacing: { after: tw(14), line: 264, lineRule: AUTO }, indent: { right: tw(30) } }),
      ps('Author', { size: 24, bold: true }, { spacing: { after: 57, line: 240, lineRule: AUTO } }),
      ps('Course', { size: 21, color: C.muted }, { spacing: { after: 0, line: 240, lineRule: AUTO } }),
      ps('Label', { size: 16, bold: true, color: C.muted, allCaps: true, characterSpacing: 11 },
         { spacing: { before: 170, after: 74, line: 240, lineRule: AUTO }, keepNext: true }),
      ps('Code', { font: MONO, size: 18 }, { spacing: { before: 0, after: 0, line: 276, lineRule: AUTO } }),
      ps('Gap', { size: 2 }, { spacing: { before: 0, after: GAP - 20, line: 20, lineRule: D.LineRuleType.EXACT } }),
      ps('TableText', { size: 19 }, { spacing: { before: 0, after: 0, line: 252, lineRule: AUTO } }),
      ps('BoxTitle', { size: 17, bold: true, allCaps: true, characterSpacing: 14 }, { spacing: { before: 0, after: 57, line: 240, lineRule: AUTO }, keepNext: true }),
      ps('BoxText', {}, { spacing: { after: 110 } }),
      ps('Question', { size: 27 }, { spacing: { before: 283, after: 283, line: 264, lineRule: AUTO }, indent: { left: 340 },
         border: { left: { style: D.BorderStyle.SINGLE, size: 32, color: C.accent, space: 12 } } }),
      ps('CheckNumber', { size: 18, bold: true, color: C.accent }, { spacing: { after: 60, line: 240, lineRule: AUTO } }),
      ps('CheckTitle', { size: 26, bold: true }, { spacing: { after: 60, line: 240, lineRule: AUTO } }),
      ps('CheckText', { size: 19 }, { spacing: { after: 85, line: 252, lineRule: AUTO } }),
      ps('CheckWhen', { size: 19, color: C.muted }, { spacing: { after: 0, line: 252, lineRule: AUTO } }),
      ps('ListText', {}, { spacing: { after: 68 } }),
      ps('Picture', {}, { spacing: { before: 40, after: 60 } }),
      ps('Legend', { size: 16, color: C.muted }, { spacing: { after: 0, line: 252, lineRule: AUTO } }),
      ps('ContentsItem', { size: 23 }, { spacing: { after: 0, line: 360, lineRule: AUTO } }),
      ps('Source', { size: 20 }, { spacing: { after: 113, line: 264, lineRule: AUTO } }),
      ps('Footer', { size: 16, color: C.faint }, { spacing: { after: 0, line: 240, lineRule: AUTO } }),
    ],
    characterStyles: [{ id: 'InlineCode', name: 'Inline Code', basedOn: 'DefaultParagraphFont', quickFormat: true,
                        run: { font: MONO, size: 18, shading: fill(C.sunken) } }],
  };
  const footer = new D.Footer({ children: [new D.Paragraph({ style: 'Footer',
    tabStops: [{ type: D.TabStopType.RIGHT, position: WIDTH }],      // page numbers at the right margin
    children: [new D.TextRun(FOOTER), new D.TextRun({ children: [new D.Tab(), D.PageNumber.CURRENT] })] })] });
  const cover = data.blocks.find(b => b.type === 'cover');
  return new D.Document({
    title: data.title, creator: cover ? cover.author : undefined, lastModifiedBy: data.mark, revision: 1,
    description: 'Written from kg_notes.md by build_kg.py notes, as the PDF is',
    styles, numbering: { config },
    sections: [{ properties: { page: { size: { ...PAGE, orientation: D.PageOrientation.PORTRAIT },
                                       margin: { ...MARGIN, header: tw(10), footer: tw(10), gutter: 0 } } },
                 footers: { default: footer }, children: kids }],
  });
}

(async () => {
  const [input, output, mark] = process.argv.slice(2);
  if (!mark) { console.error('usage: node notes_docx.js notes.html notes.docx MARK'); process.exit(2); }
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 643, height: 900 }, deviceScaleFactor: 3 });   // as notes_pdf.js measures
  await page.emulateMedia({ media: 'print' });
  await page.goto('file://' + path.resolve(input), { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  const data = await page.evaluate(walk);
  for (const b of data.blocks.filter(x => x.type === 'drawing'))       // each drawing, as the page prints it
    b.png = await page.locator(`#${b.id} .scale`).screenshot({ scale: 'device', animations: 'disabled' });
  await browser.close();
  // Mark Normal as the default paragraph style, as Word does: docx has no option for it
  const zip = await JSZip.loadAsync(await D.Packer.toBuffer(build({ ...data, mark })));
  const styles = await zip.file('word/styles.xml').async('string');
  const normal = '<w:style w:type="paragraph" w:styleId="Normal">';
  if (styles.split(normal).length !== 2) throw new Error('styles.xml: no single Normal style to mark as the default');
  zip.file('word/styles.xml', styles.replace(normal, '<w:style w:type="paragraph" w:default="1" w:styleId="Normal">'));
  fs.writeFileSync(output, await zip.generateAsync({ type: 'nodebuffer', compression: 'DEFLATE' }));
  const count = t => data.blocks.filter(b => b.type === t).length;
  const code = count('figure') + data.blocks.filter(b => b.type === 'run').reduce((n, b) => n + b.figures.length, 0);
  console.log(`docx: ${count('h1')} chapters, ${count('table')} tables, ${count('box')} boxes, ${code} code blocks, ` +
              `${count('drawing')} drawings -> ` +
              path.basename(output));
})().catch(e => { console.error(e.stack || e); process.exit(1); });
