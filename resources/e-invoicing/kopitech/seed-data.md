# Kopi Tech's e-invoice — Slide-Ready Seed Data (Topic 7)

The files that the Topic 7 code-along (`XML for Contracts/07-code-along-xml-for-contracts.ipynb`) uses, small enough to check by hand. The notebook's Setup cell writes the same files into Colab, so the notebook needs no download.

Kopi Tech Pte Ltd, a small Singapore company that sells cloud hosting and IT support, sends its customer Marina Bay Trading Co. an invoice every month. Kopi Tech's billing service keeps each invoice as JSON. Kopi Tech registered for GST, voluntarily, in November 2026, so IRAS requires its invoice data to go through InvoiceNow, Singapore's Peppol network, which checks each invoice against a schema that it publishes and rejects any invoice that fails. (IRAS's GST InvoiceNow Requirement: newly incorporated companies that register voluntarily, from November 2025; all new voluntary registrants, from April 2026; every GST-registered business by April 2031.)

The supplier and customer are the ones in the older files one folder up (`../invoice_valid.xml` and the rest, used by `07-lab-xml-contracts.ipynb`); this invoice is a new one.

## Files

| File | What it is | Used in |
|---|---|---|
| `invoice.json` | The November invoice as Kopi Tech's billing service keeps it (JSON) | Part 1: the same invoice in two formats; Part 2: where each error came from |
| `first-try.xml` | The XML that Kopi Tech's export code first wrote from `invoice.json`: well-formed, not valid, and with one wrong line amount | Part 2: the five errors; Part 3: the wrong total |
| `second-try.xml` | The second try: the first try with its five schema errors fixed. Valid, but the technical support line still says 650.00, so it fails BR-CO-10. The Setup cell writes it, for Part 3. Step 2.6 writes the student's own second try to `my-second-try.xml`, so a student's edits cannot change Part 3's results | Part 2: what 2.6 should produce; Part 3: the business rules |
| `invoice.xml` | The third try, which the network accepted | Parts 1–3 |
| `invoice.xsd` | The schema that the network publishes (simplified) | Part 2 |
| `invoice.dtd` | The same structure as a DTD, to show what a DTD cannot check | Part 2 |
| `br-co-10.sch` | One Schematron rule, Peppol's BR-CO-10: the line amounts must add up to the total | Parts 2–3 |
| `invoice-ubl.xml` | `invoice.xml` in the real Peppol (UBL 2.1) form, with its namespaces (shortened: a real one has more elements) | Part 4 |

The film practice file is `resources/movie-kg/films.xml`, and the TEI cast list and its RelaxNG schema are in `resources/tei/`.

## The accepted invoice (`invoice.xml`)

KT-2026-0042, issued 2026-11-30, due 2026-12-30, from Kopi Tech Pte Ltd (UEN 202512345K) to Marina Bay Trading Co. (UEN 200512345M). The UENs are made up, in the form of a Singapore company number: nine digits, then a letter.

| Line | Item | Quantity | Unit price (SGD) | Amount (SGD) |
|---|---|---|---|---|
| 1 | Cloud hosting, November | 1 | 1200.00 | 1200.00 |
| 2 | Technical support (hours) | 5 | 120.00 | 600.00 |
| 3 | SSL certificates | 3 | 50.00 | 150.00 |
| 4 | Domain renewals | 2 | 25.00 | 50.00 |

Each `InvoiceLine` holds `ItemName`, `Quantity`, `UnitPrice` and `LineAmount`, in that order; the amount is the quantity times the unit price. Lines: 2000.00. GST at 9%: 180.00. Payable: 2180.00. Payment code 30 (credit transfer, from the UNCL4461 code list that Peppol uses). In `invoice-ubl.xml` each line has a `cac:Price`, and the quantities have UN/ECE unit codes: MON (month), HUR (hour), C62 (one).

## The first try (`first-try.xml`): five errors and a wrong amount

Each error comes from turning the billing JSON into XML without following the schema.

| # | In the XML | Where it came from in `invoice.json` | XSD rule | Check |
|---|---|---|---|---|
| 1 | `<IssueDate>30/11/2026</IssueDate>` | `issueDate` is written day/month/year, for people | `xs:date` needs 2026-11-30 | Value (type) |
| 2 | `<Customer>` has no `<CompanyID>` | Kopi Tech's customer record has no UEN | `CompanyID` is required (`minOccurs` is 1 if not written) | How many |
| 3 | `TaxAmount` before `LineExtensionAmount` | `totals` lists `tax` first; the order of a JSON object's keys means nothing | `xs:sequence` sets the order | Order |
| 4 | `<PaymentMethodCode>bank_transfer</…>` | `paymentMethod` is the billing app's own code | Enumeration: 30, 42 or 48 | Value (code list) |
| 5 | `<Notes>` | the key `notes` | The element is `Note` | Name |

The validator (`xmllint --schema`) reports each error once, at lines 4, 12, 41, 46 and 49 (the notebook takes these numbers from the file). The message at line 12 names `Address`, where the validator expected `CompanyID`: the cause is the missing `CompanyID`. The DTD finds 2, 3 and 5, in four messages (`Notes` twice), and misses 1 and 4: in a DTD, the content of an element is only text (`#PCDATA`).

**The wrong amount.** The technical support line has a `UnitPrice` of 120.00 but a `LineAmount` of 650.00 (5 hours at last month's rate of 130.00), while the totals say 2000.00. The XSD cannot see this: every value has the right type. Peppol's business rule BR-CO-10, checked with Schematron after the XSD, can: `sum(//InvoiceLine/LineAmount) = //MonetaryTotal/LineExtensionAmount` is `true` for `invoice.xml` and `false` for `first-try.xml` and `second-try.xml` (2050 against 2000). A second rule finds the line: `//InvoiceLine[LineAmount != Quantity * UnitPrice]` keeps only technical support in both tries, and nothing in `invoice.xml`. Part 3 runs both rules on `second-try.xml`.

**The second try.** In step 2.6 students write their own second try, `my-second-try.xml`: the first try with its five errors fixed, which is `invoice.xml` except for the technical support line, still 650.00. It is valid against the XSD, and BR-CO-10 rejects it. Part 3 reads `second-try.xml`, the same file as the Setup cell writes it, so a student who also changes the 650.00 in 2.6 still sees Part 3's results.

## Files that the notebook's own cells write

These are not in this folder: a cell writes each one when it runs, so that a student can see and change it.

| File | Written by | What it shows |
|---|---|---|
| `slips.xml` | step 1.4 | three mistakes that give seven parser messages |
| `fixed.xml` | step 1.5 | the three mistakes fixed: well-formed |
| `my-second-try.xml` | step 2.6 | the student's own second try; 2.7 checks it against `invoice.xsd` |
| `polonius.xml` | step 4.5, after the lecture | a `castItem` that `castlist.rng` rejects |
| `one.xml`, `two.xml`, `three.xml` | practice P.11 | not well-formed: tags that do not nest ("Opening and ending tag mismatch: title line 1 and film"), an attribute given twice ("Attribute title redefined"), and two roots ("Extra content at the end of the document") |
| `cast.dtd`, `cast.xml` | practice P.12 | a cast list with no namespace, not valid: "Element castItem content does not follow the DTD, expecting (role , roleDesc?), got (roleDesc role )" |
| `film.xsd`, `film.xml` | practice P.13 | one film, not valid in two places: "Element 'film', attribute 'year': 'MMXXI' is not a valid value of the atomic type 'xs:positiveInteger'." and "Element 'director': The attribute 'name' is required but missing." |

## Checked XPath results (Part 3, and the practice)

Part 3 runs the business rules on `second-try.xml`, the valid file that the network rejected with BR-CO-10. The row with `LineExtensionAmount` alone, from the root, is a wrong answer to step 3.8: it prints `false` on both files, so step 3.8 also runs the test on `invoice.xml`, where only the right answer prints `true`.

| File | Expression | Result |
|---|---|---|
| `invoice.xml` | `/Invoice/Supplier/Name/text()` | Kopi Tech Pte Ltd |
| `invoice.xml` | `//Name/text()` | Kopi Tech Pte Ltd; Marina Bay Trading Co. |
| `invoice.xml` | `/Invoice/MonetaryTotal/PayableAmount/text()` | 2180.00 |
| `invoice.xml` | `/Invoice/PaymentMeans/PaymentDueDate/text()` | 2026-12-30 |
| `invoice.xml` | `//InvoiceLine[Quantity > 2]/ItemName/text()` | Technical support (hours); SSL certificates |
| `invoice.xml` | `//InvoiceLine[LineAmount > 100]/ItemName/text()` | Cloud hosting, November; Technical support (hours); SSL certificates |
| `invoice.xml` | `count(//*[@currencyID])` | 11 |
| `invoice.xml` | `count(//InvoiceLine)` | 4 |
| `second-try.xml` | `sum(//InvoiceLine/LineAmount)` | 2050 |
| `second-try.xml` | `sum(//InvoiceLine/LineAmount) = /Invoice/MonetaryTotal/LineExtensionAmount` | false |
| `invoice.xml` | `sum(//InvoiceLine/LineAmount) = /Invoice/MonetaryTotal/LineExtensionAmount` | true |
| `invoice.xml` | `sum(//InvoiceLine/LineAmount) = LineExtensionAmount` | false |
| `second-try.xml` | `//InvoiceLine[LineAmount != Quantity * UnitPrice]/ItemName/text()` | Technical support (hours) |
| `invoice.xml` | `//InvoiceLine[LineAmount != Quantity * UnitPrice]/ItemName/text()` | (no results) |
| `invoice.xml` | `/Invoice/InvoiceLine` | (no results) |
| `invoice.xml` | `/Invoice/InvoiceLines/InvoiceLine/ItemName/text()` | Cloud hosting, November; Technical support (hours); SSL certificates; Domain renewals |
| `invoice.xml` | `//LineAmount[currencyID='SGD']` | (no results) |
| `invoice.xml` | `count(//LineAmount[@currencyID='SGD'])` | 4 |
| `invoice-ubl.xml` | `//cac:InvoiceLine/cbc:LineExtensionAmount/@currencyID` (cac and cbc bound) | currencyID="SGD"; currencyID="SGD"; currencyID="SGD"; currencyID="SGD" |
| `castlist.xml` | `//tei:roleDesc/text()` (tei bound) | Prince of Denmark, son to the late king; daughter to; son to |
| `films.xml` | `//film/actor` | (no results) |
| `films.xml` | `//film[year=2023]/@title` | (no results) |
| `films.xml` | `//film[@year=2023]/@title` | title="Oppenheimer"; title="Barbie" |
| `films.xml` | `//actor[@name='Cillian Murphy']/../../@title` | title="Inception"; title="Oppenheimer" |
| `films.xml` | `//actor[1]/@name` | name="Timothée Chalamet"; name="Timothée Chalamet"; name="Cillian Murphy"; name="Cillian Murphy"; name="Margot Robbie" |
| `films.xml` | `(//actor)[1]/@name` | name="Timothée Chalamet" |
| `films.xml` | `//film[last()]/@title` | title="Barbie" |
| `films.xml` | `//film[@year=2023 and director/@name='Christopher Nolan']/@title` | title="Oppenheimer" |
| `films.xml` | `//film[@year=2023 or director/@name='Christopher Nolan']/@title` | title="Interstellar"; title="Inception"; title="Oppenheimer"; title="Barbie" |

## Namespaces (`invoice-ubl.xml`, Part 4)

The root declares three namespaces: the default namespace, UBL's Invoice namespace (`urn:oasis:names:specification:ubl:schema:xsd:Invoice-2`), and `cac:` and `cbc:`, UBL's aggregate and basic components. The notebook's Helpers cell stores the URIs as `INV`, `CAC` and `CBC`. Checked with `%%xpath --ns prefix={URI}` (cellspell runs a query with namespaces through lxml):

| Prefixes bound | Expression | Result |
|---|---|---|
| `cbc` | `/Invoice/cbc:ID/text()` | (no results) |
| `inv`, `cbc` | `/inv:Invoice/cbc:ID/text()` | KT-2026-0042 |
| `cac`, `cbc` | `sum(//cac:InvoiceLine/cbc:LineExtensionAmount)` | 2000 |
| `cac`, `cbc` | `sum(//cbc:LineExtensionAmount)` | 4000 |

In UBL the total of the lines, `cac:LegalMonetaryTotal/cbc:LineExtensionAmount`, has the same name as a line's amount, so `//cbc:LineExtensionAmount` adds up both.
