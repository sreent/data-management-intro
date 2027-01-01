// Print the lecture notes to PDF with Chromium: A4, page numbers in the footer, and an outline
// (bookmarks) from the headings. Stops if a code block or a table is wider than the page.
// Chromium's A4 is 210.2 x 297.4 mm: build_xml.py then sets each page to exactly 210 x 297 mm.
//   node notes_pdf.js notes.html notes.pdf       (NODE_PATH must find playwright, as for office/export.js)
const path = require('path');
const { chromium } = require('playwright');

// IBM Plex Sans for the footer too: the footer cannot see the page's fonts, so it carries its own
const fs = require('fs');
const PLEX = path.join(__dirname, '..', '..', 'Document Modelling', 'build', 'office', 'node_modules', '@fontsource',
                       'ibm-plex-sans', 'files', 'ibm-plex-sans-latin-400-normal.woff2');
const FOOTER = `<style>@font-face { font-family: 'Plex'; src: url(data:font/woff2;base64,${
  fs.readFileSync(PLEX).toString('base64')}) format('woff2'); }</style>
  <div style="width:100%; padding:0 20mm; display:flex; justify-content:space-between;
  font-family:Plex, 'DejaVu Sans', sans-serif; font-size:7pt; color:#5f7387;">
  <span>Topic 7 · XML for Contracts · Lecture notes</span><span class="pageNumber"></span></div>`;

(async () => {
  const [input, output] = process.argv.slice(2);
  const browser = await chromium.launch();
  // The width of an A4 page less its 20 mm margins, at 96 px to the inch, so that widths measure as printed
  const page = await browser.newPage({ viewport: { width: 643, height: 900 } });
  await page.emulateMedia({ media: 'print' });
  await page.goto('file://' + path.resolve(input), { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  const wide = await page.evaluate(() => [...document.querySelectorAll('pre, table, .checks')]
    .filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.textContent.trim().slice(0, 70)));
  const failed = await page.evaluate(() => [...document.fonts].filter(f => f.status === 'error').map(f => f.family));
  await page.pdf({ path: output, format: 'A4', printBackground: true, displayHeaderFooter: true,
    headerTemplate: '<span></span>', footerTemplate: FOOTER,
    margin: { top: '18mm', right: '20mm', bottom: '20mm', left: '20mm' }, outline: true, tagged: true });
  await browser.close();
  if (failed.length) { console.error('fonts that did not load: ' + failed.join(', ')); process.exit(1); }
  if (wide.length) { console.error('wider than the page:\n' + wide.join('\n')); process.exit(1); }
})();
