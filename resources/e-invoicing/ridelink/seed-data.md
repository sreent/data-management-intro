# RideLink's e-invoice — Slide-Ready Seed Data (Topic 7)

The files that the Topic 7 code-along (`XML for Contracts/07-code-along-xml-for-contracts.ipynb`) uses, small enough to check by hand. The notebook's Setup cell writes the same files into Colab, so the notebook needs no download.

RideLink, the super-app of Topics 1, 6 and 11, sends Marina Bay Trading Co. a monthly invoice for its staff's rides (RideLink for Business, the 06 lab's Grace Lee). Inside RideLink the billing service keeps the invoice as JSON. The invoice leaves as XML, through InvoiceNow, Singapore's Peppol network, which checks it against a schema published in advance and rejects anything that fails.

## Files

| File | What it is | Used in |
|---|---|---|
| `invoice.json` | The March invoice as RideLink's billing service keeps it (JSON) | Part 1: the same invoice, two formats; Part 2: where each error came from |
| `first-try.xml` | The XML that RideLink's export code first wrote from `invoice.json`: well-formed, invalid, and with a wrong line amount | Part 2: the five errors; Part 3: the wrong total |
| `invoice.xml` | The invoice that the network accepted | Parts 1–3 |
| `invoice.xsd` | The contract: the XSD the network publishes (simplified) | Part 2 |
| `invoice.dtd` | The same structure as a DTD, to see what a DTD cannot check | Part 2 |
| `br-co-10.sch` | One Schematron rule, Peppol's BR-CO-10: the line total must equal the sum of the lines | Part 3 |
| `invoice-ubl.xml` | `invoice.xml` in the real Peppol (UBL 2.1) shape, with its namespaces (shortened: a real one has more elements) | Part 4 |

The film practice file is `resources/movie-kg/films.xml`, and the TEI cast list and its RelaxNG schema are in `resources/tei/`.

## The accepted invoice (`invoice.xml`)

RL-2025-03-0042, issued 2025-03-31, due 2025-04-30, from RideLink Pte Ltd (UEN 201912345K) to Marina Bay Trading Co. (UEN 200512345M). The UENs are made up, in the format of a Singapore company number: nine digits, then a letter.

| Line | Item | Quantity | Amount (SGD) |
|---|---|---|---|
| 1 | Standard rides | 12 | 180.00 |
| 2 | Premium rides | 3 | 90.00 |
| 3 | Airport surcharge | 2 | 12.00 |
| 4 | Booking fee | 15 | 18.00 |

Lines: 300.00. GST at 9%: 27.00. Payable: 327.00. Payment code 30 (credit transfer, from the UNCL4461 code list that Peppol uses). The booking fee is 1.20 for each of the 15 rides.

## The first try (`first-try.xml`): five errors and a wrong amount

Each error comes from turning the billing JSON into XML without reading the contract.

| # | In the XML | Where it came from in `invoice.json` | XSD rule | Check |
|---|---|---|---|---|
| 1 | `<IssueDate>31/03/2025</IssueDate>` | `issueDate` is a display date | `xs:date` needs 2025-03-31 | Content (type) |
| 2 | `<Customer>` has no `<CompanyID>` | RideLink's record of the client has no UEN | `CompanyID` is required (`minOccurs` 1 by default) | Cardinality |
| 3 | `TaxAmount` before `LineExtensionAmount` | `totals` lists `tax` first; a JSON object's keys have no order that means anything | `xs:sequence` fixes the order | Order |
| 4 | `<PaymentMethodCode>bank_transfer</…>` | `paymentMethod` is the app's own code | Enumeration: 30, 42 or 48 | Content (code list) |
| 5 | `<Notes>` | the key `notes` | The element is `Note` | Name |

The validator (`xmllint --schema`) reports each error once, at lines 4, 12, 37, 42 and 45. The message at line 12 names `Address`, where the validator expected `CompanyID`: the cause is the missing `CompanyID`. The DTD catches 2, 3 and 5, in four messages (`Notes` twice), and misses 1 and 4: in a DTD, element content is only text (`#PCDATA`).

**The second try.** In step 2.6 students write `second-try.xml`: the first try with its five errors fixed, which is `invoice.xml` except for the Premium rides line, still 96.00. It is valid against the XSD, and BR-CO-10 rejects it.

**The wrong amount.** The Premium rides line says 96.00, a price from before a correction, while the totals say 300.00. The XSD cannot see it: every value has the right type. Peppol's business rule BR-CO-10, run with Schematron after the XSD, can: `sum(//InvoiceLine/LineAmount) = //MonetaryTotal/LineExtensionAmount` is `true` for `invoice.xml` and `false` for `first-try.xml` (306 against 300).

## Checked XPath results on `invoice.xml`

| Expression | Result |
|---|---|
| `/Invoice/Customer/Name/text()` | Marina Bay Trading Co. |
| `//InvoiceLine[Quantity > 3]/ItemName/text()` | Standard rides, Booking fee |
| `//InvoiceLine[LineAmount > 50]/ItemName/text()` | Standard rides, Premium rides |
| `count(//InvoiceLine)` | 4 |
| `sum(//InvoiceLine/LineAmount)` | 300 |
| `//InvoiceLine[last()]/ItemName/text()` | Booking fee |
| `//LineAmount[. > 100]/../ItemName/text()` | Standard rides |
| `//PayableAmount/@currencyID` | `currencyID="SGD"` (the value alone: `string(//PayableAmount/@currencyID)`) |

## Namespaces (`invoice-ubl.xml`)

The default namespace is UBL's Invoice namespace; `cac:` and `cbc:` are UBL's aggregate and basic components. An unprefixed path such as `/Invoice/cbc:ID` finds nothing. With the three prefixes bound (in the notebook, with Python's `lxml`), `/inv:Invoice/cbc:ID/text()` gives RL-2025-03-0042, and `sum(//cac:InvoiceLine/cbc:LineExtensionAmount)` gives 300.
